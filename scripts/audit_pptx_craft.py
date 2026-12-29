#!/usr/bin/env python3
"""Zero-dependency OpenXML auditor for editable .pptx decks (human-craft-ppt).

Inspects slide geometry, typography, density, safe margins, pure-black fills,
card-soup repetition, accidental text-on-text collisions, stretched images,
font sprawl, emojis, speaker notes coverage, and transitions directly from
the .pptx zip archive using only Python's standard library.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import struct
import sys
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree as ET

EMU_PER_INCH = 914400.0

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
WORD_RE = re.compile(r"[A-Za-z0-9]+")
PURE_BLACK_HEX = {"000000", "000"}
BANNED_TRANSITIONS = {"blinds", "checker", "comb", "random", "randomBar", "dissolve", "split", "wedge", "wheel"}

# ECMA-376 OpenXML schema orders & value constraints (prevents PowerPoint "needs repair" popups)
SPPR_ORDER = (
    "xfrm", "custGeom", "prstGeom", "noFill", "solidFill", "gradFill",
    "blipFill", "pattFill", "grpFill", "ln", "effectLst", "effectDag",
    "scene3d", "sp3d", "extLst",
)
RPR_ORDER = (
    "ln", "noFill", "solidFill", "gradFill", "blipFill", "pattFill",
    "grpFill", "effectLst", "effectDag", "highlight", "uLnTx", "uLn",
    "uFillTx", "uFill", "latin", "ea", "cs", "sym", "hlinkClick",
    "hlinkMouseOver", "rtl", "extLst",
)
TCPR_ORDER = (
    "lnL", "lnR", "lnT", "lnB", "lnTlToBr", "lnBlToTr", "cell3D",
    "noFill", "solidFill", "gradFill", "blipFill", "pattFill",
    "grpFill", "headers", "extLst",
)
POSITIVE_ANGLE_ATTRS = {"dir", "ang", "fadeDir"}
POSITIVE_ANGLE_TAGS = {"outerShdw", "innerShdw", "prstShdw", "reflection", "lin"}
POSITIVE_COORD_ATTRS = {"blurRad", "dist", "rad"}
POSITIVE_COORD_TAGS = {"outerShdw", "innerShdw", "prstShdw", "reflection", "glow", "softEdge"}


@dataclass
class Finding:
    """Single audit finding."""

    severity: str  # ERROR | WARN | INFO
    code: str
    slide: str
    message: str
    suggestion: str


@dataclass
class Rect:
    """Rectangle in inches."""

    x: float
    y: float
    w: float
    h: float

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    @property
    def area(self) -> float:
        return max(0.0, self.w) * max(0.0, self.h)


def intersection_area(a: Rect, b: Rect) -> float:
    """Return overlap area between two rectangles."""
    dx = min(a.x2, b.x2) - max(a.x, b.x)
    dy = min(a.y2, b.y2) - max(a.y, b.y)
    if dx <= 0 or dy <= 0:
        return 0.0
    return dx * dy


def rect_iou(a: Rect, b: Rect) -> float:
    """Return intersection-over-union for two rectangles."""
    inter = intersection_area(a, b)
    if inter <= 0:
        return 0.0
    union = a.area + b.area - inter
    return inter / union if union > 0 else 0.0


def parse_xml(zf: zipfile.ZipFile, member: str) -> ET.Element | None:
    """Parse an XML member inside the PPTX archive."""
    try:
        data = zf.read(member)
    except KeyError:
        return None
    try:
        return ET.fromstring(data)
    except ET.ParseError:
        return None


def get_image_size(data: bytes) -> tuple[int, int] | None:
    """Read pixel dimensions for PNG, GIF, or JPEG without third-party libs."""
    if len(data) < 24:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return (w, h) if w > 0 and h > 0 else None
    if data[:6] in (b"GIF87a", b"GIF89a"):
        w, h = struct.unpack("<HH", data[6:10])
        return (w, h) if w > 0 and h > 0 else None
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0xD9):
                i += 2
                continue
            if i + 4 > len(data):
                break
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 9 <= len(data):
                    h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                    return (w, h) if w > 0 and h > 0 else None
            if seg_len < 2:
                break
            i += 2 + seg_len
    return None


def resolve_rel_target(base_part: str, target: str) -> str:
    """Resolve an OpenXML relationship target path inside the zip."""
    if target.startswith("/"):
        return target.lstrip("/")
    base_dir = posixpath.dirname(base_part)
    return posixpath.normpath(posixpath.join(base_dir, target))


def load_rels(zf: zipfile.ZipFile, part_path: str) -> dict[str, str]:
    """Load internal rId -> zip member target map for a part (skips External links)."""
    part_dir = posixpath.dirname(part_path)
    part_name = posixpath.basename(part_path)
    rels_path = posixpath.join(part_dir, "_rels", f"{part_name}.rels")
    root = parse_xml(zf, rels_path)
    if root is None:
        return {}
    mapping: dict[str, str] = {}
    for rel in root.findall("rel:Relationship", NS):
        if rel.attrib.get("TargetMode", "").lower() == "external":
            continue
        rid = rel.attrib.get("Id")
        target = rel.attrib.get("Target")
        if rid and target:
            mapping[rid] = resolve_rel_target(part_path, target)
    return mapping


def _local_tag(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def _check_child_order(el: ET.Element, order: tuple[str, ...]) -> str | None:
    names = [_local_tag(c.tag) for c in el if isinstance(c.tag, str)]
    idx = [order.index(n) for n in names if n in order]
    if idx != sorted(idx):
        return f"<{_local_tag(el.tag)}> 子元素违反 ECMA-376 顺序: {names}"
    return None


def check_ooxml_repair_safety(
    slide_root: ET.Element,
    slide_rels: dict[str, str],
    zip_names: set[str],
    label: str,
) -> list[Finding]:
    """Catch ECMA-376 XML defects that trigger PowerPoint 'needs repair' dialogs."""
    out: list[Finding] = []
    seen_msgs: set[str] = set()

    def add_err(code: str, msg: str, suggestion: str) -> None:
        key = f"{code}:{msg}"
        if key not in seen_msgs:
            seen_msgs.add(key)
            out.append(Finding("ERROR", code, label, msg, suggestion))

    for el in slide_root.iter():
        if not isinstance(el.tag, str):
            continue
        tag = _local_tag(el.tag)
        for att, val in el.attrib.items():
            if not re.fullmatch(r"-?\d+", val or ""):
                continue
            v = int(val)
            if att in POSITIVE_ANGLE_ATTRS and tag in POSITIVE_ANGLE_TAGS and not (0 <= v < 21600000):
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"<{tag} {att}=\"{v}\"> 超出 ST_PositiveFixedAngle (0..21599999)，PowerPoint 会触发修复或删除元素。",
                    "将角度归一化到 0..21599999（例如负角度加 21600000）。",
                )
            elif att in POSITIVE_COORD_ATTRS and tag in POSITIVE_COORD_TAGS and v < 0:
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"<{tag} {att}=\"{v}\"> 为负值，违反 ST_PositiveCoordinate。",
                    "将阴影/光晕/模糊半径与距离改为非负整数。",
                )
            elif att == "pos" and tag == "gs" and not (0 <= v <= 100000):
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"渐变停点 <gs pos=\"{v}\"> 超出 0..100000。",
                    "将渐变停点百分比限制在 0..100000。",
                )
            elif att == "val" and tag == "alpha" and not (0 <= v <= 100000):
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"透明度 <alpha val=\"{v}\"> 超出 0..100000。",
                    "将透明度数值限制在 0..100000。",
                )
            elif att == "spc" and tag in ("rPr", "defRPr", "endParaRPr") and not (-400000 <= v <= 400000):
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"字距 <{tag} spc=\"{v}\"> 超出 -400000..400000。",
                    "将字距 spc 限制在合法范围内。",
                )
        if tag == "spPr":
            order_err = _check_child_order(el, SPPR_ORDER)
            if order_err:
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"{order_err}，PowerPoint 可能触发修复。",
                    "严格按 ECMA-376 顺序写入 spPr（xfrm → geom → fill → ln → effectLst）。",
                )
        elif tag in ("rPr", "defRPr", "endParaRPr"):
            order_err = _check_child_order(el, RPR_ORDER)
            if order_err:
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"{order_err}，PowerPoint 可能触发修复。",
                    "严格按 ECMA-376 顺序写入 rPr（fill → effect → latin → ea → cs → extLst）。",
                )
        elif tag == "tcPr":
            order_err = _check_child_order(el, TCPR_ORDER)
            if order_err:
                add_err(
                    "OOXML_REPAIR_RISK",
                    f"{order_err}，PowerPoint 表格可能触发修复。",
                    "表格单元格必须先写边框（lnL/lnR/lnT/lnB）再写填充（solidFill/noFill）。",
                )

    ids = [c.attrib.get("id") for c in slide_root.findall(".//p:cNvPr", NS) if c.attrib.get("id") is not None]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        add_err(
            "DUPLICATE_SHAPE_ID",
            f"同页存在重复的 Shape ID: {', '.join(dups)}，PowerPoint 打开时会提示修复。",
            "确保每张 slide 内所有 p:cNvPr@id 唯一。",
        )

    for rid, target in slide_rels.items():
        if target not in zip_names:
            add_err(
                "BROKEN_REL_TARGET",
                f"关系 {rid} 指向缺失部件 `{target}`，PowerPoint 打开时会报错修复。",
                "检查图片、图表或备注的打包关系，确保所有内部目标存在。",
            )

    return out


def check_cjk_no_ea(slide_root: ET.Element, label: str) -> list[Finding]:
    """Warn if CJK text runs lack <a:ea typeface='...'/> (causes tofu or broken kinsoku 避头尾)."""
    missing_samples: list[str] = []
    for p in slide_root.findall(".//a:p", NS):
        ppr = p.find("a:pPr", NS)
        def_rpr = ppr.find("a:defRPr", NS) if ppr is not None else None
        p_has_ea = (
            def_rpr is not None
            and def_rpr.find("a:ea", NS) is not None
            and bool(def_rpr.find("a:ea", NS).attrib.get("typeface", "").strip())
        )
        for r in p.findall("a:r", NS):
            t = r.find("a:t", NS)
            txt = (t.text or "") if t is not None else ""
            if not txt or not CJK_RE.search(txt):
                continue
            rpr = r.find("a:rPr", NS)
            ea = rpr.find("a:ea", NS) if rpr is not None else None
            r_has_ea = ea is not None and bool(ea.attrib.get("typeface", "").strip())
            if not r_has_ea and not p_has_ea:
                sample = txt.strip()[:14]
                if sample and sample not in missing_samples:
                    missing_samples.append(sample)
    if missing_samples:
        preview = "、".join(f"「{s}」" for s in missing_samples[:3])
        return [
            Finding(
                "WARN",
                "CJK_NO_EA",
                label,
                f"检测到 {len(missing_samples)} 处中文文本未声明东亚字体 <a:ea>（如 {preview}），可能导致 PowerPoint 避头尾失效或豆腐块。",
                "为所有中文 run 显式写入 <a:ea typeface=\"PingFang SC\"/> 及 lang=\"zh-CN\"。",
            )
        ]
    return []


def get_ordered_slides(zf: zipfile.ZipFile) -> list[str]:
    """Return slide XML paths in presentation order."""
    pres_root = parse_xml(zf, "ppt/presentation.xml")
    pres_rels = load_rels(zf, "ppt/presentation.xml")
    if pres_root is not None:
        slides: list[str] = []
        sld_id_lst = pres_root.find("p:sldIdLst", NS)
        if sld_id_lst is not None:
            for sld_id in sld_id_lst.findall("p:sldId", NS):
                rid = sld_id.attrib.get(f"{{{NS['r']}}}id")
                if rid and rid in pres_rels:
                    slides.append(pres_rels[rid])
        if slides:
            return slides
    # Fallback sorted by numeric suffix
    names = [n for n in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
    return sorted(names, key=lambda n: int(re.findall(r"\d+", n)[-1]))


def get_slide_size_inches(zf: zipfile.ZipFile) -> tuple[float, float]:
    """Return (width_in, height_in) from presentation.xml."""
    pres_root = parse_xml(zf, "ppt/presentation.xml")
    if pres_root is not None:
        sld_sz = pres_root.find("p:sldSz", NS)
        if sld_sz is not None:
            cx = int(sld_sz.attrib.get("cx", "12192000"))
            cy = int(sld_sz.attrib.get("cy", "6858000"))
            return (cx / EMU_PER_INCH, cy / EMU_PER_INCH)
    return (13.333, 7.5)


def extract_xfrm_rect(elem: ET.Element) -> Rect | None:
    """Extract x, y, w, h in inches from a shape's xfrm node."""
    xfrm = elem.find(".//a:xfrm", NS)
    if xfrm is None:
        xfrm = elem.find(".//p:xfrm", NS)
    if xfrm is None:
        return None
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    if off is None or ext is None:
        return None
    try:
        x = int(off.attrib.get("x", "0")) / EMU_PER_INCH
        y = int(off.attrib.get("y", "0")) / EMU_PER_INCH
        w = int(ext.attrib.get("cx", "0")) / EMU_PER_INCH
        h = int(ext.attrib.get("cy", "0")) / EMU_PER_INCH
        return Rect(x, y, w, h)
    except ValueError:
        return None


