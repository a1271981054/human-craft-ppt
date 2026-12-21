#!/usr/bin/env python3
"""Convert a 1280x720 HTML slide deck into a high-fidelity editable .pptx.

Architecture (best of both worlds):
1. Renders each <section class="slide"> in headless Chrome via Playwright at 2x
   DPI (2560x1440) WITH text nodes & tables temporarily hidden, capturing crisp
   CSS gradients, shadows, blurs, hairlines, cards, SVG graphics, and photos as
   a clean text-free background plate.
2. Extracts exact DOM bounding boxes, computed typography, colors, alignment,
   and line-height for every leaf text element and <table> inside each slide,
   rebuilding them as 100% native editable PowerPoint textboxes and tables on
   top of the plate.
3. Also exports full rendered slide PNGs (with text visible) plus a thumbnail
   contact sheet so humans and blind-review subagents can inspect real pixels.

Usage:
    uv run --with python-pptx --with pillow --with playwright python3 html_to_pptx.py deck.html out.pptx --preview-dir ./preview
"""

from __future__ import annotations

import argparse
import io
import math
import re
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

SLIDE_PX_W = 1280
SLIDE_PX_H = 720
SLIDE_IN_W = 13.333333
SLIDE_IN_H = 7.5
PX_TO_IN = SLIDE_IN_W / SLIDE_PX_W  # 1/96 in
PX_TO_PT = 0.75  # 96 dpi CSS px -> pt

RGB_RE = re.compile(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")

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


def _insert_in_schema_order(parent, child, order: tuple[str, ...]) -> None:
    """Insert an OxmlElement child into parent respecting ECMA-376 child sequence."""
    local = child.tag.split("}", 1)[1] if "}" in child.tag else child.tag
    target_rank = order.index(local) if local in order else len(order)
    for idx, existing in enumerate(list(parent)):
        elocal = existing.tag.split("}", 1)[1] if "}" in existing.tag else existing.tag
        erank = order.index(elocal) if elocal in order else len(order)
        if erank > target_rank:
            parent.insert(idx, child)
            return
    parent.append(child)


def parse_css_color(value: str) -> tuple[RGBColor, float]:
    """Return (RGBColor, alpha 0..1) from computed CSS color string."""
    m = RGB_RE.match(value or "")
    if not m:
        return (RGBColor(0x1A, 0x23, 0x28), 1.0)
    r = max(0, min(255, int(round(float(m.group(1))))))
    g = max(0, min(255, int(round(float(m.group(2))))))
    b = max(0, min(255, int(round(float(m.group(3))))))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    return (RGBColor(r, g, b), a)


def map_font(font_family: str) -> str:
    """Pick clean primary font name from CSS font-family stack."""
    first = (font_family or "").split(",")[0].strip().strip('"').strip("'")
    low = first.lower()
    if any(k in low for k in ("pingfang", "noto sans sc", "hiragino", "heiti", "yahei")):
        return "PingFang SC"
    if any(k in low for k in ("helvetica", "inter", "sf pro", "arial", "din")):
        return "Helvetica Neue"
    if any(k in low for k in ("songti", "serif", "georgia", "source han serif")):
        return "Songti SC"
    return first or "PingFang SC"


def map_align(text_align: str) -> PP_ALIGN:
    low = (text_align or "").lower()
    if low == "center":
        return PP_ALIGN.CENTER
    if low in ("right", "end"):
        return PP_ALIGN.RIGHT
    if low == "justify":
        return PP_ALIGN.JUSTIFY
    return PP_ALIGN.LEFT


def set_run_font(run, font_name: str, size_pt: float, color: RGBColor, bold: bool, letter_spacing_pt: float = 0.0) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.font.bold = bold
    rpr = run._r.get_or_add_rPr()
    if CJK_RE.search(run.text or ""):
        rpr.set("lang", "zh-CN")
    if abs(letter_spacing_pt) >= 0.15:
        spc_val = max(-400000, min(400000, int(round(letter_spacing_pt * 100))))
        rpr.set("spc", str(spc_val))
    for tag in ("a:ea", "a:cs"):
        old = rpr.find(qn(tag))
        if old is not None:
            rpr.remove(old)
        el = OxmlElement(tag)
        el.set("typeface", font_name)
        _insert_in_schema_order(rpr, el, RPR_ORDER)


def add_fade_transition(slide) -> None:
    sld = slide._element
    trans = OxmlElement("p:transition")
    trans.set("spd", "med")
    trans.append(OxmlElement("p:fade"))
    ext = sld.find(qn("p:extLst"))
    if ext is not None:
        sld.insert(list(sld).index(ext), trans)
    else:
        sld.append(trans)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for tag, spec in (("a:lnL", left), ("a:lnR", right), ("a:lnT", top), ("a:lnB", bottom)):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(tag)
        if spec is None:
            ln.set("w", "0")
            ln.append(OxmlElement("a:noFill"))
        else:
            hex_color, width_pt = spec
            ln.set("w", str(int(width_pt * 12700)))
            ln.set("cap", "flat")
            ln.set("cmpd", "sng")
            ln.set("algn", "ctr")
            sf = OxmlElement("a:solidFill")
            clr = OxmlElement("a:srgbClr")
            clr.set("val", hex_color)
            sf.append(clr)
            ln.append(sf)
        _insert_in_schema_order(tcPr, ln, TCPR_ORDER)


def rgb_to_hex(c: RGBColor) -> str:
    return f"{c[0]:02X}{c[1]:02X}{c[2]:02X}"


def make_contact_sheet(png_paths: list[Path], dst: Path, cols: int = 4) -> None:
    """Stitch slide previews into a single grid image for deck-level pacing QA."""
    if not png_paths:
        return
    tw, th = 640, 360
    pad = 24
    rows = math.ceil(len(png_paths) / cols)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (232, 235, 237))
    for i, p in enumerate(png_paths):
        img = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r = i // cols
        c = i % cols
        sheet.paste(img, (pad + c * (tw + pad), pad + r * (th + pad)))
    sheet.save(dst, format="PNG")


