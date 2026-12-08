#!/usr/bin/env python3
"""Render a resume JSON (see examples/example_resume.json for the shape) to a
clean one-column PDF: A4 (or Letter with --letter), serif type, ruled section
headings, dates right-aligned.

Sections are drawn in this order when present: header, summary, skills,
experience, projects, custom_sections, certifications, education, awards.

Usage:
    python3 render_resume.py resume.json output.pdf [--html output.html] [--letter]

Prints the page count when done. Needs a headless Chrome/Chromium
(google-chrome, chromium, chromium-browser) or Playwright's Chromium.
"""
import argparse
import html
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

CSS = """
@page { size: A4; margin: 0.4in 0.55in 0.45in 0.55in; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Liberation Serif", "Times New Roman", Tinos, Times, serif;
  font-size: 13.5px; line-height: 1.42; color: #000;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
a { color: inherit; text-decoration: none; }
h1 { font-size: 28px; font-weight: 700; margin: 0 0 3px 0; line-height: 1.2; }
.title { font-style: italic; margin: 0 0 2px 0; }
.contact { margin: 0 0 10px 0; }
h2 {
  font-size: 13.5px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.07em; margin: 12px 0 7px 0; padding-bottom: 2px;
  border-bottom: 1px solid #000; break-after: avoid; page-break-after: avoid;
}
p.summary { text-align: justify; margin: 0; }
ul { margin: 0; padding-left: 18px; }
li { margin: 0 0 2px 0; }
.skills li b { font-weight: 700; }
.row { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.entry { margin: 0 0 6px 0; break-inside: avoid; page-break-inside: avoid; }
.entry.job { break-inside: avoid; page-break-inside: avoid; margin-bottom: 8px; }
.entry .head { break-inside: avoid; break-after: avoid; page-break-after: avoid; }
.b { font-weight: 700; }
.right { text-align: right; white-space: nowrap; }
.job ul { margin-top: 1px; }
.job li { break-inside: avoid; page-break-inside: avoid; }
"""


def e(s):
    return html.escape(s or "", quote=True)


def link(text, url=None, bold=False):
    inner = f"<b>{e(text)}</b>" if bold else e(text)
    return f'<a href="{e(url)}">{inner}</a>' if url else inner


def build_html(r):
    out = ["<!DOCTYPE html><html><head><meta charset='utf-8'>",
           f"<title>{e(r['name'])} – Resume</title><style>{CSS}</style></head><body>"]
    out.append(f"<h1>{e(r['name'])}</h1>")
    out.append(f"<div class='title'>{e(r['title'])}</div>")
    out.append("<div class='contact'>" + " | ".join(link(c["text"], c.get("url")) for c in r["contact"]) + "</div>")

    if r.get("summary"):
        out.append("<h2>Professional Summary</h2>")
        out.append(f"<p class='summary'>{e(r['summary'])}</p>")

    if r.get("skills"):
        out.append("<h2>Skills</h2><ul class='skills'>")
        for s in r["skills"]:
            out.append(f"<li><b>{e(s['category'])}:</b> {e(', '.join(s['items']))}</li>")
        out.append("</ul>")

    if r.get("experience"):
        out.append("<h2>Professional Experience</h2>")
        for j in r["experience"]:
            out.append("<div class='entry job'><div class='head'>")
            out.append(f"<div class='row'><span class='b'>{e(j['company'])}</span><span class='right b'>{e(j['dates'])}</span></div>")
            out.append(f"<div class='row'><span>{e(j['role'])}</span><span class='right'>{e(j.get('location'))}</span></div></div><ul>")
            for b in j["bullets"]:
                out.append(f"<li>{e(b)}</li>")
            out.append("</ul></div>")

    def simple_section(title, items, name_key, sub_key, date_key, loc_key=None):
        if not items:
            return
        out.append(f"<h2>{e(title)}</h2>")
        for it in items:
            out.append("<div class='entry'>")
            out.append(f"<div class='row'><span>{link(it[name_key], it.get('url'), bold=True)}</span><span class='right b'>{e(it.get(date_key))}</span></div>")
            right = e(it.get(loc_key)) if loc_key else ""
            out.append(f"<div class='row'><span>{e(it.get(sub_key))}</span><span class='right'>{right}</span></div>")
            out.append("</div>")

    def bullet_section(title, items):
        if not items:
            return
        out.append(f"<h2>{e(title)}</h2>")
        for it in items:
            out.append("<div class='entry job'><div class='head'>")
            out.append(f"<div class='row'><span>{link(it.get('name'), it.get('url'), bold=True)}</span><span class='right b'>{e(it.get('dates') or it.get('date'))}</span></div>")
            if it.get("subtitle") or it.get("location"):
                out.append(f"<div class='row'><span>{e(it.get('subtitle'))}</span><span class='right'>{e(it.get('location'))}</span></div>")
            out.append("</div>")
            if it.get("bullets"):
                out.append("<ul>" + "".join(f"<li>{e(b)}</li>" for b in it["bullets"]) + "</ul>")
            out.append("</div>")

    bullet_section("Projects", r.get("projects"))
    for sec in r.get("custom_sections") or []:
        bullet_section(sec.get("title", ""), sec.get("entries"))

    simple_section("Certifications", r.get("certifications"), "name", "issuer", "date")
    simple_section("Education", r.get("education"), "school", "degree", "dates", "location")
    simple_section("Awards & Recognition", r.get("awards"), "name", "issuer", "date")
    out.append("</body></html>")
    return "\n".join(out)


CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in CHROME_PATHS:
        if os.path.exists(p):
            return p
    return None


def to_pdf(html_path, pdf_path):
    chrome = find_chrome()
    if chrome:
        cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
               "--no-pdf-header-footer", "--print-to-pdf-no-header",
               f"--print-to-pdf={pdf_path}", pathlib.Path(html_path).resolve().as_uri()]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("No Chrome/Chromium found. Install one (e.g. `pip install playwright --break-system-packages && playwright install chromium`).")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(pathlib.Path(html_path).resolve().as_uri())
        pg.pdf(path=pdf_path, prefer_css_page_size=True, print_background=True)
        b.close()


def page_count(pdf_path):
    try:
        from pypdf import PdfReader
        return len(PdfReader(pdf_path).pages)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_in")
    ap.add_argument("pdf_out")
    ap.add_argument("--html", help="also keep the intermediate HTML here")
    ap.add_argument("--letter", action="store_true", help="US Letter paper instead of A4")
    a = ap.parse_args()
    with open(a.json_in, encoding="utf-8") as f:
        r = json.load(f)
    doc = build_html(r)
    if a.letter:
        doc = doc.replace("size: A4;", "size: Letter;")
    html_path = a.html or os.path.join(tempfile.mkdtemp(), "resume.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)
    if os.path.exists(a.pdf_out):
        os.remove(a.pdf_out)
    to_pdf(html_path, a.pdf_out)
    n = page_count(a.pdf_out)
    print(f"Wrote {a.pdf_out}" + (f" ({n} pages)" if n else ""))


if __name__ == "__main__":
    main()