def solid_fill_hex(parent: ET.Element | None) -> str | None:
    """Return uppercase hex string if parent has a direct solidFill srgbClr."""
    if parent is None:
        return None
    fill = parent.find("a:solidFill", NS)
    if fill is None:
        return None
    clr = fill.find("a:srgbClr", NS)
    if clr is None:
        return None
    return clr.attrib.get("val", "").upper()


def has_background_pure_black(slide_root: ET.Element) -> bool:
    """Check slide background for pure #000000 fill."""
    bg_pr = slide_root.find(".//p:bg/p:bgPr", NS)
    hx = solid_fill_hex(bg_pr)
    return hx in PURE_BLACK_HEX if hx else False


def check_office_wrap_risk(sp: ET.Element, rect: Rect) -> tuple[str, float, float, float] | None:
    """Detect single-line wrapped textboxes whose Office/WPS/Keynote width may overflow and wrap."""
    tx_body = sp.find("p:txBody", NS)
    if tx_body is None:
        return None
    body_pr = tx_body.find("a:bodyPr", NS)
    if body_pr is not None and body_pr.attrib.get("wrap") == "none":
        return None
    paras = tx_body.findall("a:p", NS)
    if len(paras) != 1:
        return None

    est_w_pt = 0.0
    max_sz = 0.0
    texts: list[str] = []
    for r in paras[0].findall("a:r", NS):
        t = r.find("a:t", NS)
        txt = (t.text or "") if t is not None else ""
        if not txt:
            continue
        texts.append(txt)
        rpr = r.find("a:rPr", NS)
        sz = (int(rpr.attrib["sz"]) / 100.0) if (rpr is not None and rpr.attrib.get("sz", "").isdigit()) else 14.0
        bold = (rpr.attrib.get("b") == "1") if rpr is not None else False
        spc_pt = (int(rpr.attrib["spc"]) / 100.0) if (rpr is not None and rpr.attrib.get("spc", "").lstrip("-").isdigit()) else 0.0
        max_sz = max(max_sz, sz)
        cjk = len(re.findall(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]", txt))
        other = len(txt) - cjk
        est_w_pt += (cjk * 1.04 + other * (0.64 if bold else 0.56)) * sz + len(txt) * spc_pt

    full_txt = "".join(texts).strip()
    if not full_txt or max_sz <= 0:
        return None
    box_w_pt = rect.w * 72.0
    box_h_pt = rect.h * 72.0
    # Only flag boxes that appear sized for a single line (height <= 1.75x font size)
    if box_h_pt > max_sz * 1.75:
        return None
    if max_sz >= 24.0 and est_w_pt > box_w_pt * 0.96:
        return (full_txt, max_sz, box_w_pt, est_w_pt)
    if max_sz < 24.0 and est_w_pt > box_w_pt * 1.04:
        return (full_txt, max_sz, box_w_pt, est_w_pt)
    return None


def extract_text_and_metrics(sp: ET.Element) -> tuple[str, list[float], set[str]]:
    """Extract visible text, run font sizes (pt), and font family names."""
    tx_body = sp.find("p:txBody", NS)
    if tx_body is None:
        return ("", [], set())
    texts: list[str] = []
    sizes: list[float] = []
    fonts: set[str] = set()
    for r in tx_body.findall(".//a:r", NS):
        t = r.find("a:t", NS)
        txt = (t.text or "") if t is not None else ""
        if txt.strip():
            texts.append(txt)
            rpr = r.find("a:rPr", NS)
            if rpr is not None:
                sz = rpr.attrib.get("sz")
                if sz and sz.isdigit():
                    sizes.append(int(sz) / 100.0)
                for tag in ("a:latin", "a:ea"):
                    fnode = rpr.find(tag, NS)
                    if fnode is not None:
                        tf = fnode.attrib.get("typeface", "").strip()
                        if tf and not tf.startswith("+"):
                            fonts.add(tf)
    # Fallback default paragraph size when text exists without explicit rPr sz
    return (" ".join(texts).strip(), sizes, fonts)


def count_units(text: str) -> tuple[int, int]:
    """Return (cjk_char_count, latin_word_count)."""
    cjk = len(CJK_RE.findall(text))
    non_cjk = CJK_RE.sub(" ", text)
    words = len(WORD_RE.findall(non_cjk))
    return (cjk, words)


def iter_top_shapes(sp_tree: ET.Element | None) -> Iterable[ET.Element]:
    """Yield direct child shape and picture elements."""
    if sp_tree is None:
        return
    for child in sp_tree:
        tag = child.tag.split("}")[-1]
        if tag in ("sp", "pic", "graphicFrame", "grpSp"):
            yield child


def layout_similarity(boxes_a: list[Rect], boxes_b: list[Rect]) -> float:
    """Compute greedy average best-IoU similarity between two slide layouts."""
    if not boxes_a or not boxes_b:
        return 0.0
    if len(boxes_a) < 2 or len(boxes_b) < 2:
        return 0.0
    scores: list[float] = []
    for a in boxes_a:
        scores.append(max(rect_iou(a, b) for b in boxes_b))
    for b in boxes_b:
        scores.append(max(rect_iou(b, a) for a in boxes_a))
    return sum(scores) / len(scores)


def check_notes_nonempty(zf: zipfile.ZipFile, slide_rels: dict[str, str]) -> bool:
    """Return True if linked notesSlide contains non-empty speaker notes text."""
    for target in slide_rels.values():
        if "notesSlides/" in target and target.endswith(".xml"):
            nroot = parse_xml(zf, target)
            if nroot is None:
                continue
            chunks = [
                (t.text or "").strip()
                for t in nroot.findall(".//a:t", NS)
                if (t.text or "").strip() and not (t.text or "").strip().isdigit()
            ]
            if chunks:
                return True
    return False


def check_transition(slide_root: ET.Element) -> str | None:
    """Return transition local tag name if present on slide."""
    trans = slide_root.find("p:transition", NS)
    if trans is None:
        return None
    for child in trans:
        name = child.tag.split("}")[-1]
        if name not in ("extLst",):
            return name
    return "present"


def audit_pptx(pptx_path: Path, mode: str, level: str) -> dict:
    """Run all OpenXML checks and return structured report dictionary."""
    findings: list[Finding] = []
    all_fonts: set[str] = set()
    prev_layout: list[Rect] | None = None
    prev_slide_label = ""
    consecutive_similar = 0
    notes_present_count = 0
    transitions_found: list[str] = []

    with zipfile.ZipFile(pptx_path, "r") as zf:
        zip_names = set(zf.namelist())
        slide_w, slide_h = get_slide_size_inches(zf)
        aspect = slide_w / slide_h if slide_h > 0 else 0
        if abs(aspect - (16.0 / 9.0)) > 0.08:
            findings.append(
                Finding(
                    "WARN",
                    "ASPECT_RATIO",
                    "Deck",
                    f"画布比例为 {slide_w:.2f}×{slide_h:.2f} in ({aspect:.2f}:1)，非标准 16:9。",
                    "现代投影与线上演示优先锁定 16:9 (13.333×7.5 in)，特殊打印/小红书场景可忽略。",
                )
            )

        slides = get_ordered_slides(zf)
        if not slides:
            return {
                "file": str(pptx_path),
                "slides": 0,
                "error": "No slide XML files found inside .pptx archive.",
                "findings": [],
            }

        margin_x = 0.45
        margin_y = 0.35
        if mode == "speak":
            min_body_warn, min_body_err = 18.0, 14.0
            max_cjk_warn, max_cjk_err = 80, 130
            max_word_warn, max_word_err = 45, 75
        else:
            min_body_warn, min_body_err = 11.0, 9.5
            max_cjk_warn, max_cjk_err = 180, 260
            max_word_warn, max_word_err = 120, 180

        for idx, slide_part in enumerate(slides, start=1):
            label = f"Slide {idx}"
            sroot = parse_xml(zf, slide_part)
            if sroot is None:
                findings.append(Finding("ERROR", "XML_PARSE", label, f"无法解析 {slide_part}", "检查 .pptx 是否损坏。"))
                continue
            srels = load_rels(zf, slide_part)
            findings.extend(check_ooxml_repair_safety(sroot, srels, zip_names, label))
            findings.extend(check_cjk_no_ea(sroot, label))
            if check_notes_nonempty(zf, srels):
                notes_present_count += 1

            trans = check_transition(sroot)
            if trans:
                transitions_found.append(trans)
                if trans in BANNED_TRANSITIONS:
                    findings.append(
                        Finding(
                            "WARN",
                            "FLASHY_TRANSITION",
                            label,
                            f"检测到花哨转场 `{trans}`。",
                            "替换为 Morph（平滑切换）或 Fade（淡出 0.3–0.5s）。",
                        )
                    )

            if has_background_pure_black(sroot):
                findings.append(
                    Finding(
                        "ERROR",
                        "PURE_BLACK_BG",
                        label,
                        "背景使用纯黑 #000000 死底。",
                        "改为带色温倾向的深色（如 #0E111B / #12161F / #1A1816）。",
                    )
                )

            sp_tree = sroot.find(".//p:cSld/p:spTree", NS)
            text_boxes: list[tuple[Rect, str, list[float]]] = []
            layout_boxes: list[Rect] = []
            round_rect_count = 0
            accent_stripe_count = 0
            defensive_micro_count = 0
            slide_accent_hues: set[int] = set()
            slide_cjk = 0
            slide_words = 0
            has_table = False

            def _record_accent_hue(hex_val: Optional[str]) -> None:
                if not hex_val or len(hex_val) != 6:
                    return
                try:
                    r_v, g_v, b_v = int(hex_val[0:2], 16) / 255.0, int(hex_val[2:4], 16) / 255.0, int(hex_val[4:6], 16) / 255.0
                except ValueError:
                    return
                mx, mn = max(r_v, g_v, b_v), min(r_v, g_v, b_v)
                delta = mx - mn
                sat = 0.0 if mx == 0 else delta / mx
                if sat < 0.35 or mx < 0.25:
                    return  # ignore neutral white/black/grey
                if delta == 0:
                    return
                if mx == r_v:
                    hue = (60 * ((g_v - b_v) / delta)) % 360
                elif mx == g_v:
                    hue = (60 * ((b_v - r_v) / delta + 2)) % 360
                else:
                    hue = (60 * ((r_v - g_v) / delta + 4)) % 360
                slide_accent_hues.add(int(hue // 35))

            for elem in iter_top_shapes(sp_tree):
                tag = elem.tag.split("}")[-1]
                rect = extract_xfrm_rect(elem)

                if tag == "graphicFrame":
                    if elem.find(".//a:tbl", NS) is not None:
                        has_table = True
                        for tnode in elem.findall(".//a:t", NS):
                            if tnode.text:
                                if EMOJI_RE.search(tnode.text):
                                    findings.append(
                                        Finding("WARN", "EMOJI_IN_TABLE", label, "表格中检测到 Emoji。", "改为文字状态或统一矢量图标。")
                                    )
                    if rect and rect.w > 0.3 and rect.h > 0.3:
                        layout_boxes.append(rect)
                    continue

                if tag == "sp":
                    sp_pr = elem.find("p:spPr", NS)
                    # Pure black full-bleed backdrop shape
                    if rect and rect.w >= slide_w * 0.9 and rect.h >= slide_h * 0.9:
                        if solid_fill_hex(sp_pr) in PURE_BLACK_HEX:
                            findings.append(
                                Finding(
                                    "ERROR",
                                    "PURE_BLACK_RECT",
                                    label,
                                    "全出血底层矩形使用纯黑 #000000。",
                                    "改为倾向深色（如 #0E111B 或 #141923）。",
                                )
                            )
                    prst = sp_pr.find("a:prstGeom", NS) if sp_pr is not None else None
                    fill_hex = solid_fill_hex(sp_pr)
                    _record_accent_hue(fill_hex)
                    if prst is not None and prst.attrib.get("prst") == "roundRect":
                        if rect and rect.w >= 1.2 and rect.h >= 0.8:
                            round_rect_count += 1
                    # Detect decorative narrow vertical/horizontal colored accent stripes (border-left/top AI tell)
                    if rect and fill_hex and fill_hex not in ("FFFFFF", "000000", "F5F5F5", "E5E7EB", "CBD5E1"):
                        is_v_stripe = rect.w <= 0.09 and rect.h >= 0.45 and rect.h <= 4.0
                        is_h_stripe = rect.h <= 0.09 and rect.w >= 0.45 and rect.w <= 4.5
                        if (is_v_stripe or is_h_stripe) and not extract_text_and_metrics(elem)[0]:
                            accent_stripe_count += 1

                    txt, sizes, fonts = extract_text_and_metrics(elem)
                    all_fonts.update(fonts)
                    if txt and rect:
                        # Detect defensive ALL-CAPS English micro-chrome in corners/edges
                        stripped = txt.strip()
                        if (
                            sizes
                            and max(sizes) <= 11.5
                            and len(stripped) >= 12
                            and not CJK_RE.search(stripped)
                            and stripped == stripped.upper()
                            and re.search(r"[A-Z]{4,}", stripped)
                        ):
                            defensive_micro_count += 1
                        # Skip header chrome / footer / slide number strip for strict body checks
                        is_footer = (rect.y >= slide_h * 0.86 or rect.y <= 0.55) and len(txt) <= 80
                        # Allow crisp micro-labels / chart ticks / unit tags (>= 10pt, short text <= 18 chars)
                        # so authors don't destroy typographic hierarchy by blowing up all labels to 19px
                        is_micro_label = len(txt.strip()) <= 18 and bool(sizes) and min(sizes) >= 10.0
                        cjk, words = count_units(txt)
                        if not is_footer:
                            slide_cjk += cjk
                            slide_words += words
                            text_boxes.append((rect, txt, sizes))
                            if rect.w >= 0.8 and rect.h >= 0.25:
                                layout_boxes.append(rect)

                            # Clipped text check (ERROR) vs tight safe margin (WARN)
                            if (
                                rect.x < -0.05
                                or rect.y < -0.05
                                or rect.x2 > slide_w + 0.05
                                or rect.y2 > slide_h + 0.05
                            ):
                                # Allow huge display watermark text to bleed intentionally if > 60pt
                                is_display_bleed = bool(sizes) and max(sizes) >= 60.0 and level in ("L2", "L3")
                                if not is_display_bleed:
                                    findings.append(
                                        Finding(
                                            "ERROR",
                                            "TEXT_CLIPPED",
                                            label,
                                            f"文本框「{txt[:18]}…」超出画布边界，可能被裁切。",
                                            "收拢文本框至画布安全区内（图片/装饰形状允许破边出血，文字不行）。",
                                        )
                                    )
                            elif (
                                rect.x < margin_x - 0.1
                                or rect.y < margin_y - 0.1
                                or rect.x2 > slide_w - margin_x + 0.1
                                or rect.y2 > slide_h - margin_y + 0.1
                            ):
                                is_display_bleed = bool(sizes) and max(sizes) >= 60.0
                                if not is_display_bleed:
                                    findings.append(
                                        Finding(
                                            "WARN",
                                            "TIGHT_TEXT_MARGIN",
                                            label,
                                            f"文本框「{txt[:18]}…」过于贴近边缘。",
                                            f"常规文字建议留出 >= {margin_x}in 左右 / {margin_y}in 上下投影安全边距。",
                                        )
                                    )

                            # Font size check (exempt short crisp chart/table micro-labels >= 10pt)
                            if sizes and not is_micro_label:
                                min_sz = min(sizes)
                                if min_sz < min_body_err:
                                    findings.append(
                                        Finding(
                                            "ERROR",
                                            "FONT_TOO_SMALL",
                                            label,
                                            f"检测到过小字号 {min_sz:.1f}pt（「{txt[:16]}…」），{mode} 模式正文底线 >= {min_body_err:.0f}pt。",
                                            "精简文字或拆分页面；细节移入 Speaker Notes。",
                                        )
                                    )
                                elif min_sz < min_body_warn:
                                    findings.append(
                                        Finding(
                                            "WARN",
                                            "FONT_SMALL",
                                            label,
                                            f"字号偏小 {min_sz:.1f}pt（「{txt[:16]}…」），{mode} 模式建议正文 >= {min_body_warn:.0f}pt。",
                                            "投影场合建议正文 >= 18pt，保障后排可读。",
                                        )
                                    )

                        if EMOJI_RE.search(txt):
                            findings.append(
                                Finding(
                                    "ERROR",
                                    "EMOJI_RESIDUE",
                                    label,
                                    f"检测到 Emoji 残留：「{txt[:22]}…」。",
                                    "替换为统一线宽的双色线性矢量图标或纯文字层级。",
                                )
                            )

                        wrap_hit = check_office_wrap_risk(elem, rect)
                        if wrap_hit is not None:
                            w_txt, w_sz, w_box, w_est = wrap_hit
                            sev = "ERROR" if w_sz >= 24.0 else "WARN"
                            findings.append(
                                Finding(
                                    sev,
                                    "OFFICE_WRAP_RISK",
                                    label,
                                    f"单行文本框「{w_txt[:18]}」({w_sz:.0f}pt) 宽 {w_box:.0f}pt < Office 预估宽 {w_est:.0f}pt 且启用了自动换行，在 PowerPoint/WPS/Keynote 中极易意外折行撞字。",
                                    "对单行文本设置 wrap='none' (tf.word_wrap=False) 并扩宽文本框 >= 14% 余量；HTML 中禁止对大数字/标题不设 width 并叠负 letter-spacing。",
                                )
                            )
                    elif rect and rect.w >= 1.2 and rect.h >= 0.8:
                        layout_boxes.append(rect)

                elif tag == "pic" and rect:
                    blip = elem.find(".//a:blip", NS)
                    rid = blip.attrib.get(f"{{{NS['r']}}}embed") if blip is not None else None
                    if rid and rid in srels:
                        img_part = srels[rid]
                        if img_part in zf.namelist():
                            dims = get_image_size(zf.read(img_part))
                            if dims and rect.w > 0 and rect.h > 0:
                                img_w, img_h = dims
                                # Account for srcRect cropping (values in 1/1000 of percent)
                                src_rect = elem.find(".//a:srcRect", NS)
                                l_crop = int(src_rect.attrib.get("l", "0")) / 100000.0 if src_rect is not None else 0.0
                                r_crop = int(src_rect.attrib.get("r", "0")) / 100000.0 if src_rect is not None else 0.0
                                t_crop = int(src_rect.attrib.get("t", "0")) / 100000.0 if src_rect is not None else 0.0
                                b_crop = int(src_rect.attrib.get("b", "0")) / 100000.0 if src_rect is not None else 0.0
                                eff_w = img_w * max(0.05, 1.0 - l_crop - r_crop)
                                eff_h = img_h * max(0.05, 1.0 - t_crop - b_crop)
                                nat_ratio = eff_w / eff_h
                                ren_ratio = rect.w / rect.h
                                distortion = abs(nat_ratio - ren_ratio) / nat_ratio
                                if distortion > 0.08:
                                    findings.append(
                                        Finding(
                                            "ERROR",
                                            "IMAGE_STRETCHED",
                                            label,
                                            f"图片 {posixpath.basename(img_part)} 比例失真 {distortion * 100:.1f}%（原 {nat_ratio:.2f} vs 现 {ren_ratio:.2f}）。",
                                            "改为等比缩放并使用 PowerPoint Crop 裁切适配。",
                                        )
                                    )
                    if rect.w >= 1.2 and rect.h >= 1.0 and not (rect.w >= slide_w * 0.9 and rect.h >= slide_h * 0.9):
                        layout_boxes.append(rect)

            # Text density checks (skip tables)
            if not has_table:
                if slide_cjk > max_cjk_err or slide_words > max_word_err:
                    findings.append(
                        Finding(
                            "ERROR",
                            "SLIDE_OVERLOADED",
                            label,
                            f"单页文字过多（{slide_cjk} 汉字 / {slide_words} 词），超出 {mode} 模式上限。",
                            "拆分为 2 页并删掉修饰词；完整论据迁至 Speaker Notes。",
                        )
                    )
                elif slide_cjk > max_cjk_warn or slide_words > max_word_warn:
                    findings.append(
                        Finding(
                            "WARN",
                            "SLIDE_DENSE",
                            label,
                            f"单页偏密（{slide_cjk} 汉字 / {slide_words} 词），接近 {mode} 模式上限。",
                            "精简为 1 个核心判断句 + 关键支撑数字。",
                        )
                    )

            # Card soup check
            if round_rect_count >= 4:
                findings.append(
                    Finding(
                        "WARN",
                        "CARD_SOUP",
                        label,
                        f"单页出现 {round_rect_count} 个大尺寸圆角矩形卡片。",
                        "改用无框微色阶分层、极坐标/破边构图或发丝线排版，告别圆角积木汤。",
                    )
                )

            # v3.2 P0: Decorative accent stripe spam check
            if accent_stripe_count >= 3:
                findings.append(
                    Finding(
                        "WARN",
                        "ACCENT_STRIPE_SPAM",
                        label,
                        f"单页出现 {accent_stripe_count} 处窄彩色竖向/横向装饰条（典型 AI 卡片装饰味）。",
                        "删掉每组文字左缘/顶缘的彩色装饰条，改用字号层级、对齐轴线与 1px 中性发丝线区分结构。",
                    )
                )

            # v3.2 P0: Defensive ALL-CAPS micro-chrome clutter check
            if defensive_micro_count >= 3:
                findings.append(
                    Finding(
                        "WARN",
                        "DEFENSIVE_MICRO_CHROME",
                        label,
                        f"单页堆砌了 {defensive_micro_count} 处全大写小字英文装饰角标/眉题（繁琐防御性小字）。",
                        "删除四角无信息增量的英文装饰标签与自夸角标，每页最多保留 1 处真实数据口径或页码。",
                    )
                )

            # v3.2 P0: Multi-accent color clutter check
            if len(slide_accent_hues) >= 4:
                findings.append(
                    Finding(
                        "WARN",
                        "MULTI_ACCENT_CLUTTER",
                        label,
                        f"单页同时混用 {len(slide_accent_hues)} 种高饱和色相（多色堆砌易显 AI 仪表盘感）。",
                        "收敛为「黑白灰阶 + 1 个主强调色」（必要时最多加 1 个警示红），其余系列退回中性灰。",
                    )
                )

            # Accidental text-on-text collision check (allows image/shape behind text)
            for i in range(len(text_boxes)):
                r1, t1, _ = text_boxes[i]
                for j in range(i + 1, len(text_boxes)):
                    r2, t2, _ = text_boxes[j]
                    inter = intersection_area(r1, r2)
                    if inter <= 0:
                        continue
                    min_area = min(r1.area, r2.area)
                    if min_area > 0 and (inter / min_area) > 0.15:
                        findings.append(
                            Finding(
                                "ERROR",
                                "TEXT_COLLISION",
                                label,
                                f"文本框互相重叠（「{t1[:12]}…」与「{t2[:12]}…」，重合 {inter / min_area * 100:.0f}%）。",
                                "调整坐标/行距消除文字互撞（图片压巨字放行，文字撞文字严禁）。",
                            )
                        )

            # Adjacent layout repetition check
            if prev_layout is not None:
                sim = layout_similarity(prev_layout, layout_boxes)
                if sim >= 0.72:
                    consecutive_similar += 1
                    if consecutive_similar >= 2:
                        findings.append(
                            Finding(
                                "WARN",
                                "REPETITIVE_LAYOUT",
                                f"{prev_slide_label}–{label}",
                                f"连续多页版式骨架高度雷同（相似度 {sim:.2f}）。",
                                "打断模板连击：插入呼吸页或切换 G1–G6 不同空间语法（同构产品对比连击可豁免）。",
                            )
                        )
                else:
                    consecutive_similar = 0
            prev_layout = layout_boxes
            prev_slide_label = label

        total_slides = len(slides)
        if len(all_fonts) > 3:
            findings.append(
                Finding(
                    "WARN",
                    "FONT_SPRAWL",
                    "Deck",
                    f"全套使用了 {len(all_fonts)} 个字体：{', '.join(sorted(all_fonts)[:6])}。",
                    "收敛为最多 2 个字族（如 1 个无衬线主力 + 1 个衬线或窄体数字搭档）。",
                )
            )

        notes_ratio = notes_present_count / total_slides if total_slides else 0.0
        if mode == "speak" and notes_ratio < 0.6:
            findings.append(
                Finding(
                    "WARN",
                    "LOW_SPEAKER_NOTES",
                    "Deck",
                    f"演讲模式 Speaker Notes 覆盖率仅 {notes_present_count}/{total_slides} ({notes_ratio * 100:.0f}%)。",
                    "把精简掉的口述论据、数据口径与过渡语补入 Speaker Notes。",
                )
            )

    errors = sum(1 for f in findings if f.severity == "ERROR")
    warns = sum(1 for f in findings if f.severity == "WARN")
    return {
        "file": str(pptx_path),
        "slides": total_slides,
        "canvas_inches": [round(slide_w, 3), round(slide_h, 3)],
        "mode": mode,
        "level": level,
        "fonts_used": sorted(all_fonts),
        "speaker_notes_coverage": f"{notes_present_count}/{total_slides}",
        "transitions_count": len(transitions_found),
        "summary": {"errors": errors, "warnings": warns},
        "findings": [asdict(f) for f in findings],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit editable .pptx decks against human-craft-ppt standards.")
    parser.add_argument("pptx", type=Path, help="Path to the .pptx file")
    parser.add_argument("--mode", choices=["speak", "read"], default="speak", help="Consumption mode (default: speak)")
    parser.add_argument("--level", choices=["L1", "L2", "L3"], default="L2", help="Restraint level (default: L2)")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    if not args.pptx.is_file():
        print(f"Error: file not found: {args.pptx}", file=sys.stderr)
        return 2
    if not zipfile.is_zipfile(args.pptx):
        print(f"Error: not a valid .pptx zip archive: {args.pptx}", file=sys.stderr)
        return 2

    report = audit_pptx(args.pptx, args.mode, args.level)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"=== Human-Craft PPT Audit: {report['file']} ===")
        print(
            f"Slides: {report['slides']} | Canvas: {report['canvas_inches'][0]}x{report['canvas_inches'][1]} in | "
            f"Mode: {report['mode']} | Level: {report['level']}"
        )
        print(
            f"Fonts: {', '.join(report['fonts_used']) or 'theme-default'} | "
            f"Notes: {report['speaker_notes_coverage']} | Transitions: {report['transitions_count']}"
        )
        print(f"Summary: {report['summary']['errors']} ERROR, {report['summary']['warnings']} WARN")
        for f in report["findings"]:
            print(f"[{f['severity']}] {f['slide']} · {f['code']}: {f['message']}")
            print(f"        -> {f['suggestion']}")
    return 1 if report["summary"]["errors"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
