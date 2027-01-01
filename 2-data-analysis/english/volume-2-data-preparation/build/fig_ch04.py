"""Figures of chapter 4 (documentation and dictionaries); called by hidden blocks of the book and the workbook."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S
import tools_ch04 as T

S.setup()


def missing(value="$211,434"):
    """the number in the center, the questions the colleague asks around it"""
    fig, ax = plt.subplots(figsize=(8.4, 4.0))
    ax.axis("off"); ax.set_xlim(-5.6, 5.6); ax.set_ylim(-2.4, 2.4)
    ax.add_patch(FancyBboxPatch((-1.3, -0.5), 2.6, 1.0, boxstyle="round,pad=0.02,rounding_size=0.12", fc=S.BLUE, ec="none"))
    ax.text(0, 0.12, value, ha="center", va="center", fontsize=15, color="white", weight="bold")
    ax.text(0, -0.25, "revenue, Q4, Website", ha="center", va="center", fontsize=8.5, color="white")
    q = [("From which source?", -3.6, 1.7), ("Extracted when?", 0.0, 2.0), ("With tax or before tax?", 3.6, 1.7), ("Which rows left out?", -3.6, -1.7),
         ('Which definition of "Q4"?', 0.0, -2.0), ("With which code version?", 3.6, -1.7)]
    for t, x, y in q:
        ax.add_patch(FancyBboxPatch((x - 1.6, y - 0.25), 3.2, 0.5, boxstyle="round,pad=0.02,rounding_size=0.1", fc="white", ec=S.AXIS, lw=1.0))
        ax.text(x, y, t, ha="center", va="center", fontsize=8.6, color=S.INK)
        ax.annotate("", xy=(0.0 + (x * 0.2), 0.55 * (1 if y > 0 else -1)), xytext=(x * 0.78, y - 0.28 * (1 if y > 0 else -1)),
                    arrowprops=dict(arrowstyle="-", color=S.AXIS, lw=0.9, ls="--"))
    S.save(fig, "ch04-what-is-missing.png")


def waterfall(table, name="ch04-crm-log.png"):
    """row count after each step of the log"""
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    steps = ["read", "1. test\nrows", "2. emails", "3. phones", "4. email\nduplicates"]
    after = list(table["after"])
    colors = [S.MUTED] + [S.ORANGE if r > 0 else S.BLUE for r in table["removed"].iloc[1:]]
    b = ax.bar(range(len(after)), after, color=colors, width=0.62)
    for i, v in enumerate(after):
        ax.text(i, v + 60, f"{v:,}", ha="center", fontsize=9, color=S.INK)
        if i > 0 and table["removed"].iloc[i] > 0:
            ax.text(i, v / 2, f"−{int(table['removed'].iloc[i])}", ha="center", color="white", fontsize=10, weight="bold")
        if i > 0 and table["modified"].iloc[i] > 0:
            ax.text(i, v / 2, f"{int(table['modified'].iloc[i]):,}" + "\nmodified", ha="center", color="white", fontsize=8.5)
    ax.set_xticks(range(len(after))); ax.set_xticklabels(steps, fontsize=8.5)
    ax.set_ylabel("rows"); ax.set_ylim(0, max(after) * 1.14); ax.grid(axis="x", visible=False); ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.set_title("CRM row count after each cleaning step", loc="left")
    S.save(fig, name)


def capture_dictionary(dico, name="ch04-dictionary-screenshot.png"):
    """HTML page of the dictionary, rendered by Chromium: a real screenshot of a page produced locally"""
    import html
    import tools_capture as C
    cols = ["column", "label", "unit", "type", "missing_pct", "sensitivity"]
    head = ["Column", "Label", "Unit", "Type", "Missing (%)", "Sensitivity"]
    body = "".join("<tr>" + "".join(f"<td>{html.escape('' if x is None or x != x else str(x))}</td>" for x in r) + "</tr>" for r in dico[cols].itertuples(index=False))
    page = f"""<html><body style="font-family:DejaVu Sans,sans-serif;margin:16px;color:#0b0b0b;background:#fcfcfb">
<h3 style="margin:0 0 4px 0">Data dictionary: customer_profiles</h3><div style="color:#52514e;font-size:12px;margin-bottom:10px">Version 1 · 6,000 rows · owner: analysis</div>
<table style="border-collapse:collapse;font-size:12.5px;width:100%"><thead><tr style="background:#2a78d6;color:white">{''.join(f'<th style="text-align:left;padding:5px 8px">{e}</th>' for e in head)}</tr></thead>
<tbody>{body.replace('<td>', '<td style="padding:4px 8px;border-bottom:1px solid #e1e0d9">')}</tbody></table></body></html>"""
    out = os.path.join(S.FIG_DIR, name)
    C.capture(page, out, width=980, height=300, html=True)
    print("figure:", name)


def table_lineage(L, highlight=None):
    L.draw("ch04-table-lineage.png", title="Where does the message to the owner come from?", highlight=highlight, width=10.4, height=4.0)


def column_lineage(L, highlight=None):
    L.draw("ch04-column-lineage.png", title="Where does the average order value come from? Column-level lineage", highlight=highlight, width=10.4, height=4.2)