EXTRACT_JS = """
(slideEl) => {
  const sRect = slideEl.getBoundingClientRect();
  const textItems = [];
  const tableItems = [];
  const hideEls = [];

  // 1. Collect explicit tables (or all <table>)
  const tables = Array.from(slideEl.querySelectorAll('table'));
  const insideTable = new Set();
  for (const tbl of tables) {
    const tr = tbl.getBoundingClientRect();
    const rows = [];
    const colWidths = [];
    const rowHeights = [];
    const trEls = Array.from(tbl.querySelectorAll('tr'));
    for (let rIdx = 0; rIdx < trEls.length; rIdx++) {
      const trEl = trEls[rIdx];
      rowHeights.push(trEl.getBoundingClientRect().height);
      const rowCells = [];
      const cells = Array.from(trEl.querySelectorAll('th, td'));
      for (let cIdx = 0; cIdx < cells.length; cIdx++) {
        const cell = cells[cIdx];
        insideTable.add(cell);
        cell.querySelectorAll('*').forEach(el => insideTable.add(el));
        const cr = cell.getBoundingClientRect();
        if (rIdx === 0) colWidths.push(cr.width);
        const cs = getComputedStyle(cell);
        rowCells.push({
          text: (cell.innerText || '').trim(),
          color: cs.color,
          bg: cs.backgroundColor,
          fontSize: parseFloat(cs.fontSize) || 16,
          fontWeight: parseInt(cs.fontWeight, 10) || 400,
          fontFamily: cs.fontFamily,
          textAlign: cs.textAlign,
          borderTopWidth: parseFloat(cs.borderTopWidth) || 0,
          borderTopColor: cs.borderTopColor,
          borderBottomWidth: parseFloat(cs.borderBottomWidth) || 0,
          borderBottomColor: cs.borderBottomColor,
          padL: parseFloat(cs.paddingLeft) || 10,
          padR: parseFloat(cs.paddingRight) || 10,
          padT: parseFloat(cs.paddingTop) || 6,
          padB: parseFloat(cs.paddingBottom) || 6,
        });
      }
      rows.push(rowCells);
    }
    tableItems.push({
      x: tr.left - sRect.left,
      y: tr.top - sRect.top,
      w: tr.width,
      h: tr.height,
      colWidths,
      rowHeights,
      rows,
    });
    hideEls.push(tbl);
  }

  // 2. Collect editable text blocks: elements marked data-pptx="text" OR leaf text elements
  const explicitText = Array.from(slideEl.querySelectorAll('[data-pptx="text"]')).filter(el => !insideTable.has(el));
  const explicitSet = new Set(explicitText);
  const insideExplicit = new Set();
  for (const el of explicitText) {
    el.querySelectorAll('*').forEach(ch => insideExplicit.add(ch));
  }

  const candidates = [...explicitText];
  const allEls = Array.from(slideEl.querySelectorAll('*'));
  for (const el of allEls) {
    if (insideTable.has(el) || explicitSet.has(el) || insideExplicit.has(el)) continue;
    if (el.closest('svg') || el.tagName === 'SVG' || el.tagName === 'SCRIPT' || el.tagName === 'STYLE') continue;
    if (el.getAttribute('data-pptx') === 'baked') continue;
    if (el.closest('[data-pptx="baked"]')) continue;
    // Skip elements containing child elements other than <br>
    const nonBrChildren = Array.from(el.children).filter(ch => ch.tagName !== 'BR');
    if (nonBrChildren.length > 0) continue;
    const raw = (el.innerText || '').trim();
    if (!raw) continue;
    candidates.push(el);
  }

  for (const el of candidates) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
    const rect = el.getBoundingClientRect();
    if (rect.width < 2 || rect.height < 2) continue;
    const raw = (el.innerText || '').replace(/\\r/g, '').trim();
    if (!raw) continue;

    // Extract runs when element has inline spans
    const lineHeightPx = parseFloat(cs.lineHeight);
    const fontSizePx = parseFloat(cs.fontSize) || 16;
    const lineSpacing = (!isNaN(lineHeightPx) && fontSizePx > 0) ? (lineHeightPx / fontSizePx) : 1.2;

    const runs = [];
    const childNodes = Array.from(el.childNodes);
    const hasRichInline = childNodes.some(n => n.nodeType === 1 && n.tagName !== 'BR');
    if (hasRichInline) {
      for (const n of childNodes) {
        if (n.nodeType === 3) {
          if (n.textContent) {
            runs.push({
              text: n.textContent,
              color: cs.color,
              fontSize: fontSizePx,
              fontWeight: parseInt(cs.fontWeight, 10) || 400,
              fontFamily: cs.fontFamily,
            });
          }
        } else if (n.nodeType === 1) {
          if (n.tagName === 'BR') {
            runs.push({ text: '\\n', br: true });
          } else {
            const ncs = getComputedStyle(n);
            runs.push({
              text: n.innerText || '',
              color: ncs.color,
              fontSize: parseFloat(ncs.fontSize) || fontSizePx,
              fontWeight: parseInt(ncs.fontWeight, 10) || 400,
              fontFamily: ncs.fontFamily,
            });
          }
        }
      }
    }

    // Detect whether browser rendered this element on a single visual line
    let visualLines = 1;
    try {
      const range = document.createRange();
      range.selectNodeContents(el);
      const cRects = Array.from(range.getClientRects()).filter(r => r.width > 0.5 && r.height > 0.5);
      if (cRects.length > 0) {
        const lineTops = [];
        const tol = Math.max(4, fontSizePx * 0.42);
        for (const cr of cRects) {
          if (!lineTops.some(y => Math.abs(y - cr.top) < tol)) lineTops.push(cr.top);
        }
        visualLines = lineTops.length;
      }
    } catch (e) {}
    const hasExplicitBreak = raw.includes('\\n') || !!el.querySelector('br');
    const isSingleLine = !hasExplicitBreak && visualLines <= 1;

    textItems.push({
      x: rect.left - sRect.left,
      y: rect.top - sRect.top,
      w: rect.width,
      h: rect.height,
      padL: parseFloat(cs.paddingLeft) || 0,
      padR: parseFloat(cs.paddingRight) || 0,
      padT: parseFloat(cs.paddingTop) || 0,
      padB: parseFloat(cs.paddingBottom) || 0,
      text: raw,
      runs,
      color: cs.color,
      fontSize: fontSizePx,
      fontWeight: parseInt(cs.fontWeight, 10) || 400,
      fontFamily: cs.fontFamily,
      textAlign: cs.textAlign,
      lineSpacing,
      letterSpacing: parseFloat(cs.letterSpacing) || 0,
      isSingleLine,
      display: cs.display,
      alignItems: cs.alignItems,
      hasBg: cs.backgroundColor && !cs.backgroundColor.endsWith(', 0)') && cs.backgroundColor !== 'transparent',
    });
    hideEls.push(el);
  }

  // Temporarily hide text & tables so plate screenshot keeps backgrounds/cards/SVGs/borders clean
  window.__pptxHiddenRestore = [];
  for (const el of hideEls) {
    window.__pptxHiddenRestore.push({
      el,
      color: el.style.color,
      visibility: el.style.visibility,
      isTable: el.tagName === 'TABLE',
      children: el.tagName === 'TABLE' ? null : Array.from(el.querySelectorAll('*')).map(c => ({ c, color: c.style.color })),
    });
    if (el.tagName === 'TABLE') {
      el.style.visibility = 'hidden';
    } else {
      // Keep element box/background/border visible on plate, make text invisible
      el.style.color = 'transparent';
      el.querySelectorAll('*').forEach(c => { c.style.color = 'transparent'; });
    }
  }

  return {
    notes: slideEl.getAttribute('data-notes') || '',
    textItems,
    tableItems,
  };
}
"""

