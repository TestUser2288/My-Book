"""Tools for chapter 1 (data cleaning): Series 2, Volume II. Shared by the book (hidden blocks: figures) and the workbook.

Contents: robust reading of the register files (`read_register`), conversion of numbers written as text (`number`), normalization of city names
(`normalize_city`), reading of a birth date in mixed formats (`mixed_date`), and the chapter's figures.
"""
import io
import os
import re
import unicodedata

import numpy as np
import pandas as pd

D = os.environ.get("DATA", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"))


def path(name):
    return os.path.join(D, name)


# ------------------------------------------------------------------------------------------------ reading
def read_register(file):
    """Reads a monthly register export, whatever its format. Returns (typed table, displayed total, description)."""
    raw = open(file, "rb").read()
    try:
        text, enc = raw.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        text, enc = raw.decode("cp1252"), "cp1252"
    lines = text.splitlines()
    is_header = lambda l: re.match(r'^"?(Ticket no\.|Ticket)', l) is not None
    i0 = next(i for i, l in enumerate(lines) if is_header(l))
    sep = ";" if lines[i0].count(";") > lines[i0].count(",") else ","
    total = float(lines[-1].split(sep)[-1].strip('"').replace(",", "."))
    body = [l for l in lines[i0 + 1:-1] if not is_header(l)]
    t = pd.read_csv(io.StringIO("\n".join([lines[i0]] + body)), sep=sep, dtype=str)
    t.columns = [c.replace("Ticket no.", "ticket").replace("Ticket", "ticket").replace("Quantity", "Qty") for c in t.columns]
    t = t.rename(columns={"ticket": "ticket", "Date": "date", "Time": "time", "Item": "item", "Category": "category", "Qty": "quantity",
                          "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"})
    for c in ("unit_price", "amount"):
        t[c] = pd.to_numeric(t[c].str.replace(",", "."), errors="coerce")
    t["quantity"] = t["quantity"].astype(int)
    fmt = "%d/%m/%y" if re.fullmatch(r"\d\d/\d\d/\d\d", t["date"].iloc[0]) else "%d/%m/%Y"
    t["date"] = pd.to_datetime(t["date"], format=fmt)
    t["order_id"] = t["ticket"].str[1:].astype(int)
    return t, total, f"{enc}, separator '{sep}'"


def number(text):
    """"1 245,00 $" -> 1245.0; "45.9" -> 45.9"""
    s = str(text).replace("$", "").replace("\u202f", "").replace(" ", "").strip().replace(",", ".")
    return float(s)


def normalize_city(s):
    """"CITY A", "Cty A", "City A.", "city a" -> "City A"; the Arabic "المدينة أ" is handled separately."""
    s = str(s).strip().rstrip(".")
    m = re.fullmatch(r"(?i)ci?ty\s+([a-t])", s)
    return f"City {m.group(1).upper()}" if m else s


AR = ["أ", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش", "ص", "ض", "ط", "ظ", "ع", "غ", "ف"]
MONTHS = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}


def mixed_date(s, american=False):
    """Reads "03/11/1966", "1966-11-03", "3 November 1966". If american=True, dates with a "/" are read mm/dd/yyyy."""
    s = str(s).strip()
    try:
        if re.fullmatch(r"\d{4}-\d\d-\d\d", s):
            return pd.Timestamp(s)
        m = re.fullmatch(r"(\d{1,2}) (\w+) (\d{4})", s)
        if m:
            return pd.Timestamp(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
        m = re.fullmatch(r"(\d\d)/(\d\d)/(\d{4})", s)
        if m:
            a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            return pd.Timestamp(y, a, b) if american else pd.Timestamp(y, b, a)
    except (ValueError, KeyError):
        return pd.NaT
    return pd.NaT


# ------------------------------------------------------------------------------------------------ figures
def _style():
    import style
    style.setup()
    return style


def fig_missing(profile, png):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.2), gridspec_kw={"width_ratios": [1, 1.25]})
    cols = ["annual_income", "spend_2025", "avg_satisfaction"]
    pc = profile[cols].isna().mean() * 100
    ax[0].barh(cols, pc.values, color=st.BLUE)
    for i, v in enumerate(pc.values):
        ax[0].text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=9)
    ax[0].set_xlim(0, 22); ax[0].invert_yaxis(); ax[0].set_xlabel("Share of missing values (%)")
    ax[0].set_title("By column", loc="left")
    pattern = profile[cols].isna()
    names = {(0, 0, 0): "nothing missing", (1, 0, 0): "income only", (0, 0, 1): "satisfaction only", (0, 1, 0): "spending only", (1, 0, 1): "income + satisfaction",
             (1, 1, 0): "income + spending"}
    cnt = pattern.astype(int).apply(tuple, axis=1).value_counts()
    lab, val = [], []
    for k, n in cnt.items():
        lab.append(names.get(k, "other")); val.append(n)
    s = pd.Series(val, index=lab).groupby(level=0, sort=False).sum().sort_values(ascending=True)
    ax[1].barh(s.index, s.values, color=[st.MUTED if i == "nothing missing" else st.ORANGE for i in s.index])
    for i, v in enumerate(s.values):
        ax[1].text(v + 40, i, f"{int(v):,}", va="center", fontsize=9)
    ax[1].set_xlim(0, 5200); ax[1].set_xlabel("Number of customers"); ax[1].set_title("By combination of missing columns", loc="left")
    fig.tight_layout(); fig.savefig(png, dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_mechanisms(profile, truth, png):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(1, 3, figsize=(9.6, 3.1), sharey=True)
    can = profile.groupby("acquisition_channel")["spend_2025"].apply(lambda s: s.isna().mean() * 100)
    ax[0].bar(can.index, can.values, color=st.BLUE); ax[0].set_title("Spending, by channel\n(at random)", loc="left", fontsize=10)
    cl = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["< 30", "30-44", "45-59", "60+"])
    ra = profile.groupby(cl, observed=True)["annual_income"].apply(lambda s: s.isna().mean() * 100)
    ax[1].bar(ra.index.astype(str), ra.values, color=st.ORANGE); ax[1].set_title("Income, by age\n(depends on a known variable)", loc="left", fontsize=10)
    b = pd.cut(truth["avg_satisfaction"], [0, 2.5, 3.5, 4.5, 5.01], labels=["≤ 2.5", "2.5-3.5", "3.5-4.5", "> 4.5"])
    rs = profile["avg_satisfaction"].isna().groupby(b, observed=True).mean() * 100
    ax[2].bar(rs.index.astype(str), rs.values, color=st.RED); ax[2].set_title("Satisfaction, by its true value\n(depends on the missing value)", loc="left", fontsize=10)
    for a in ax:
        for p in a.patches:
            a.text(p.get_x() + p.get_width() / 2, p.get_height() + 0.8, f"{p.get_height():.0f}%", ha="center", fontsize=9)
    ax[0].set_ylabel("Share missing (%)"); ax[0].set_ylim(0, 48)
    fig.tight_layout(); fig.savefig(png, dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_outliers(m, png):
    """m: entered amounts with the columns quantity, unit_price, amount, anomaly (empty if none)."""
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    exp = m["quantity"] * m["unit_price"]
    good = m["anomaly"].isna()
    ax.scatter(exp[good], m.loc[good, "amount"], s=6, color=st.MUTED, alpha=0.5, label="correct amounts")
    colors = {"decimal_x10": st.ORANGE, "decimal_x100": st.RED, "sign_flipped": st.VIOLET, "zero": st.AQUA, "placeholder_9999": st.BLUE}
    names = {"decimal_x10": "decimal point ×10", "decimal_x100": "decimal point ×100", "sign_flipped": "sign flipped", "zero": "zero", "placeholder_9999": "9999"}
    for k, c in colors.items():
        s = m["anomaly"] == k
        ax.scatter(exp[s], m.loc[s, "amount"], s=22, color=c, label=names[k], edgecolor="white", linewidth=0.4)
    xs = np.linspace(exp.min(), exp.max(), 50)
    ax.fill_between(xs, 0.8 * xs, xs, color=st.BLUE, alpha=0.10, label="plausible amount: 80% to 100% of qty × price")
    ax.set_xscale("log"); ax.set_yscale("symlog", linthresh=10); ax.set_ylim(-1000, 60000)
    ax.set_xlabel("Quantity × unit price ($)"); ax.set_ylabel("Amount entered ($)")
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
    fig.tight_layout(); fig.savefig(png, dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_unit(site, png):
    """site: DataFrame with 'month' (period), 'raw_total' (number read as it is) and 'corrected_total'."""
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    g = site.groupby("month")[["raw_total", "corrected_total"]].median()
    x = np.arange(len(g)); lab = [str(p)[5:] for p in g.index]
    ax.plot(x, g["raw_total"], marker="o", color=st.RED, label="amount read as it is")
    ax.plot(x, g["corrected_total"], marker="o", color=st.BLUE, label="after correction (cents -> dollars)")
    ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(lab)
    ax.set_xlabel("Month of 2025"); ax.set_ylabel("Median order amount ($, log scale)")
    ax.axvline(7.5, color=st.MUTED, lw=0.8, ls="--"); ax.text(7.4, 3000, "September 15:\nthe unit changes", fontsize=8, color=st.INK2, ha="right")
    ax.legend(frameon=False, fontsize=8, loc="center left")
    fig.tight_layout(); fig.savefig(png, dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_imputation(true, mean_imp, reg_imp, png):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(1, 3, figsize=(9.6, 2.9), sharex=True, sharey=True)
    bins = np.linspace(0, 70000, 36)
    for a, (s, title, c) in zip(ax, [(true, "Truth (never known)", st.MUTED), (mean_imp, "Mean imputation", st.ORANGE), (reg_imp, "Regression imputation", st.BLUE)]):
        a.hist(s, bins=bins, color=c)
        a.set_title(f"{title}\nstandard deviation: ${s.std():,.0f}", loc="left", fontsize=9.5)
        a.set_xlabel("Annual income ($)")
    ax[0].set_ylabel("Number of customers")
    fig.tight_layout(); fig.savefig(png, dpi=200, bbox_inches="tight"); plt.close(fig)
