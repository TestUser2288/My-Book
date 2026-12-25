#!/usr/bin/env python3
"""Compares an English chapter with its French source: structure, code blocks, formulas and numerical outputs.

Usage: python3 compare_versions.py "<french glob>" "<english glob>"
Reports every difference; some are expected (decimal commas in French labels, rewritten sentences).
"""
import difflib, glob, re, sys

def load(pattern):
    return "\n".join(open(f, encoding="utf-8").read() for f in sorted(glob.glob(pattern)))

def blocks(text):
    return re.findall(r"^```(\S*)[^\n]*\n(.*?)^```", text, re.M | re.S)

def prose(text):
    return re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)

def numbers(s, french):
    if french:
        s = s.replace("{,}", ".").replace("−", "-")
        s = re.sub(r"(?<=\d)\\,(?=\d{3})", "", s)
        s = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", s)
        s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    else:
        s = s.replace("{,}", "").replace("−", "-")
        s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
        s = re.sub(r"(?<=\d)\\,(?=\d{3})", "", s)
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?(?:e[-+]?\d+)?", s)]

def show(title, a, b):
    if a == b:
        print(f"OK    {title}: {len(a)} identical"); return
    print(f"DIFF  {title}: {len(a)} French / {len(b)} English")
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            print("        ", a[i:j], "->", b[k:l], "  after", a[max(0, i - 3):i])

fr, en = load(sys.argv[1]), load(sys.argv[2])
show("headings (levels)", [len(h) for h in re.findall(r"^(#+) ", prose(fr), re.M)], [len(h) for h in re.findall(r"^(#+) ", prose(en), re.M)])
show("block languages", [l for l, _ in blocks(fr)], [l for l, _ in blocks(en)])
out = lambda t: [b for l, b in blocks(t) if l == "text"]
show("numbers in outputs", numbers("\n".join(out(fr)), True), numbers("\n".join(out(en)), False))
show("numbers in prose", numbers(prose(fr), True), numbers(prose(en), False))
math_ = lambda t: len(re.findall(r"(?<!\\)\$", prose(t)))
show("unescaped $ signs", [math_(fr)], [math_(en)])
show("images", [1] * len(re.findall(r"!\[", fr)), [1] * len(re.findall(r"!\[", en)))
left = [l.strip()[:110] for l in en.split("\n") if re.search(r"[éèêàùçôîœ€]|\b(les|une|est|dans|pour|avec|sont)\b", l)]
show("French left in English", [], left)
