"""Tools for chapter 2 (Excel): the 2025 data, evaluation of formulas by LibreOffice in a single pass, pivot tables with pandas.

Principle: formulas are written as Excel stores them (English names, comma separator); `evaluate` builds a workbook that holds the data and
a `Calc` sheet (one formula per row), LibreOffice recalculates it, and the values are read back. The book displays the formula cleaned by `tools_xl.show`.
"""
import os, sys, tempfile, shutil, datetime as dt
import numpy as np
import pandas as pd
import xlsxwriter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_xl as X

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")


def load_2025():
    """the 2025 lines as in the `Lines` sheet of the workbook, products and customers"""
    orders = pd.read_csv(os.path.join(DATA, "orders.csv"))
    lines = pd.read_csv(os.path.join(DATA, "order_lines.csv"))
    prod = pd.read_csv(os.path.join(DATA, "products.csv"))
    cus = pd.read_csv(os.path.join(DATA, "customers.csv"))
    o25 = orders[orders["order_date"] >= "2025-01-01"]
    l = lines[lines["order_id"].isin(o25["order_id"])].merge(o25[["order_id", "order_date", "customer_id", "channel", "promo_code"]], on="order_id")
    l = l.merge(prod[["product_id", "product_name", "category"]], on="product_id")
    l["order_date"] = pd.to_datetime(l["order_date"])
    cols = ["line_id", "order_id", "order_date", "customer_id", "channel", "promo_code", "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "amount"]
    l = l[cols].sort_values("line_id").reset_index(drop=True)
    return l, prod[["product_id", "product_name", "category", "selling_price", "purchase_cost", "supplier"]], cus[["customer_id", "city", "birth_year", "acquisition_channel", "loyalty_card"]]


def _write_df(wb, name, df, formats):
    ws = wb.add_worksheet(name)
    for j, c in enumerate(df.columns):
        ws.write(0, j, c, formats["h"])
    for j, c in enumerate(df.columns):
        s = df[c]
        for i, v in enumerate(s.tolist(), start=1):
            if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NaT or (not isinstance(v, (str, int, float, bool)) and pd.isna(v)):
                continue
            if isinstance(v, pd.Timestamp):
                ws.write_datetime(i, j, v.to_pydatetime(), formats["d"])
            elif isinstance(v, (np.integer,)):
                ws.write_number(i, j, int(v))
            elif isinstance(v, (np.floating, float)):
                ws.write_number(i, j, float(v))
            else:
                ws.write(i, j, v)
    return ws


def evaluate(formulas, sheets=None, names=None, extra=None, columns=None, tables=None):
    """Evaluates formulas (as Excel stores them) with LibreOffice.
    formulas: dict {label: '=SUM(Lines!M:M)'} (one cell each, sheet `Calc`, column B);
    sheets: dict {sheet_name: DataFrame} (headers in row 1); names: dict {name: '=Lines!$M:$M'} (named ranges);
    extra: dict {sheet_name: list of rows (values or formulas)} for small sheets written by hand;
    columns: dict {sheet: {column_name: formula template with {r} = row number}} (calculated columns added to the right of the data);
    tables: dict {sheet: table_name} (turns the data range into an Excel table, for Table[column] references).
    Returns dict {label: value}. A single LibreOffice pass."""
    tmp = tempfile.mkdtemp(prefix="xl-", dir=os.environ.get("TMPDIR"))
    try:
        path = os.path.join(tmp, "calc.xlsx")
        wb = xlsxwriter.Workbook(path, {"use_future_functions": True})
        fm = {"h": wb.add_format({"bold": True, "bg_color": "#DDEBF7", "border": 1}), "d": wb.add_format({"num_format": "mm/dd/yyyy"})}
        for name, df in (sheets or {}).items():
            ws_ = _write_df(wb, name, df, fm)
            cc = (columns or {}).get(name, {})
            for k, (cn, template) in enumerate(cc.items()):
                j = len(df.columns) + k
                ws_.write(0, j, cn, fm["h"])
                for r in range(2, len(df) + 2):
                    ws_.write_formula(r - 1, j, template.format(r=r))
            if tables and name in tables:
                headers = list(df.columns) + list(cc)
                ws_.add_table(0, 0, len(df), len(headers) - 1, {"name": tables[name], "columns": [{"header": c} for c in headers], "style": None})
        for name, rows in (extra or {}).items():
            ws = wb.add_worksheet(name)
            for i, row in enumerate(rows):
                for j, v in enumerate(row):
                    if v is None:
                        continue
                    if isinstance(v, str) and v.startswith("="):
                        ws.write_formula(i, j, v)
                    elif isinstance(v, (dt.date, dt.datetime)):
                        ws.write_datetime(i, j, v if isinstance(v, dt.datetime) else dt.datetime.combine(v, dt.time()), fm["d"])
                    else:
                        ws.write(i, j, v)
        for n, ref in (names or {}).items():
            wb.define_name(n, ref)
        ws = wb.add_worksheet("Calc")
        keys = list(formulas)
        for i, k in enumerate(keys):
            ws.write(i, 0, k)
            f = formulas[k]
            if isinstance(f, str) and f.startswith("="):
                ws.write_formula(i, 1, f)
            elif isinstance(f, (dt.date, dt.datetime)):
                ws.write_datetime(i, 1, f if isinstance(f, dt.datetime) else dt.datetime.combine(f, dt.time()), fm["d"])
            else:
                ws.write(i, 1, f)
        wb.close()
        rec = X.recalculate(path, tmp)
        val = X.values(rec, "Calc")
        return {keys[i]: val[i][1] for i in range(len(keys))}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def summary(v, nd=2):
    """LibreOffice value -> rounded number or text (for display)"""
    if isinstance(v, float):
        return round(v, nd)
    return v


def fmt(v, nd=2):
    """US formatting of a value returned by LibreOffice: 1,324,763.72; 11/03/2025; text unchanged"""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%m/%d/%Y")
    if isinstance(v, (int, np.integer)):
        return f"{int(v):,}"
    if isinstance(v, (float, np.floating)):
        if abs(v - round(v)) < 1e-9 and abs(v) < 1e15:
            return f"{int(round(v)):,}"
        return f"{v:,.{nd}f}"
    return str(v)


def wrap(text, sep=",", width=88):
    """cuts a long formula after a separator, so that it stays inside the printed page"""
    if len(text) <= width:
        return text
    cut = text.rfind(sep, 0, width) + 1
    return text if cut <= 0 else text[:cut] + "\n      " + text[cut:]


def display(res, rows, nd=2):
    """prints "formula  →  result"; rows = list of (key of the dict `res`, formula)"""
    for key, f in rows:
        print(wrap(f"{X.show(f)}  →  {fmt(res[key], nd)}"))


def mockup(png, rows, letters=None, **kwargs):
    """`tools_xl.mockup` with the settings of this chapter: the REAL column letters of the workbook (M = amount...), even when columns are hidden,
    and two decimals for every decimal number."""
    if kwargs.get("formula"):
        kwargs["formula"] = kwargs["formula"].replace("$", r"\$")      # two "$" in a formula are not LaTeX
    return X.mockup(png, rows, letters=letters, two_decimals=True, **kwargs)
