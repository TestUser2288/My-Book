#!/usr/bin/env python3
"""Assembles the volume's sources into readable books: the BOOK (sections/) and the WORKBOOK (workbook/).

Usage: assemble.py [book|workbook|all]      (default: all)

Output file names and chapter titles are in build/pdf/volume.json.

Code block flags (on the opening line of the block, after the language):
    ```python            code and output both visible        (normal behavior)
    ```python noexec     code visible, never run
    ```python hide       RUN (so `make check` verifies it) but ABSENT from the assembled book:
                         neither code nor output appears. For figures, simulations and
                         numerical checks of the prose.
    ```python hide-code  run; only the OUTPUT appears in the book.
The sources in sections/ and workbook/ are never modified by the assembly.
"""
import glob, json, os, re, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
vol = json.load(open("build/pdf/volume.json", encoding="utf-8"))


def strip_hidden(text):
    """Removes `hide` blocks (and their output); for `hide-code`, keeps only the output."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = re.match(r"^```(\S*)\s*(.*)$", lines[i])
        if not m:
            out.append(lines[i]); i += 1; continue
        flags = (m.group(2) or "").split()
        # end of the block
        j = i + 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        block = lines[i:j + 1]
        # output inserted by fill.py: "<!--output-->" then a ```text block
        k = j + 1
        output = []
        if k < len(lines) and lines[k].strip() == "<!--output-->" and k + 1 < len(lines) and lines[k + 1].startswith("```"):
            e = k + 2
            while e < len(lines) and not lines[e].startswith("```"):
                e += 1
            output = lines[k:e + 1]
            nxt = e + 1
        else:
            nxt = j + 1
        if "hide" in flags:
            pass                                   # everything disappears
        elif "hide-code" in flags:
            out.extend(output[1:] if output else [])   # keep the ```text output block, without the marker
        else:
            if flags:                              # pandoc does not read "```python noexec": keep only the language
                block[0] = "```" + m.group(1)
            out.extend(block)
            out.extend(output)
        i = nxt
    text = "\n".join(out)
    return re.sub(r"\n{4,}", "\n\n\n", text)


def assemble(name):
    cfg = vol[name]
    files = sorted(glob.glob(cfg["folder"] + "/*.md"))
    groups = {}
    for f in files:
        m = re.match(r"(\d\d)-", os.path.basename(f))
        if m:
            groups.setdefault(m.group(1), []).append(f)
    os.makedirs("book", exist_ok=True)
    full, total = [], 0
    for k in sorted(groups):
        parts = [open(f, encoding="utf-8").read().rstrip() + "\n" for f in groups[k]]
        text = strip_hidden("\n\n".join(parts))
        out = f"book/{cfg['titles'].get(k, k)}.md"
        open(out, "w", encoding="utf-8").write(text)
        full.append(text)
        total += len(text.split())
        print("wrote", out, len(text.split()), "words")
    complete = cfg["source"]
    open(complete, "w", encoding="utf-8").write("\n\n---\n\n".join(full))
    print(f"[{name}] total", total, "words (hidden code excluded) ->", complete)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name in (["book", "workbook"] if target == "all" else [target]):
        if name in vol and os.path.isdir(vol[name]["folder"]):
            assemble(name)
