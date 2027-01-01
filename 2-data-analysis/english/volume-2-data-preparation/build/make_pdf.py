#!/usr/bin/env python3
"""Builds the PDF of the volume's BOOK or WORKBOOK (pandoc + xelatex).

Usage: python3 build/make_pdf.py [book|workbook]      (default: book)
Reads build/pdf/volume.json (sources, outputs, title page text).
Requires: pandoc, xelatex, texlive-latex-extra, TeX Gyre and DejaVu fonts.
Callout emojis become colored boxes through build/pdf/callouts.lua;
heading styles (chapters, sections, subsections) are in build/pdf/header.tex.
"""
import json, os, subprocess, sys, tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
vol = json.load(open("build/pdf/volume.json", encoding="utf-8"))
name = sys.argv[1] if len(sys.argv) > 1 else "book"
cfg = {**{k: v for k, v in vol.items() if not isinstance(v, dict)}, **vol[name]}   # the book/workbook entry overrides
src, out = cfg["source"], cfg["out"]

text = open(src, encoding="utf-8").read()
# the title page comes from the metadata: start at the first wanted heading
i = text.find(cfg["start_heading"])
if i > 0:
    text = text[i:]
text = text.replace("<!--output-->\n", "")           # HTML comments are useless in the PDF
tmp = tempfile.mkdtemp(prefix="pdfbuild_")
md = os.path.join(tmp, "book.md")
macros = "".join("\\newcommand{\\Vol%s}{%s}\n" % (k, cfg[v]) for k, v in
                 [("Series", "series"), ("Name", "name"), ("LineA", "lineA"), ("LineB", "lineB"), ("Footer", "footer")])
header = os.path.join(tmp, "header.tex")
open(header, "w", encoding="utf-8").write(macros + open("build/pdf/header.tex", encoding="utf-8").read())
open(md, "w", encoding="utf-8").write(text)

meta = {
    "title": cfg["title"], "subtitle": cfg["subtitle"], "author": cfg["author"], "lang": "en-US",
    "documentclass": "book", "classoption": "11pt,openany,a4paper", "geometry": "margin=2.4cm",
    "mainfont": "TeX Gyre Pagella", "mathfont": "TeX Gyre Pagella Math",
    "monofont": "DejaVu Sans Mono", "monofontoptions": "Scale=0.84",
    "linkcolor": "blue", "urlcolor": "blue", "colorlinks": "true", "toc-depth": "2",
}
cmd = ["pandoc", md, "-f", "markdown+tex_math_dollars+smart+lists_without_preceding_blankline", "-o", out,
       "--pdf-engine=xelatex", "--toc", "--top-level-division=chapter", "--resource-path=.",
       "--lua-filter=build/pdf/callouts.lua", "-H", header, "--highlight-style=tango"]
for k, v in meta.items():
    cmd += ["-V", f"{k}={v}"]
print(f"[{name}]", src, "->", out)
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-4000:])
sys.exit(r.returncode)