RESTORE_JS = """
() => {
  const list = window.__pptxHiddenRestore || [];
  for (const item of list) {
    if (item.isTable) {
      item.el.style.visibility = item.visibility;
    } else {
      item.el.style.color = item.color;
      if (item.children) {
        for (const ch of item.children) ch.c.style.color = ch.color;
      }
    }
  }
  window.__pptxHiddenRestore = [];
}
"""


def find_chrome() -> str | None:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    return None


def convert_html_to_pptx(html_path: Path, out_pptx: Path, preview_dir: Path | None = None) -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_IN_W)
    prs.slide_height = Inches(SLIDE_IN_H)
    blank = prs.slide_layouts[6]

    if preview_dir:
        preview_dir.mkdir(parents=True, exist_ok=True)
    plate_paths: list[Path] = []
    preview_paths: list[Path] = []

    exe = find_chrome()
    launch_kwargs = {"headless": True}
    if exe:
        launch_kwargs["executable_path"] = exe

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        context = browser.new_context(
            viewport={"width": SLIDE_PX_W, "height": SLIDE_PX_H},
            device_scale_factor=2,
        )
        page = context.new_page()
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
        page.wait_for_timeout(400)

        slides = page.locator("section.slide")
        count = slides.count()
        if count == 0:
            raise RuntimeError("No <section class='slide'> elements found in HTML.")

        for idx in range(count):
            slide_loc = slides.nth(idx)
            slide_loc.scroll_into_view_if_needed()
            page.wait_for_timeout(120)

            # 1. Capture full rendered PNG preview (with text visible)
            if preview_dir:
                prev_file = preview_dir / f"slide_{idx + 1:02d}.png"
                slide_loc.screenshot(path=str(prev_file))
                preview_paths.append(prev_file)

            # 2. Extract native editable DOM items & hide text for clean plate
            data = slide_loc.evaluate(EXTRACT_JS)
            page.wait_for_timeout(60)
            plate_bytes = slide_loc.screenshot()
            page.evaluate(RESTORE_JS)

            # 3. Build native PPTX slide
            slide = prs.slides.add_slide(blank)
            add_fade_transition(slide)
            slide.shapes.add_picture(
                io.BytesIO(plate_bytes),
                Inches(0),
                Inches(0),
                Inches(SLIDE_IN_W),
                Inches(SLIDE_IN_H),
            )

            # 4. Native editable tables
            for t in data["tableItems"]:
                rows = t["rows"]
                n_rows = len(rows)
                n_cols = len(rows[0]) if rows else 0
                if not n_rows or not n_cols:
                    continue
                tshape = slide.shapes.add_table(
                    n_rows,
                    n_cols,
                    Inches(t["x"] * PX_TO_IN),
                    Inches(t["y"] * PX_TO_IN),
                    Inches(t["w"] * PX_TO_IN),
                    Inches(t["h"] * PX_TO_IN),
                )
                tbl = tshape.table
                for c_idx, cw in enumerate(t["colWidths"][:n_cols]):
                    tbl.columns[c_idx].width = Inches(max(0.4, cw * PX_TO_IN))
                for r_idx, rh in enumerate(t["rowHeights"][:n_rows]):
                    tbl.rows[r_idx].height = Inches(max(0.3, rh * PX_TO_IN))

                for r_idx, row in enumerate(rows):
                    for c_idx, cell_d in enumerate(row[:n_cols]):
                        cell = tbl.cell(r_idx, c_idx)
                        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                        cell.margin_left = Inches(cell_d["padL"] * PX_TO_IN)
                        cell.margin_right = Inches(cell_d["padR"] * PX_TO_IN)
                        cell.margin_top = Inches(cell_d["padT"] * PX_TO_IN)
                        cell.margin_bottom = Inches(cell_d["padB"] * PX_TO_IN)
                        bg_rgb, bg_a = parse_css_color(cell_d["bg"])
                        if bg_a > 0.05:
                            cell.fill.solid()
                            cell.fill.fore_color.rgb = bg_rgb
                        else:
                            cell.fill.background()

                        top_b = None
                        bot_b = None
                        if cell_d["borderTopWidth"] >= 0.5:
                            tc, _ = parse_css_color(cell_d["borderTopColor"])
                            top_b = (rgb_to_hex(tc), cell_d["borderTopWidth"] * PX_TO_PT)
                        if cell_d["borderBottomWidth"] >= 0.5:
                            bc, _ = parse_css_color(cell_d["borderBottomColor"])
                            bot_b = (rgb_to_hex(bc), cell_d["borderBottomWidth"] * PX_TO_PT)
                        set_cell_borders(cell, top=top_b, bottom=bot_b, left=None, right=None)

                        tf = cell.text_frame
                        tf.word_wrap = True
                        lines = cell_d["text"].split("\n")
                        fg_rgb, _ = parse_css_color(cell_d["color"])
                        f_name = map_font(cell_d["fontFamily"])
                        f_pt = cell_d["fontSize"] * PX_TO_PT
                        is_bold = cell_d["fontWeight"] >= 600
                        for li, ln_txt in enumerate(lines):
                            para = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                            para.alignment = map_align(cell_d["textAlign"])
                            para.line_spacing = 1.25
                            r = para.add_run()
                            r.text = ln_txt
                            set_run_font(r, f_name, f_pt, fg_rgb, is_bold)

            # 5. Native editable textboxes (wrap="none" + alignment-aware cushion for single-line text
            #    so PowerPoint/WPS/Keynote font metric differences NEVER wrap hero numerals or headings!)
            for item in data["textItems"]:
                raw_x = (item["x"] + item["padL"]) * PX_TO_IN
                ty = (item["y"] + item["padT"]) * PX_TO_IN
                raw_w = max(0.25, (item["w"] - item["padL"] - item["padR"]) * PX_TO_IN)
                raw_h = max(0.20, (item["h"] - item["padT"] - item["padB"]) * PX_TO_IN)
                is_single = bool(item.get("isSingleLine", False))
                align = map_align(item["textAlign"])
                ls_pt = float(item.get("letterSpacing") or 0.0) * PX_TO_PT

                if is_single:
                    # With wrap="none", PowerPoint/WPS/Keynote never wraps the line regardless of box width;
                    # keep exact DOM coordinates so adjacent boxes never collide or drift past safe margins.
                    tx = raw_x
                    tw = raw_w
                    th = raw_h * 1.04
                else:
                    extra_w = raw_w * 0.04
                    tw = raw_w + extra_w
                    th = raw_h * 1.06
                    if align == PP_ALIGN.RIGHT:
                        tx = max(0.0, raw_x - extra_w)
                    elif align == PP_ALIGN.CENTER:
                        tx = max(0.0, raw_x - extra_w / 2.0)
                    else:
                        tx = raw_x

                tb = slide.shapes.add_textbox(Inches(tx), Inches(ty), Inches(tw), Inches(th))
                tf = tb.text_frame
                tf.word_wrap = not is_single
                tf.margin_left = Inches(0)
                tf.margin_right = Inches(0)
                tf.margin_top = Inches(0)
                tf.margin_bottom = Inches(0)
                if item.get("alignItems") == "center":
                    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                else:
                    tf.vertical_anchor = MSO_ANCHOR.TOP

                fg_rgb, _ = parse_css_color(item["color"])
                f_name = map_font(item["fontFamily"])
                f_pt = item["fontSize"] * PX_TO_PT
                is_bold = item["fontWeight"] >= 600
                ls = max(0.92, min(1.8, item["lineSpacing"]))

                runs_data = item.get("runs") or []
                if runs_data:
                    para = tf.paragraphs[0]
                    para.alignment = align
                    para.line_spacing = ls
                    for rd in runs_data:
                        if rd.get("br"):
                            para = tf.add_paragraph()
                            para.alignment = align
                            para.line_spacing = ls
                            continue
                        parts = rd["text"].split("\n")
                        for pi, pt_txt in enumerate(parts):
                            if pi > 0:
                                para = tf.add_paragraph()
                                para.alignment = align
                                para.line_spacing = ls
                            if not pt_txt:
                                continue
                            r = para.add_run()
                            r.text = pt_txt
                            rc, _ = parse_css_color(rd.get("color", item["color"]))
                            rf = map_font(rd.get("fontFamily", item["fontFamily"]))
                            rpt = (rd.get("fontSize") or item["fontSize"]) * PX_TO_PT
                            rb = (rd.get("fontWeight") or item["fontWeight"]) >= 600
                            set_run_font(r, rf, rpt, rc, rb, ls_pt)
                else:
                    lines = item["text"].split("\n")
                    for li, ln_txt in enumerate(lines):
                        para = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                        para.alignment = align
                        para.line_spacing = ls
                        r = para.add_run()
                        r.text = ln_txt
                        set_run_font(r, f_name, f_pt, fg_rgb, is_bold, ls_pt)

            if data.get("notes"):
                slide.notes_slide.notes_text_frame.text = data["notes"].strip()

        browser.close()

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_pptx)
    print(f"Converted {count} slides -> {out_pptx}")

    if preview_dir and preview_paths:
        sheet_path = preview_dir / "contact_sheet.png"
        make_contact_sheet(preview_paths, sheet_path, cols=4)
        print(f"Saved {len(preview_paths)} PNG previews + {sheet_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert 1280x720 HTML slides to editable .pptx.")
    parser.add_argument("html", type=Path, help="Input HTML deck file")
    parser.add_argument("output", type=Path, help="Output .pptx path")
    parser.add_argument("--preview-dir", type=Path, default=None, help="Directory to export rendered slide PNGs + contact sheet")
    args = parser.parse_args()
    convert_html_to_pptx(args.html, args.output, args.preview_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
