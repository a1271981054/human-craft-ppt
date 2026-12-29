#!/usr/bin/env python3
"""
html_to_pdf.py — Export 16:9 presentation HTML or A4 editorial HTML to print-ready PDF.

Supports two native modes:
  1. --mode slide (default): 16:9 widescreen presentation PDF (1280x720 / 13.333in x 7.5in),
     one crisp vector+high-DPI page per `.slide` element, zero margins, full print backgrounds.
  2. --mode a4: A4 editorial report PDF (210mm x 297mm) with print backgrounds and clean page breaks.

Usage:
  uv run --with playwright python3 scripts/html_to_pdf.py deck.html output.pdf
  uv run --with playwright python3 scripts/html_to_pdf.py deck.html output.pdf --mode slide --preview-dir ./preview
  uv run --with playwright python3 scripts/html_to_pdf.py report.html report.pdf --mode a4
"""

from __future__ import annotations

import argparse
import http.server
import os
import socketserver
import sys
import threading
from pathlib import Path
from typing import Optional


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def log_message(self, format: str, *args) -> None:
        pass


def _start_local_server(root_dir: Path) -> tuple[socketserver.TCPServer, int]:
    handler = lambda *a, **kw: _QuietHandler(*a, directory=str(root_dir), **kw)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def _launch_browser(p):
    """Launch installed Chromium or fall back to system Chrome channel."""
    try:
        return p.chromium.launch()
    except Exception:
        return p.chromium.launch(channel="chrome")


def export_html_to_pdf(
    html_path: Path,
    pdf_path: Path,
    mode: str = "slide",
    slide_selector: str = ".slide",
    preview_dir: Optional[Path] = None,
    wait_ms: int = 400,
) -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "Error: playwright is required. Run with:\n"
            "  uv run --with playwright python3 scripts/html_to_pdf.py input.html output.pdf",
            file=sys.stderr,
        )
        sys.exit(2)

    html_abs = html_path.resolve()
    if not html_abs.exists():
        print(f"Error: HTML file not found: {html_abs}", file=sys.stderr)
        sys.exit(1)

    pdf_abs = pdf_path.resolve()
    pdf_abs.parent.mkdir(parents=True, exist_ok=True)
    if preview_dir is not None:
        preview_dir.resolve().mkdir(parents=True, exist_ok=True)

    httpd, port = _start_local_server(html_abs.parent)
    url = f"http://127.0.0.1:{port}/{html_abs.name}"

    try:
        with sync_playwright() as p:
            browser = _launch_browser(p)
            vp = {"width": 1280, "height": 720} if mode == "slide" else {"width": 1240, "height": 1754}
            page = browser.new_page(viewport=vp, device_scale_factor=2)
            page.goto(url, wait_until="networkidle")
            page.evaluate("async () => { await document.fonts.ready; }")
            page.wait_for_timeout(wait_ms)

            if mode == "slide":
                # Normalize `.slide` blocks to exact 1280x720 print pages with zero gaps
                slide_count = page.evaluate(
                    """(sel) => {
                      const slides = Array.from(document.querySelectorAll(sel));
                      if (!slides.length) return 0;
                      const style = document.createElement('style');
                      style.textContent = `
                        @page { size: 1280px 720px; margin: 0; }
                        html, body { margin: 0 !important; padding: 0 !important; background: transparent !important; }
                        ${sel} {
                          width: 1280px !important;
                          height: 720px !important;
                          margin: 0 !important;
                          page-break-after: always;
                          break-after: page;
                          overflow: hidden !important;
                          -webkit-print-color-adjust: exact !important;
                          print-color-adjust: exact !important;
                        }
                        ${sel}:last-of-type {
                          page-break-after: auto;
                          break-after: auto;
                        }
                      `;
                      document.head.appendChild(style);
                      return slides.length;
                    }""",
                    slide_selector,
                )

                if preview_dir is not None and slide_count > 0:
                    locs = page.locator(slide_selector)
                    for i in range(slide_count):
                        locs.nth(i).screenshot(path=str(preview_dir / f"slide_{i+1:02d}.png"))

                page.emulate_media(media="screen")
                page.pdf(
                    path=str(pdf_abs),
                    width="1280px",
                    height="720px",
                    print_background=True,
                    margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                    prefer_css_page_size=True,
                )
                print(f"Exported 16:9 presentation PDF ({slide_count} slide(s)): {pdf_abs}")
            else:
                page.add_style_tag(
                    content="""
                      @page { size: A4; margin: 14mm; }
                      * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
                    """
                )
                page.emulate_media(media="screen")
                page.pdf(
                    path=str(pdf_abs),
                    format="A4",
                    print_background=True,
                    margin={"top": "14mm", "right": "14mm", "bottom": "14mm", "left": "14mm"},
                    prefer_css_page_size=True,
                )
                if preview_dir is not None:
                    page.screenshot(path=str(preview_dir / "a4_full_preview.png"), full_page=True)
                print(f"Exported A4 editorial PDF: {pdf_abs}")

            browser.close()
    finally:
        httpd.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Export HTML slides or editorial reports to crisp PDF.")
    parser.add_argument("html", help="Input HTML file path")
    parser.add_argument("pdf", help="Output PDF file path")
    parser.add_argument("--mode", choices=["slide", "a4"], default="slide", help="PDF layout mode (default: slide)")
    parser.add_argument("--selector", default=".slide", help="CSS selector for slides in slide mode (default: .slide)")
    parser.add_argument("--preview-dir", default=None, help="Optional directory to save PNG previews")
    parser.add_argument("--wait-ms", type=int, default=400, help="Extra wait after networkidle (ms)")
    args = parser.parse_args()

    export_html_to_pdf(
        html_path=Path(args.html),
        pdf_path=Path(args.pdf),
        mode=args.mode,
        slide_selector=args.selector,
        preview_dir=Path(args.preview_dir) if args.preview_dir else None,
        wait_ms=args.wait_ms,
    )


if __name__ == "__main__":
    main()
