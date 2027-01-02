#!/usr/bin/env python3
"""Preview of the VISIBLE text of one or more files ('hide' code removed) and code statistics.

Usage: python3 build/preview.py [--text] sections/03-*.md ...
  no option   : table per file: words, visible code lines, hidden lines,
                longest visible block, visible output lines
  --text      : print the visible text to standard output
Target (see HANDOFF.md, section 5): no visible block over 15 lines; visible outputs <= 12 lines.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import strip_hidden  # noqa: E402

args = sys.argv[1:]
show = "--text" in args
files = [a for a in args if not a.startswith("--")]
tot = [0, 0, 0, 0]
if not show:
    print(f"{'file':44s} {'words':>6s} {'vis. code':>9s} {'hidden code':>10s} {'max blk':>8s} {'vis. output':>11s} {'blks>15':>8s}")
for f in files:
    raw = open(f, encoding="utf-8").read()
    vis = strip_hidden(raw)
    if show:
        print(vis); continue
    def stats(text):
        code = out = longest = nlong = 0
        infence = False; lang = ""; cur = 0
        for l in text.split("\n"):
            m = re.match(r"^```(\S*)", l)
            if m:
                if not infence:
                    infence = True; lang = m.group(1); cur = 0
                else:
                    infence = False
                    if lang in ("python", "r", "bash", "sql"):
                        longest = max(longest, cur); nlong += cur > 15
                continue
            if infence:
                if lang in ("python", "r", "bash", "sql"): code += 1; cur += 1
                elif lang == "text": out += 1
        return code, out, longest, nlong
    cv, ov, lv, nl = stats(vis)
    cr, _, _, _ = stats(raw)
    words = len(re.sub(r"```.*?```", "", vis, flags=re.S).split())
    print(f"{os.path.basename(f):44s} {words:6d} {cv:9d} {cr - cv:10d} {lv:8d} {ov:11d} {nl:8d}")
    tot[0] += words; tot[1] += cv; tot[2] += cr - cv; tot[3] += ov
if not show and len(files) > 1:
    print(f"{'TOTAL':44s} {tot[0]:6d} {tot[1]:9d} {tot[2]:10d} {'':8s} {tot[3]:11d}")
