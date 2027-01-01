"""Excel tools of the volume (Series 2, Volume I): write a workbook WITH formulas, have LibreOffice recalculate it (no window), read the
computed values, and draw a MOCK-UP of the sheet. Excel is not installed on the machine that builds the book: the formulas are therefore
**checked with LibreOffice Calc**, which reads Excel formulas (xlsx); a few recent functions may differ.

    from tools_xl import workbook, recalculate, values, mockup, show

Pitfalls: in `LET(x, ...)` the variable names must be written `_xlpm.x` in the file; `TEXT(date, "mmmm yyyy")` follows the language of the LibreOffice profile (US English here).
"""
import os, shutil, subprocess, tempfile
import xlsxwriter
import openpyxl

SOFFICE = shutil.which("soffice") or "/usr/bin/soffice"


def workbook(path, sheets, widths=None):
    """Writes `path` (.xlsx). `sheets` = {name: list of rows}; a cell starting with '=' is a formula, anything else is a value.
    Dates (datetime.date) get a date format. Returns the path."""
    import datetime as dt
    wb = xlsxwriter.Workbook(path, {"use_future_functions": True})   # _xlfn. prefix of recent functions (XLOOKUP, LET, TEXTJOIN...)
    fdate = wb.add_format({"num_format": "mm/dd/yyyy"})
    for name, rows in sheets.items():
        ws = wb.add_worksheet(name)
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                if v is None:
                    continue
                if isinstance(v, str) and v.startswith("="):
                    ws.write_formula(i, j, v)
                elif isinstance(v, (dt.date, dt.datetime)):
                    ws.write_datetime(i, j, dt.datetime.combine(v, dt.time()) if not isinstance(v, dt.datetime) else v, fdate)
                else:
                    ws.write(i, j, v)
        if widths:
            for j, w in enumerate(widths):
                ws.set_column(j, j, w)
    wb.close()
    return path


XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop></item>
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="ODFRecalcMode" oor:op="fuse"><value>0</value></prop></item>
<item oor:path="/org.openoffice.Setup/L10N"><prop oor:name="ooSetupSystemLocale" oor:op="fuse"><value>en-US</value></prop></item>
<item oor:path="/org.openoffice.Setup/L10N"><prop oor:name="ooLocale" oor:op="fuse"><value>en-US</value></prop></item>
</oor:items>
"""


def _profile():
    """temporary folder used as the LibreOffice profile, set to always recalculate on load"""
    d = tempfile.mkdtemp(prefix="lo-", dir=os.environ.get("TMPDIR"))
    os.makedirs(os.path.join(d, "profile", "user"), exist_ok=True)
    open(os.path.join(d, "profile", "user", "registrymodifications.xcu"), "w", encoding="utf-8").write(XCU)
    return d


def recalculate(path, out=None):
    """Has LibreOffice open, recalculate and save the workbook again; returns the path of the recalculated workbook."""
    out = out or os.path.dirname(path)
    prof = _profile()
    try:
        env = dict(os.environ, HOME=prof)
        cmd = [SOFFICE, f"-env:UserInstallation=file://{prof}/profile", "--headless", "--norestore", "--convert-to", "xlsx:Calc MS Excel 2007 XML",
               "--outdir", os.path.join(prof, "out"), path]
        subprocess.run(cmd, check=True, capture_output=True, timeout=180, env=env)
        dest = os.path.join(out, "recalculated_" + os.path.basename(path))
        shutil.copy(os.path.join(prof, "out", os.path.basename(path)), dest)
        return dest
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def values(recalculated_path, sheet=None):
    """Returns the computed values as a list of rows (openpyxl, data_only)."""
    wb = openpyxl.load_workbook(recalculated_path, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    return [[c for c in row] for row in ws.iter_rows(values_only=True)]


def show(formula):
    """The formula as an Excel user types it: the internal prefixes of the xlsx file (_xlfn., _xlws., _xlpm.) are removed. For DISPLAY in the book."""
    for p in ("_xlfn.", "_xlws.", "_xlpm."):
        formula = formula.replace(p, "")
    return formula


def mockup(png, rows, widths=None, active=None, formula=None, tabs=("Sheet1",), active_tab=0, highlight=None, title=None, row_height=0.26,
           letters=None, two_decimals=False):
    """Draws a MOCK-UP of a spreadsheet (formula bar, column letters, row numbers, grid) with matplotlib, from values already computed
    (for example by `values(recalculate(...))`). This is not a screenshot of Excel: the caption must say so.
    `rows`: list of rows (displayable values); `active`: 'B3' (selected cell); `formula`: text of the formula bar;
    `highlight`: list of ranges 'A2:C5' colored light blue; `widths`: width of each column (in characters);
    `letters`: column letters to display (when the real sheet has hidden columns), so that the mock-up carries the REAL letters of the workbook;
    `two_decimals`: a decimal number always keeps its two decimals."""
    import re
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    nl = len(rows)
    nc = max(len(r) for r in rows)
    wd = list(widths or []) + [12] * (nc - len(widths or []))
    wpx = [0.085 * w + 0.15 for w in wd]
    x0, hdr = 0.45, 0.30
    W = x0 + sum(wpx) + 0.1
    H = 0.32 + 0.04 + hdr + nl * row_height + 0.38
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")

    def col(j):
        if letters:
            return letters[j]
        s = ""
        j += 1
        while j:
            j, r = divmod(j - 1, 26)
            s = chr(65 + r) + s
        return s

    def ref(a):
        m = re.fullmatch(r"([A-Z]+)(\d+)", a)
        if letters:
            return int(m.group(2)) - 1, letters.index(m.group(1))
        c = 0
        for ch in m.group(1):
            c = c * 26 + ord(ch) - 64
        return int(m.group(2)) - 1, c - 1

    xs = [x0]
    for w in wpx:
        xs.append(xs[-1] + w)
    top = 0.32                                         # below the formula bar
    ax.add_patch(Rectangle((0, 0), W, 0.32, color="#f3f2ee"))
    ax.add_patch(Rectangle((0.08, 0.05), 0.7, 0.22, fc="white", ec="#c3c2b7", lw=0.6))
    ax.text(0.16, 0.16, active or "", fontsize=7.5, va="center", family="DejaVu Sans")
    ax.text(0.9, 0.16, "fx", fontsize=8, va="center", style="italic", color="#52514e")
    ax.add_patch(Rectangle((1.2, 0.05), W - 1.3, 0.22, fc="white", ec="#c3c2b7", lw=0.6))
    if formula is not None:
        ax.text(1.28, 0.16, formula, fontsize=7.5, va="center", family="DejaVu Sans Mono")
    ytop = top + 0.04
    ax.add_patch(Rectangle((0, ytop), W, hdr, color="#f3f2ee"))
    for j in range(nc):
        ax.text((xs[j] + xs[j + 1]) / 2, ytop + hdr / 2, col(j), ha="center", va="center", fontsize=7.5, color="#52514e")
    y0 = ytop + hdr
    ys = [y0 + i * row_height for i in range(nl + 1)]
    for rng in (highlight or []):
        a, b = rng.split(":") if ":" in rng else (rng, rng)
        (r1, c1), (r2, c2) = ref(a), ref(b)
        ax.add_patch(Rectangle((xs[c1], ys[r1]), xs[c2 + 1] - xs[c1], ys[r2 + 1] - ys[r1], fc="#cde2fb", ec="none", alpha=0.8))
    for i in range(nl + 1):
        ax.plot([x0, xs[-1]], [ys[i], ys[i]], color="#dcdbd3", lw=0.5)
    for j in range(nc + 1):
        ax.plot([xs[j], xs[j]], [y0, ys[-1]], color="#dcdbd3", lw=0.5)
    ax.add_patch(Rectangle((0, y0), x0, ys[-1] - y0, color="#f3f2ee"))
    for i in range(nl):
        ax.text(x0 / 2, (ys[i] + ys[i + 1]) / 2, str(i + 1), ha="center", va="center", fontsize=7.5, color="#52514e")
        for j, v in enumerate(rows[i]):
            if v is None or v == "":
                continue
            if isinstance(v, float):
                t = f"{v:,.2f}" if two_decimals or abs(v - round(v)) > 1e-9 else f"{int(round(v)):,}"
            elif hasattr(v, "strftime"):
                t = v.strftime("%m/%d/%Y")
            else:
                t = str(v)
            num = isinstance(v, (int, float)) and not isinstance(v, bool)
            if num:
                ax.text(xs[j + 1] - 0.06, (ys[i] + ys[i + 1]) / 2, t, ha="right", va="center", fontsize=8)
            else:
                ax.text(xs[j] + 0.06, (ys[i] + ys[i + 1]) / 2, t, ha="left", va="center", fontsize=8)
    if active:
        r, c = ref(active)
        ax.add_patch(Rectangle((xs[c], ys[r]), xs[c + 1] - xs[c], ys[r + 1] - ys[r], fc="none", ec="#1f7a4d", lw=1.8))
    yb = ys[-1] + 0.06
    ax.add_patch(Rectangle((0, yb), W, 0.28, color="#f3f2ee"))
    xo = 0.1
    for k, name in enumerate(tabs):
        w = 0.16 + 0.078 * len(name)
        ax.add_patch(Rectangle((xo, yb + 0.03), w, 0.22, fc="white" if k == active_tab else "#e7e6e0", ec="#c3c2b7", lw=0.5))
        ax.text(xo + w / 2, yb + 0.14, name, ha="center", va="center", fontsize=7.5, weight="bold" if k == active_tab else "normal")
        xo += w + 0.05
    if title:
        fig.suptitle(title, fontsize=8, y=0.995)
    fig.savefig(png, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return png
