#!/usr/bin/env python3
"""Regenerate static/files/cv.pdf from the built English CV page.

Run after editing content/en/cv.html:
    python3 tools/build_site.py && python3 tools/make_cv_pdf.py && python3 tools/build_site.py
Needs Playwright with Chromium (pip install playwright && playwright install chromium).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
src = ROOT / "_site" / "cv.html"
dest = ROOT / "static" / "files" / "cv.pdf"
dest.parent.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    import shutil
    exe = shutil.which("google-chrome") or shutil.which("chromium")
    browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    page = browser.new_page()
    page.goto(src.as_uri())
    page.emulate_media(media="print")
    page.pdf(path=str(dest), format="Letter", print_background=True,
             margin={"top": "16mm", "bottom": "18mm", "left": "16mm", "right": "16mm"},
             display_header_footer=True, header_template="<span></span>",
             footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#888;">'
                             'Wataru Takeda — CV — <span class="pageNumber"></span>/<span class="totalPages"></span></div>')
    browser.close()
print("wrote", dest.relative_to(ROOT))
