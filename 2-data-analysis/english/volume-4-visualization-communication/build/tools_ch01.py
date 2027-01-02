"""Tools for chapter 1 (visualization principles): loading the data and drawing the figures, shared by the book and the workbook.

Each `fig_*` function produces a PNG in `figures/` (style of the book: `build/style.py`). The code of the figures lives here so as not to clutter the text.
The data are those of the shop (Volume III); everything is simulated."""
import os
import functools
import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Wedge
from matplotlib.ticker import FuncFormatter

import style
from style import setup, save, BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED, GRID, AXIS, SURFACE, SEQ, DIV

D = os.environ.get("DATA") or "data"
MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
DAYS = ["Mon.", "Tue.", "Wed.", "Thu.", "Fri.", "Sat.", "Sun."]
CATS = ["Garden", "Home", "Décor", "Cookware", "Bath", "Stationery"]
PALETTE = [BLUE, ORANGE, AQUA, VIOLET, RED]
GRAY = "#b9b8b0"
# darkened versions of the palette, for TEXT only: more than 4.5:1 on the light background (section 1.3.4)
BLUE_DARK, ORANGE_DARK, AQUA_DARK, RED_DARK = "#256abf", "#b84f26", "#137a55", "#c93a39"
NAMES = {"email": "Email", "direct": "Direct", "organic": "Organic search", "referral": "Partner sites", "paid": "Paid ads", "social": "Social media"}
DRAFT = {"social": "#ff0000", "direct": "#00cc00", "paid": "#0000ff", "email": "#ffcc00", "referral": "#ff00ff", "organic": "#00cccc"}     # order and colors of the draft
setup()


def num(x, nd=0):
    """number in the American style: comma for thousands, decimal point"""
    return f"{x:,.{nd}f}"


def _kt(x, _=None):
    return "$" + num(x / 1000) + " thousand" if abs(x) >= 1000 else num(x)


def _title(ax, t, sub=None):
    """title on the left, in bold, with a discreet subtitle"""
    ax.set_title(t, loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=16 if sub else 8)
    if sub:
        ax.text(0, 1.015, sub, transform=ax.transAxes, fontsize=8.5, color=MUTED, va="bottom")


@functools.lru_cache(maxsize=1)
def load():
    j = pd.read_csv(f"{D}/daily_activity.csv", parse_dates=["date"])
    orders = pd.read_csv(f"{D}/orders.csv", parse_dates=["order_date"])
    lines = pd.read_csv(f"{D}/order_lines.csv")
    prod = pd.read_csv(f"{D}/products.csv")
    cust = pd.read_csv(f"{D}/customers.csv")
    x = lines.merge(orders[["order_id", "order_date", "channel", "customer_id", "promo_code"]], on="order_id").merge(prod[["product_id", "category", "product_name"]], on="product_id")
    x["year"], x["month"] = x["order_date"].dt.year, x["order_date"].dt.month
    sess = pd.read_csv(f"{D}/web_sessions.csv")
    bud = pd.read_csv(f"{D}/budget_actual_2025.csv")
    inc = pd.read_csv(f"{D}/monthly_income_statement.csv")
    deliv = pd.read_csv(f"{D}/deliveries.csv")
    ret = pd.read_csv(f"{D}/returns.csv")
    cities = pd.read_csv(f"{D}/cities.csv")
    return dict(j=j, orders=orders, lines=lines, prod=prod, cust=cust, x=x, sess=sess, bud=bud, inc=inc, deliv=deliv, ret=ret, cities=cities)


def monthly_revenue(year=2025, by=None):
    x = load()["x"]
    x = x[x["year"] == year]
    if by is None:
        return x.groupby("month")["amount"].sum()
    return x.pivot_table(index="month", columns=by, values="amount", aggfunc="sum", fill_value=0)


def category_revenue(year=2025):
    x = load()["x"]
    return x[x["year"] == year].groupby("category")["amount"].sum().sort_values(ascending=False)


def source_conversion():
    s = load()["sess"]
    return (s.groupby("source")["ordered"].mean() * 100).sort_values(ascending=False)


def city_revenue(year=2025):
    c = load()
    x = c["x"][c["x"]["year"] == year].merge(c["cust"][["customer_id", "city"]], on="customer_id")
    return x.groupby("city")["amount"].sum()


# ------------------------------------------------------------------------------------------------------------------ 1.1 choosing
def fig_tree():
    """from the question to the chart: a decision tree"""
    rows = [("Compare quantities (categories, channels)", "horizontal bars, sorted"), ("See a change over time", "line (or bars if there are few points)"),
            ("Show a composition (shares of a total)", "100% stacked bars"), ("See the distribution of a variable", "histogram, box plot"),
            ("See a relationship between two variables", "scatter plot (+ trend curve)"), ("Compare with the budget, with a target", "variance bars, or bars + target marker"),
            ("Explain how one total leads to another", "waterfall"), ("Follow a conversion step by step", "funnel bars"),
            ("Cross two categories (day × month)", "heatmap"), ("Locate places", "map: proportional circles, polygons")]
    fig, ax = plt.subplots(figsize=(9.2, 5.3))
    ax.axis("off"); ax.set_xlim(-0.1, 10.05); ax.set_ylim(0, len(rows) + 1.2)
    ax.text(0, len(rows) + 0.75, "What is my question?", fontsize=11, fontweight="bold", color=INK)
    ax.text(5.45, len(rows) + 0.75, "Which chart?", fontsize=11, fontweight="bold", color=INK)
    for i, (q, g) in enumerate(rows):
        y = len(rows) - i - 0.3
        ax.add_patch(FancyBboxPatch((0, y - 0.32), 5.0, 0.64, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#e8f0fb", ec=BLUE, lw=0.8))
        ax.text(0.15, y, q, va="center", fontsize=8.8, color=INK)
        ax.annotate("", xy=(5.4, y), xytext=(5.05, y), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1))
        ax.add_patch(FancyBboxPatch((5.45, y - 0.32), 4.5, 0.64, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#e6f6ef", ec=AQUA, lw=0.8))
        ax.text(5.6, y, g, va="center", fontsize=8.8, color=INK)
    save(fig, "ch01-decision-tree.png")


def fig_encodings():
    """the same series of six values (in alphabetical order, so that the reader really has to rank them), encoded by position, length, angle, area, and color"""
    s = category_revenue().sort_index()
    v = s.values / 1000
    n = len(v)
    initials = [name[0] for name in s.index]
    fig, axs = plt.subplots(1, 5, figsize=(12.5, 3.0))
    for a in axs:
        a.set_xticks([]); a.set_yticks([]); a.grid(False)
        for sp in a.spines.values():
            sp.set_visible(False)
    a = axs[0]; a.set_xlim(-250, 400); a.set_ylim(-0.5, n - 0.5)
    for i, val in enumerate(v):
        a.plot([val], [n - 1 - i], "o", color=BLUE, ms=7)
    a.axhline(-0.5, color=AXIS, lw=0.8); a.set_title("Position\n(the most precise)", fontsize=9.5, color=INK)
    for i, name in enumerate(s.index):
        a.text(-245, n - 1 - i, name, fontsize=8.5, va="center", color=INK2)
    a = axs[1]; a.set_xlim(0, 400); a.set_ylim(-0.5, n - 0.5)
    for i, val in enumerate(v):
        a.barh(n - 1 - i, val, height=0.6, color=BLUE)
        a.text(-12, n - 1 - i, initials[i], fontsize=8.5, va="center", ha="right", color=INK2)
    a.set_title("Length\n(very precise)", fontsize=9.5, color=INK)
    a = axs[2]; a.set_aspect("equal"); a.set_xlim(-1.25, 1.25); a.set_ylim(-1.25, 1.25)
    ang = 90
    for i, val in enumerate(v):
        w = 360 * val / v.sum()
        a.add_patch(Wedge((0, 0), 1, ang - w, ang, fc=PALETTE[i % 5] if i < 5 else MUTED, ec="white", lw=1))
        mid = np.radians(ang - w / 2); a.text(1.14 * np.cos(mid), 1.14 * np.sin(mid), initials[i], fontsize=8.5, ha="center", va="center", color=INK2)
        ang -= w
    a.set_title("Angle\n(moderately precise)", fontsize=9.5, color=INK)
    a = axs[3]; a.set_aspect("equal"); a.set_xlim(-0.6, 6.4); a.set_ylim(-1.5, 3.2)
    for i, val in enumerate(v):
        xc, yc = 0.55 + (i % 3) * 2.1, 2.3 - (i // 3) * 2.2
        a.add_patch(Circle((xc, yc), 0.75 * np.sqrt(val / v.max()), fc=BLUE, ec="white")); a.text(xc, yc - 1.15, initials[i], fontsize=8.5, ha="center", va="center", color=INK2)
    a.set_title("Area\n(imprecise)", fontsize=9.5, color=INK)
    a = axs[4]; a.set_xlim(0, 3); a.set_ylim(0, 2)
    for i, val in enumerate(v):
        x0, y0 = (i % 3) * 1.0, 1 - (i // 3) * 1.0
        a.add_patch(Rectangle((x0, y0), 0.95, 0.95, fc=SEQ(0.15 + 0.85 * val / v.max()), ec="white"))
        a.text(x0 + 0.475, y0 + 0.475, initials[i], fontsize=8.5, ha="center", va="center", color="white" if val / v.max() > 0.5 else INK)
    a.set_title("Color (intensity)\n(the least precise)", fontsize=9.5, color=INK)
    fig.suptitle("The same six revenue figures by category, encoded in five ways: in which panel are they easiest to rank?", fontsize=10, color=INK2, x=0.01, ha="left", y=1.08)
    save(fig, "ch01-encodings.png")


def fig_four_ways():
    """the same dataset (monthly revenue 2025 by channel) told in four ways"""
    p = monthly_revenue(2025, "channel") / 1000
    cols = {"Shop": BLUE, "Website": ORANGE, "Social": AQUA}
    dark = {"Shop": BLUE_DARK, "Website": ORANGE_DARK, "Social": AQUA_DARK}
    fig, axs = plt.subplots(2, 2, figsize=(10.5, 6.2))
    a = axs[0, 0]; w = 0.27
    for k, c in enumerate(cols):
        a.bar(p.index + (k - 1) * w, p[c], w, color=cols[c], label=c)
    a.set_title("Grouped bars: compare the channels month by month", loc="left", fontsize=9.5)
    a.legend(ncol=3, fontsize=8, loc="upper left")
    a = axs[0, 1]
    for c in cols:
        a.plot(p.index, p[c], color=cols[c], lw=2)
        a.text(12.15, p[c].iloc[-1], c, color=dark[c], fontsize=8.5, va="center")
    a.set_xlim(1, 13.6); a.set_ylim(0, None); a.set_title("Lines: follow how each channel changes", loc="left", fontsize=9.5)
    a = axs[1, 0]
    a.stackplot(p.index, [p[c] for c in cols], colors=list(cols.values()), labels=list(cols))
    a.set_title("Stacked areas: see the total and what it is made of", loc="left", fontsize=9.5); a.legend(ncol=3, fontsize=8, loc="upper left")
    a = axs[1, 1]
    im = a.imshow(p[list(cols)].T.values, aspect="auto", cmap=SEQ)
    a.set_yticks(range(3)); a.set_yticklabels(list(cols)); a.set_xticks(range(12)); a.set_xticklabels([m[:1].upper() for m in MONTHS]); a.grid(False)
    a.set_title("Heatmap: spot the strong months of each channel", loc="left", fontsize=9.5)
    for ax in axs.ravel()[:3]:
        ax.set_xticks(range(1, 13)); ax.set_xticklabels([m[:1].upper() for m in MONTHS]); ax.set_ylabel("$ thousand")
    fig.tight_layout()
    save(fig, "ch01-four-ways.png")


def fig_gallery():
    """one question, one chart: eight small examples on the shop's data"""
    c = load()
    fig, axs = plt.subplots(2, 4, figsize=(13, 6.4))
    a = axs[0, 0]; s = category_revenue().sort_values() / 1000
    a.barh(s.index, s.values, color=BLUE); a.set_title("Compare\n2025 revenue by category ($ thousand)", loc="left", fontsize=9); a.grid(False)
    a = axs[0, 1]; m = monthly_revenue() / 1000
    a.plot(m.index, m.values, color=BLUE); a.set_xticks([1, 4, 7, 10]); a.set_xticklabels(["Jan.", "Apr.", "July", "Oct."]); a.set_title("Change over time\nMonthly revenue 2025 ($ thousand)", loc="left", fontsize=9)
    a = axs[0, 2]; t = c["x"].groupby(["year", "channel"])["amount"].sum().unstack(); t = t.div(t.sum(axis=1), axis=0) * 100
    bottom = np.zeros(3)
    for k, cn in enumerate(["Shop", "Website", "Social"]):
        a.bar(t.index.astype(str), t[cn], bottom=bottom, color=[BLUE, ORANGE, AQUA][k], label=cn); bottom += t[cn].values
    a.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3); a.set_title("Composition\nChannels' shares of revenue (%)", loc="left", fontsize=9); a.grid(False)
    a = axs[0, 3]; val = c["lines"].groupby("order_id")["amount"].sum()
    a.hist(val, bins=40, color=BLUE); a.set_xticks([0, 500, 1000]); a.xaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x))); a.yaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x))); a.set_title("Distribution\nValue of an order ($)", loc="left", fontsize=9)
    a = axs[1, 0]; w = c["j"].assign(week=c["j"]["date"].dt.to_period("W")).groupby("week").agg(ads=("ad_spend", "sum"), orders=("order_count", "sum")).iloc[1:-1]
    a.scatter(w["ads"] / 1000, w["orders"], s=6, color=BLUE, alpha=0.5); a.set_title("Relationship\nAd spend ($ thousand) and orders, weekly", loc="left", fontsize=9)
    a = axs[1, 1]; g = c["bud"].groupby("category")[["revenue_budget", "revenue_actual"]].sum(); e = ((g["revenue_actual"] / g["revenue_budget"] - 1) * 100).sort_values()
    a.barh(e.index, e.values, color=[RED if v < 0 else AQUA for v in e.values]); a.axvline(0, color=INK2, lw=0.8); a.set_title("Gap to a target\nActual versus budget 2025 (%)", loc="left", fontsize=9); a.grid(False)
    a = axs[1, 2]; s = c["sess"]; st = [len(s), s["add_to_cart"].sum(), s["checkout_started"].sum(), s["ordered"].sum()]
    a.barh(["Sessions", "Cart", "Checkout", "Order"][::-1], st[::-1], color=BLUE); a.set_title("Funnel\nWebsite sessions 2025", loc="left", fontsize=9); a.grid(False)
    a.set_xticks([0, 50000, 100000]); a.xaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x)))
    a = axs[1, 3]; v = c["cities"].merge(city_revenue().rename("revenue"), left_on="city", right_index=True)
    a.scatter(v["x_km"], v["y_km"], s=v["revenue"] / 1200, color=BLUE, alpha=0.55, edgecolor="white"); a.set_title("Geography\n2025 revenue by city (circles)", loc="left", fontsize=9)
    a.set_xticks([]); a.set_yticks([]); a.grid(False); a.set_aspect("equal")
    fig.tight_layout()
    save(fig, "ch01-gallery.png")


def fig_pie():
    """pie chart with six slices versus sorted bars"""
    s = category_revenue()
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"width_ratios": [1, 1.25]})
    cols = [BLUE, ORANGE, AQUA, VIOLET, RED, MUTED]
    axs[0].pie(s.values, labels=s.index, colors=cols, startangle=90, wedgeprops=dict(ec="white"), textprops=dict(fontsize=8.5))
    axs[0].set_title("Pie chart: you can guess the order, not the gaps", loc="left", fontsize=9.5)
    t = s.sort_values() / s.sum() * 100
    axs[1].barh(t.index, t.values, color=BLUE); axs[1].grid(False)
    for i, v in enumerate(t.values):
        axs[1].text(v + 0.5, i, num(v, 1) + "%", va="center", fontsize=8.5, color=INK)
    axs[1].set_xlim(0, 33); axs[1].set_title("Sorted bars: the order and the gaps can be read", loc="left", fontsize=9.5)
    axs[1].set_xticks([])
    fig.tight_layout()
    save(fig, "ch01-pie.png")


def fig_waterfall():
    """waterfall: from gross margin to operating income, 2025"""
    inc = load()["inc"]
    d = inc[inc["month"].str[:4] == "2025"].sum(numeric_only=True)
    steps = [("Gross\nmargin", d["gross_margin"]), ("Staff", -d["staff_costs"]), ("Rent and\nutilities", -d["rent_utilities"]), ("Marketing", -d["marketing"]),
             ("Delivery", -d["delivery"]), ("Bank\nfees", -d["bank_fees"]), ("Deprec.", -d["depreciation"]), ("Other", -d["other_costs"])]
    fig, ax = plt.subplots(figsize=(9.5, 4.0))
    cum = 0
    for i, (name, v) in enumerate(steps):
        if i == 0:
            ax.bar(i, v, color=BLUE); cum = v
            ax.text(i, v + 6000, num(v / 1000), ha="center", fontsize=9, color=INK)
        else:
            ax.bar(i, v, bottom=cum, color=RED)
            ax.text(i, cum + 6000, num(v / 1000).replace("-", "−"), ha="center", fontsize=9, color=INK); cum += v
    ax.bar(len(steps), cum, color=AQUA); ax.text(len(steps), cum + 6000, num(cum / 1000), ha="center", fontsize=9, color=INK)
    ax.set_xticks(range(len(steps) + 1)); ax.set_xticklabels([e[0] for e in steps] + ["Operating\nincome"], fontsize=8.5); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, steps[0][1] * 1.12)
    ax.set_title("Staff, marketing, and rent absorb two-thirds of the 2025 gross margin ($ thousand)", loc="left", fontsize=10, fontweight="bold", color=INK, pad=14)
    save(fig, "ch01-waterfall.png")
    return cum


def fig_weekly_heatmap():
    x = load()["x"]
    x = x[x["year"] == 2025].copy()
    c = x.drop_duplicates("order_id")
    c = c.assign(day=c["order_date"].dt.dayofweek)
    t = c.groupby(["day", "month"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(8.8, 3.3))
    im = ax.imshow(t.values, cmap=SEQ, aspect="auto")
    ax.set_yticks(range(7)); ax.set_yticklabels(DAYS); ax.set_xticks(range(12)); ax.set_xticklabels(MONTHS, fontsize=8.5); ax.grid(False)
    for i in range(7):
        for k in range(12):
            ax.text(k, i, int(t.values[i, k]), ha="center", va="center", fontsize=7.5, color="white" if t.values[i, k] > t.values.max() * 0.55 else INK)
    ax.set_title("Orders in 2025: Saturdays and the end of the year dominate", loc="left", fontsize=10, fontweight="bold", color=INK)
    save(fig, "ch01-heatmap.png")


def fig_nine_slice_pie():
    """pie chart with nine slices versus bars"""
    s = city_revenue().sort_values(ascending=False)
    top = pd.concat([s.head(8), pd.Series({"Other cities": s.iloc[8:].sum()})])
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"width_ratios": [1, 1.2]})
    cmap = plt.get_cmap("tab10")
    axs[0].pie(top.values, labels=top.index, colors=[cmap(i) for i in range(9)], startangle=90, wedgeprops=dict(ec="white"), textprops=dict(fontsize=8))
    axs[0].set_title("Nine slices: too many colors, angles too close", loc="left", fontsize=9.5)
    t = pd.concat([top.iloc[[8]], top.iloc[:8].sort_values()]) / top.sum() * 100
    axs[1].barh(t.index, t.values, color=[GRAY if k == "Other cities" else BLUE for k in t.index]); axs[1].grid(False); axs[1].set_xticks([])
    for i, v in enumerate(t.values):
        axs[1].text(v + 0.3, i, num(v, 1) + "%", va="center", fontsize=8.5)
    axs[1].set_title("Sorted bars: the ranking is read at a glance", loc="left", fontsize=9.5); axs[1].set_xlim(0, t.max() * 1.18)
    fig.tight_layout()
    save(fig, "ch01-nine-slice-pie.png")


# ------------------------------------------------------------------------------------------------------------------ 1.2 clarity
def _draft(ax, title="Chart 1", title_size=10):
    s = source_conversion()
    order = list(DRAFT)
    ax.bar(order, [s[k] for k in order], color=list(DRAFT.values()), label=order)
    ax.grid(True, color="black", lw=0.5); ax.set_title(title, fontsize=title_size); ax.set_ylabel("value"); ax.legend(fontsize=6, ncol=2)
    ax.tick_params(axis="x", rotation=45, labelsize=7)
    return s


def fig_before_after():
    """before / after: the website's conversion rate by source"""
    s = source_conversion().sort_values()
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw={"width_ratios": [1, 1.25]})
    with plt.rc_context({"axes.facecolor": "white", "figure.facecolor": "white", "axes.spines.right": True, "axes.spines.top": True}):
        _draft(axs[0])
    a = axs[1]
    cols = [BLUE if k == "email" else GRAY for k in s.index]
    a.barh([NAMES[k] for k in s.index], s.values, color=cols); a.grid(False); a.set_xticks([])
    for sp in ("bottom", "left"):
        a.spines[sp].set_visible(False)
    for i, (k, v) in enumerate(s.items()):
        a.text(v + 0.12, i, num(v, 1) + "%", va="center", fontsize=9, color=INK, fontweight="bold" if k == "email" else "normal")
    a.set_xlim(0, 10.3)
    a.set_title("A visitor who comes from an email orders 4 times as often\nas a visitor who comes from social media", loc="left", fontsize=10.5, fontweight="bold", color=INK)
    a.text(0, -0.9, "Share of website sessions that end in an order, 2025. Source: web sessions (127,022 sessions).", fontsize=8, color=INK2, transform=a.transData)
    fig.tight_layout(w_pad=3)
    save(fig, "ch01-before-after.png")


def fig_steps():
    """five cleanup steps on the same chart"""
    s = source_conversion()
    fig, axs = plt.subplots(2, 3, figsize=(12.5, 6.4))
    # 0 draft
    a = axs[0, 0]
    with plt.rc_context({"axes.facecolor": "white"}):
        _draft(a)
    a.set_title("0. The draft: \"Chart 1\"", loc="left", fontsize=9); a.set_title("")
    # 1 sort
    t = s.sort_values()
    a = axs[0, 1]; a.barh([NAMES[k] for k in t.index], t.values, color=[DRAFT[k] for k in t.index]); a.tick_params(labelsize=7.5)
    a.set_title("1. Put in order: horizontal bars, sorted", loc="left", fontsize=9)
    # 2 color
    a = axs[0, 2]; a.barh([NAMES[k] for k in t.index], t.values, color=[BLUE if k == "email" else GRAY for k in t.index]); a.tick_params(labelsize=7.5)
    a.set_title("2. One color, an accent on the message", loc="left", fontsize=9)
    # 3 direct labels, no grid
    a = axs[1, 0]; a.barh([NAMES[k] for k in t.index], t.values, color=[BLUE if k == "email" else GRAY for k in t.index]); a.grid(False); a.set_xticks([]); a.tick_params(labelsize=7.5)
    for i, v in enumerate(t.values):
        a.text(v + 0.1, i, num(v, 1) + "%", va="center", fontsize=8)
    a.set_xlim(0, 10); a.set_title("3. Label directly, remove grid and axis", loc="left", fontsize=9)
    # 4 headline title
    a = axs[1, 1]; a.barh([NAMES[k] for k in t.index], t.values, color=[BLUE if k == "email" else GRAY for k in t.index]); a.grid(False); a.set_xticks([]); a.tick_params(labelsize=7.5)
    for i, v in enumerate(t.values):
        a.text(v + 0.1, i, num(v, 1) + "%", va="center", fontsize=8)
    for sp in ("bottom", "left"):
        a.spines[sp].set_visible(False)
    a.set_xlim(0, 10)
    a.set_title("4. A title that states the conclusion + the source\nEmail converts 4 times as well as social media", loc="left", fontsize=8.5, color=INK)
    a.text(0, -1.15, "Sessions that end in an order, 2025. Source: web sessions.", fontsize=7.5, color=INK2, transform=a.transData)
    a2 = axs[1, 2]; a2.axis("off")
    a2.text(0, 0.95, "Checklist", fontsize=10, fontweight="bold", color=INK, va="top")
    for i, l in enumerate(["Do I have one single idea?", "Does the title state the conclusion?", "Are the bars sorted?", "Do the colors mean something?", "Can I remove anything?", "Are the unit and the source there?"]):
        a2.text(0.02, 0.8 - i * 0.13, "–  " + l, fontsize=9, color=INK2, va="top")
    fig.tight_layout()
    save(fig, "ch01-steps.png")


def fig_title():
    """descriptive title versus headline title, same chart"""
    m = monthly_revenue() / 1000
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.8), sharey=True)
    for a in axs:
        a.plot(m.index, m.values, color=BLUE, lw=2.2); a.set_xticks(range(1, 13)); a.set_xticklabels([k[:1].upper() for k in MONTHS]); a.set_ylim(0, 200)
    axs[0].set_title("Monthly revenue 2025", loc="left", fontsize=10); axs[0].set_ylabel("$ thousand")
    a = axs[1]
    share = (m[11] + m[12]) / m.sum() * 100
    a.set_title(f"Monthly revenue is multiplied by {num(m[12] / m[2], 1)} between February and December:\nNovember and December bring in {num(share)}% of the year", loc="left", fontsize=10, fontweight="bold", color=INK, pad=10)
    a.annotate(f"February: ${num(m[2])} thousand", xy=(2, m[2]), xytext=(2.4, 25), arrowprops=dict(arrowstyle="-", color=MUTED), fontsize=8.5, color=INK2)
    a.annotate(f"December: ${num(m[12])} thousand", xy=(12, m[12]), xytext=(7.0, 188), arrowprops=dict(arrowstyle="-", color=MUTED), fontsize=8.5, color=INK2)
    a.axvspan(10.5, 12.5, color=ORANGE, alpha=0.12); a.text(11.5, 20, "November-\nDecember", ha="center", fontsize=8, color=ORANGE_DARK)
    fig.tight_layout()
    save(fig, "ch01-title.png")
    return m


def fig_small_multiples():
    p = monthly_revenue(2025, "category") / 1000
    cols = [BLUE, ORANGE, AQUA, VIOLET, RED, MUTED]
    fig = plt.figure(figsize=(12.5, 4.3))
    gs = fig.add_gridspec(2, 5, width_ratios=[2.2, 1, 1, 1, 0.02])
    a = fig.add_subplot(gs[:, 0])
    for k, c in enumerate(CATS):
        a.plot(p.index, p[c], color=cols[k], lw=1.6, label=c)
    a.set_ylim(0, 75); a.legend(fontsize=7.5, ncol=2, loc="upper left"); a.set_title("Six lines on a single chart:\nwho is who?", loc="left", fontsize=9.5); a.set_xticks([1, 4, 7, 10]); a.set_xticklabels(["Jan.", "Apr.", "July", "Oct."])
    a.set_ylabel("revenue 2025 ($ thousand per month)", fontsize=8.5)
    for k, c in enumerate(CATS):
        b = fig.add_subplot(gs[k // 3, 1 + k % 3])
        for c2 in CATS:
            b.plot(p.index, p[c2], color=GRID, lw=1)
        b.plot(p.index, p[c], color=BLUE, lw=2)
        b.set_title(c, loc="left", fontsize=9, color=INK); b.set_xticks([1, 7]); b.set_xticklabels(["Jan.", "July"] if k >= 3 else []); b.set_ylim(0, p.values.max() * 1.05); b.tick_params(labelsize=8)
        if k % 3: b.set_yticklabels([])
    fig.suptitle("The garden peaks in summer, the other five categories in December: small multiples show it, same scale in every panel", x=0.125, ha="left", y=1.04, fontsize=10, fontweight="bold", color=INK)
    save(fig, "ch01-small-multiples.png")


def fig_projection():
    """the same chart with small and large fonts, seen on a projection screen"""
    s = source_conversion().sort_values()
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.6))
    for a, fs, t in ((axs[0], 6.5, "6.5-point fonts: unreadable from the back of a room"), (axs[1], 12, "12-point fonts: almost twice as large")):
        a.barh(list(s.index), s.values, color=BLUE); a.tick_params(labelsize=fs); a.set_title(t, loc="left", fontsize=fs + 1.5)
        a.set_xlabel("conversion rate (%)", fontsize=fs)
        a.grid(False)
        for i, v in enumerate(s.values):
            a.text(v + 0.1, i, num(v, 1), va="center", fontsize=fs)
        a.set_xlim(0, 10.5); a.set_xticks([])
    fig.tight_layout()
    save(fig, "ch01-projection.png")


# ------------------------------------------------------------------------------------------------------------------ 1.3 colors
def fig_palettes():
    c = load()
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.8), gridspec_kw={"width_ratios": [1, 1.35, 1.35]})
    s = category_revenue() / 1000
    axs[0].bar(range(6), s.values, color=[BLUE, ORANGE, AQUA, VIOLET, RED, MUTED]); axs[0].set_xticks(range(6)); axs[0].set_xticklabels(list(s.index), fontsize=8, rotation=30, ha="right")
    axs[0].set_title("Qualitative: unordered categories\n(2025 revenue, $ thousand)", loc="left", fontsize=9.5); axs[0].grid(False)
    x = c["x"][c["x"]["year"] == 2025]
    t = x.pivot_table(index="category", columns="month", values="amount", aggfunc="sum").reindex(CATS)
    im = axs[1].imshow(t.values / 1000, cmap=SEQ, aspect="auto"); axs[1].set_yticks(range(6)); axs[1].set_yticklabels(CATS, fontsize=8); axs[1].set_xticks(range(12)); axs[1].set_xticklabels([m[:1].upper() for m in MONTHS], fontsize=8); axs[1].grid(False)
    axs[1].set_title("Sequential: from low to high ($ thousand)", loc="left", fontsize=9.5); plt.colorbar(im, ax=axs[1], fraction=0.04, pad=0.02)
    b = c["bud"].pivot_table(index="category", columns="month", values=["revenue_budget", "revenue_actual"], aggfunc="sum")
    e = ((b["revenue_actual"] / b["revenue_budget"] - 1) * 100).reindex(CATS)
    lim = 25
    im = axs[2].imshow(e.values, cmap=DIV.reversed(), vmin=-lim, vmax=lim, aspect="auto"); axs[2].set_yticks(range(6)); axs[2].set_yticklabels(CATS, fontsize=8); axs[2].set_xticks(range(12)); axs[2].set_xticklabels([m[:1].upper() for m in MONTHS], fontsize=8); axs[2].grid(False)
    axs[2].set_title("Diverging: variance from budget, centered on 0 (%)\nblue: above budget, red: below", loc="left", fontsize=9.5); plt.colorbar(im, ax=axs[2], fraction=0.04, pad=0.02, extend="max")
    fig.tight_layout()
    save(fig, "ch01-palettes.png")


# matrices that simulate color vision (Machado, Oliveira, Fernandes 2009, severity 1.0)
MATRICES = {"Protanopia": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
            "Deuteranopia": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
            "Tritanopia": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]])}


def _rgb(c):
    return np.array(matplotlib.colors.to_rgb(c))


def simulate(c, name):
    """color as seen by a person with a color vision deficiency (or in grayscale)"""
    v = _rgb(c)
    if name == "Grayscale":
        g = 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
        return (g, g, g)
    lin = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    o = MATRICES[name] @ lin
    o = np.clip(o, 0, 1)
    out = np.where(o <= 0.0031308, 12.92 * o, 1.055 * o ** (1 / 2.4) - 0.055)
    return tuple(np.clip(out, 0, 1))


def luminance(c):
    v = _rgb(c)
    lin = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(c1, c2):
    """WCAG contrast ratio between two colors"""
    a, b = sorted([luminance(c1), luminance(c2)], reverse=True)
    return (a + 0.05) / (b + 0.05)


def fig_color_blindness():
    bad = ["#d62728", "#2ca02c", "#bcbd22", "#8c564b", "#1f77b4"]
    views = ["Typical vision", "Protanopia", "Deuteranopia", "Tritanopia", "Grayscale"]
    fig, axs = plt.subplots(2, 5, figsize=(13, 4.6))
    val = [8, 6, 5, 4, 3]
    for r, (pal, tit) in enumerate(((bad, "Classic \"red-green\" palette"), (PALETTE, "The book's palette"))):
        for k, v in enumerate(views):
            a = axs[r, k]
            cols = [pal[i] if v == "Typical vision" else simulate(pal[i], v) for i in range(5)]
            a.bar(range(5), val, color=cols); a.set_xticks([]); a.set_yticks([]); a.grid(False)
            for sp in a.spines.values():
                sp.set_visible(False)
            a.set_title(v if r == 0 else "", fontsize=9, color=INK)
        axs[r, 0].set_ylabel(tit, fontsize=8.5, rotation=90, labelpad=6)
    fig.suptitle("The same bars seen by different people: never rely on color alone", x=0.01, ha="left", y=1.0, fontsize=10, color=INK2)
    fig.tight_layout()
    save(fig, "ch01-color-blindness.png")


def fig_contrast():
    pairs = [("Main text", INK, SURFACE), ("Secondary text", INK2, SURFACE), ("Discreet text (tick labels)", MUTED, SURFACE), ("Blue on light background", BLUE, SURFACE),
             ("Orange on light background", ORANGE, SURFACE), ("Aqua on light background", AQUA, SURFACE), ("White on blue", "#ffffff", BLUE), ("Light gray on white", "#c8c8c8", "#ffffff")]
    fig, ax = plt.subplots(figsize=(9.5, 4.0)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, len(pairs) + 0.5)
    for i, (n, fg, bg) in enumerate(pairs):
        y = len(pairs) - i - 0.4
        r = contrast(fg, bg)
        ax.add_patch(Rectangle((0, y - 0.38), 4.6, 0.76, fc=bg, ec=AXIS, lw=0.6)); ax.text(0.15, y, "Late deliveries: 12 orders", color=fg, fontsize=9, va="center")
        ax.text(4.8, y, n, fontsize=8.8, va="center", color=INK)
        ax.text(7.9, y, f"{num(r, 1)}:1", fontsize=9, va="center", fontweight="bold", color=INK)
        ax.text(8.8, y, "any text" if r >= 4.5 else ("large text" if r >= 3 else "insufficient"), fontsize=8.5, va="center", color=AQUA_DARK if r >= 4.5 else (ORANGE_DARK if r >= 3 else RED_DARK))
    ax.set_title("Contrast ratio (usual legibility threshold: 4.5:1 for body text, 3:1 for large text)", loc="left", fontsize=9.5, color=INK2)
    save(fig, "ch01-contrast.png")


def fig_design_system():
    """one page of rules for the shop's dashboards (drawn)"""
    fig = plt.figure(figsize=(11.5, 6.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 11.5); ax.set_ylim(0, 6.4)
    ax.text(0.3, 6.05, "Design system — the shop's dashboards", fontsize=13, fontweight="bold", color=INK)
    ax.text(0.3, 5.75, "One page of rules, reread before every new dashboard", fontsize=9, color=INK2)
    ax.text(0.3, 5.3, "1. Palette", fontsize=10, fontweight="bold", color=INK)
    for i, (n, c) in enumerate([("Blue: main", BLUE), ("Orange: to watch", ORANGE), ("Aqua: favorable", AQUA), ("Violet: secondary", VIOLET), ("Red: unfavorable", RED), ("Gray: context", GRAY)]):
        ax.add_patch(Rectangle((0.3 + i * 1.85, 4.55), 1.75, 0.55, fc=c, ec="none")); ax.text(0.3 + i * 1.85, 4.4, n, fontsize=8, color=INK2, va="top")
    ax.text(0.3, 3.85, "2. Typography", fontsize=10, fontweight="bold", color=INK)
    for i, (t, fs) in enumerate([("Page title: 20 pt bold", 14), ("Chart title: 14 pt bold, states the conclusion", 11), ("Text and labels: 11 pt", 9), ("Source and notes: 9 pt, gray", 7.5)]):
        ax.text(0.3, 3.55 - i * 0.3, t, fontsize=fs, color=INK if i < 3 else INK2, va="center", fontweight="bold" if i < 2 else "normal")
    ax.text(6.0, 3.85, "3. Grid and spacing", fontsize=10, fontweight="bold", color=INK)
    for i in range(4):
        ax.add_patch(Rectangle((6.0 + i * 1.3, 2.75), 1.2, 0.85, fc="#e8f0fb", ec=BLUE, lw=0.8))
    ax.text(6.0, 2.55, "16 px margin · 12 px gutter · four columns · never more than six visuals per page", fontsize=8, color=INK2, va="top")
    ax.text(0.3, 2.15, "4. Components", fontsize=10, fontweight="bold", color=INK)
    ax.add_patch(FancyBboxPatch((0.3, 0.7), 2.4, 1.2, boxstyle="round,pad=0.02,rounding_size=0.1", fc="white", ec=AXIS)); ax.text(0.45, 1.65, "Revenue with tax, 2025", fontsize=8, color=INK2); ax.text(0.45, 1.2, "$1,325 thousand", fontsize=14, fontweight="bold", color=INK); ax.text(0.45, 0.85, "▲ +11.4% on 2024", fontsize=8.5, color=AQUA_DARK)
    ax.add_patch(FancyBboxPatch((3.0, 0.7), 3.2, 1.2, boxstyle="round,pad=0.02,rounding_size=0.1", fc="white", ec=AXIS)); ax.text(3.15, 1.65, "Chart card", fontsize=8, color=INK2)
    xs = np.linspace(3.2, 6.0, 12); ys = 0.95 + 0.5 * np.array([0.2, 0.1, 0.3, 0.4, 0.5, 0.5, 0.55, 0.3, 0.6, 0.7, 0.9, 1.0]) * 0.8
    ax.plot(xs, ys, color=BLUE, lw=2)
    ax.text(6.5, 1.8, "5. Conventions", fontsize=10, fontweight="bold", color=INK)
    for i, t in enumerate(["One title = one conclusion", "Always: period, unit, source", "Variances: green = favorable, red = unfavorable", "…and never color alone: add ▲ ▼ or a word", "Names: \"revenue before tax\" or \"with tax\", never \"revenue\" alone", "Numbers: comma for thousands, decimal point"]):
        ax.text(6.5, 1.5 - i * 0.24, "• " + t, fontsize=8, color=INK2, va="center")
    save(fig, "ch01-design-system.png")


# ------------------------------------------------------------------------------------------------------------------ 1.4 misleading charts
def fig_truncated_axis():
    x = load()["x"]
    t = x.groupby("year")["amount"].sum() / 1000
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.7))
    for a, truncated in zip(axs, (True, False)):
        a.bar(t.index.astype(str), t.values, color=[GRAY, GRAY, BLUE]); a.grid(False)
        for i, v in enumerate(t.values):
            a.text(i, v + (5 if truncated else 25), "$" + num(v) + " thousand", ha="center", fontsize=9, color=INK)
        a.set_yticks([])
        for sp in ("left",):
            a.spines[sp].set_visible(False)
    rv = (t.iloc[-1] - 1100) / (t.iloc[0] - 1100)
    axs[0].set_ylim(1100, 1350); axs[0].set_title(f"Axis cut at $1,100 thousand: 2025 looks {num(rv, 1)} times as tall as 2023", loc="left", fontsize=9.5, color=RED_DARK)
    axs[1].set_ylim(0, 1500); axs[1].set_title(f"Axis at zero: +{num((t.iloc[-1] / t.iloc[0] - 1) * 100)}% in two years, not +{num((rv - 1) * 100)}%", loc="left", fontsize=9.5, color=AQUA_DARK)
    fig.tight_layout()
    save(fig, "ch01-truncated-axis.png")
    return t


def fig_scales():
    p = monthly_revenue(2025, "channel") / 1000
    fig, axs = plt.subplots(2, 2, figsize=(10.5, 5.2), sharex=True)
    for k, c in enumerate(["Shop", "Social"]):
        a = axs[0, k]; a.plot(p.index, p[c], color=[BLUE, AQUA][k]); a.set_title(c + ": each chart has its own axis", loc="left", fontsize=9.5); a.set_ylabel("$ thousand")
        b = axs[1, k]; b.plot(p.index, p[c], color=[BLUE, AQUA][k]); b.set_ylim(0, 85); b.set_title(c + ": same axis (0 to 85)", loc="left", fontsize=9.5); b.set_ylabel("$ thousand")
    for a in axs[1]:
        a.set_xticks(range(1, 13)); a.set_xticklabels([m[:1].upper() for m in MONTHS])
    fig.tight_layout()
    save(fig, "ch01-scales.png")
    return p


def fig_dual_axis():
    c = load()
    m = c["j"].assign(month=c["j"]["date"].dt.to_period("M")).groupby("month").agg(ads=("ad_spend", "sum"), orders=("order_count", "sum"))
    m = m[m.index.year == 2025]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    a = axs[0]; a2 = a.twinx()
    a.plot(range(12), m["ads"] / 1000, color=BLUE); a2.plot(range(12), m["orders"], color=ORANGE); a2.grid(False)
    a.set_ylim(0, 14); a2.set_ylim(0, 2000); a.set_xticks(range(12)); a.set_xticklabels([k[:1].upper() for k in MONTHS])
    a2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
    a.set_ylabel("ad spend ($ thousand)", color=BLUE_DARK); a2.set_ylabel("orders", color=ORANGE_DARK); a.set_title("Dual axis: two scales chosen so that the lines match", loc="left", fontsize=9.5, color=RED_DARK)
    b = axs[1]
    b.scatter(m["ads"] / 1000, m["orders"], color=BLUE); b.set_xlabel("ad spend of the month ($ thousand)"); b.set_ylabel("orders of the month")
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
    r = np.corrcoef(m["ads"], m["orders"])[0, 1]
    b.set_title("A scatter plot: the relationship shows, and can be computed", loc="left", fontsize=9.5, color=AQUA_DARK)
    fig.tight_layout()
    save(fig, "ch01-dual-axis.png")
    return r


def fig_cherry_picking():
    m = monthly_revenue(2025) / 1000
    x = load()["x"]
    tot = x.groupby(["year", "month"])["amount"].sum() / 1000
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.7))
    a = axs[0]; sel = m.loc[[10, 11, 12]]
    a.plot(sel.index, sel.values, color=BLUE, marker="o"); a.set_xticks([10, 11, 12]); a.set_xticklabels(["Oct.", "Nov.", "Dec."]); a.set_title(f"\"Sales have grown by {num((m.loc[12] / m.loc[10] - 1) * 100)}% in three months\"", loc="left", fontsize=9.5, color=RED_DARK)
    a.set_ylabel("$ thousand")
    b = axs[1]
    for yr, c in zip([2023, 2024, 2025], [GRAY, MUTED, BLUE]):
        s = tot.loc[yr]; b.plot(s.index, s.values, color=c, label=str(yr), lw=2.2 if yr == 2025 else 1.5)
    b.axvspan(9.5, 12.5, color=ORANGE, alpha=0.1); b.legend(fontsize=8, ncol=3, loc="upper left"); b.set_xticks(range(1, 13)); b.set_xticklabels([k[:1].upper() for k in MONTHS])
    b.set_title("Three full years: a season, at the end of every year", loc="left", fontsize=9.5, color=AQUA_DARK)
    fig.tight_layout()
    save(fig, "ch01-cherry-picking.png")
    return m


def fig_sample_sizes():
    """return rate by product on the Social channel: without the counts, small samples dominate the ranking"""
    c = load()
    x = c["x"][c["x"]["channel"] == "Social"]
    lin = x[["line_id", "product_id"]].merge(c["ret"][["line_id"]].assign(r=1), on="line_id", how="left").fillna({"r": 0})
    g = lin.groupby("product_id").agg(n=("line_id", "size"), r=("r", "sum"))
    g["rate"] = g["r"] / g["n"] * 100
    small = g[g["n"] >= 5].sort_values("rate", ascending=False).head(6)
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    a = axs[0]; a.barh([f"product {i}" for i in small.index][::-1], small["rate"].values[::-1], color=RED); a.grid(False); a.set_xticks([])
    for i, v in enumerate(small["rate"].values[::-1]):
        a.text(v + 0.3, i, num(v, 0) + "%", va="center", fontsize=8.5)
    a.set_title("\"The most returned products\": without the counts", loc="left", fontsize=9.5, color=RED_DARK); a.set_xlim(0, small["rate"].max() * 1.2)
    b = axs[1]
    b.scatter(g["n"], g["rate"], s=14, color=BLUE, alpha=0.7)
    avg = g["r"].sum() / g["n"].sum() * 100
    n = np.linspace(max(g["n"].min(), 3), g["n"].max(), 200)
    se = np.sqrt(avg / 100 * (1 - avg / 100) / n) * 100
    b.plot(n, avg + 1.96 * se, color=MUTED, lw=1, ls="--"); b.plot(n, np.maximum(avg - 1.96 * se, 0), color=MUTED, lw=1, ls="--"); b.axhline(avg, color=INK2, lw=0.8)
    b.set_xlabel("lines sold through Social"); b.set_ylabel("return rate (%)"); b.set_title("With the counts: small samples spread the rates out", loc="left", fontsize=9.5, color=AQUA_DARK)
    fig.tight_layout()
    save(fig, "ch01-sample-sizes.png")
    return small, avg, g


def fig_simpson():
    c = load()
    j = c["j"].copy(); j["month"] = j["date"].dt.month
    overall = j.groupby("promo_active")["revenue"].mean()
    mm = j[j["month"].isin([1, 6, 7, 11])].groupby(["month", "promo_active"])["revenue"].mean().unstack()
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1, 1.5]})
    a = axs[0]; a.bar(["Days without\npromotion", "Promotion\ndays"], overall.values, color=[GRAY, BLUE]); a.grid(False); a.set_yticks([])
    for i, v in enumerate(overall.values):
        a.text(i, v + 60, "$" + num(v), ha="center", fontsize=9)
    a.set_ylim(0, 4000); a.set_title("On average: promotions \"bring in less\"", loc="left", fontsize=9.5, color=RED_DARK)
    b = axs[1]; w = 0.35; ix = np.arange(len(mm))
    b.bar(ix - w / 2, mm[0], w, color=GRAY, label="without promotion"); b.bar(ix + w / 2, mm[1], w, color=BLUE, label="promotion")
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
    b.set_xticks(ix); b.set_xticklabels([MONTHS[m - 1] for m in mm.index]); b.legend(fontsize=8); b.set_ylabel("average revenue per day ($)")
    b.set_title("Month by month: promotions bring in more, every time", loc="left", fontsize=9.5, color=AQUA_DARK)
    fig.tight_layout()
    save(fig, "ch01-simpson.png")
    return overall, mm


def fig_log():
    c = load()
    p = c["x"][c["x"]["year"] == 2025].groupby("product_id")["amount"].sum().sort_values(ascending=False).values / 1000
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.7))
    a = axs[0]; a.bar(range(len(p)), p, color=BLUE, width=1.0); a.set_title("Linear scale: a few products dominate", loc="left", fontsize=9.5, color=AQUA_DARK)
    a.set_ylabel("product's 2025 revenue ($ thousand)"); a.set_xlabel("products, from best to worst seller")
    b = axs[1]; b.bar(range(len(p)), p, color=BLUE, width=1.0); b.set_yscale("log"); b.set_title("Log scale, not flagged: everything looks close", loc="left", fontsize=9.5, color=RED_DARK)
    b.set_ylabel("product's 2025 revenue ($ thousand)"); b.set_xlabel("products, from best to worst seller")
    fig.tight_layout()
    save(fig, "ch01-log.png")
    return p


def fig_radius_area():
    v = np.array([1, 2, 3])
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for a, mode in zip(axs, ("radius", "area")):
        a.set_xlim(0, 9.4); a.set_ylim(-0.3, 3.0); a.set_aspect("equal"); a.axis("off")
        for i, val in enumerate(v):
            r = val * 0.42 if mode == "radius" else 0.42 * np.sqrt(val) * 1.45
            a.add_patch(Circle((1.4 + i * 3.1, 1.6), r, fc=BLUE if mode == "area" else RED, ec="white")); a.text(1.4 + i * 3.1, -0.2, f"value {val}", ha="center", fontsize=9, color=INK2)
        a.set_title("Radius proportional to the value: 3 looks 9 times as big as 1" if mode == "radius" else "Area proportional to the value: 3 looks 3 times as big as 1", loc="left", fontsize=9, color=RED_DARK if mode == "radius" else AQUA_DARK)
    fig.tight_layout()
    save(fig, "ch01-radius-area.png")


def fig_suggested_correlation():
    c = load()
    j = c["j"].copy()
    m = j.assign(month=j["date"].dt.to_period("M")).groupby("month").agg(ads=("ad_spend", "sum"), orders=("order_count", "sum"), temp=("avg_temp", "mean")).reset_index()
    m["year"] = m["month"].dt.year; m["month_n"] = m["month"].dt.month
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    a = axs[0]; a.scatter(m["ads"] / 1000, m["orders"], color=BLUE, s=26)
    r = np.corrcoef(m["ads"], m["orders"])[0, 1]
    a.set_title(f"Ad spend and orders (36 months): correlation {num(r, 2)}", loc="left", fontsize=9.5, color=RED_DARK); a.set_xlabel("ad spend of the month ($ thousand)"); a.set_ylabel("orders of the month")
    b = axs[1]
    for k in range(1, 13):
        s = m[m["month_n"] == k]
        b.scatter(s["ads"] / 1000, s["orders"], s=20, color=ORANGE if k in (11, 12) else (BLUE if k in (3, 4, 5) else GRAY))
    for ax in axs:
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
    b.set_title("Same points, colored by season: the season drives both", loc="left", fontsize=9.5, color=AQUA_DARK); b.set_xlabel("ad spend of the month ($ thousand)")
    b.text(11.3, 1500, "Nov.-Dec.", fontsize=8.5, color=ORANGE_DARK, ha="right"); b.text(8.1, 930, "Mar.-May", fontsize=8.5, color=BLUE_DARK); b.text(4.4, 1130, "other months", fontsize=8.5, color=INK2)
    fig.tight_layout()
    save(fig, "ch01-correlation.png")
    return r


def fig_annotation():
    """daily revenue for March-May 2025 (series with incidents): without, then with annotations of what we know about the dips"""
    j = pd.read_csv(f"{D}/daily_incidents.csv", parse_dates=["date"])
    w = j[(j["date"] >= "2025-03-01") & (j["date"] <= "2025-05-15")].set_index("date")["revenue"] / 1000
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.7), sharey=True)
    for a in axs:
        a.plot(w.index, w.values, color=BLUE, lw=1.6)
        a.set_ylim(0, w.max() * 1.3); a.set_xticks(pd.to_datetime(["2025-03-01", "2025-04-01", "2025-05-01"])); a.set_xticklabels(["March 1", "April 1", "May 1"])
    axs[0].set_ylabel("daily revenue ($ thousand)"); axs[0].set_title("Without annotation: unexplained dips", loc="left", fontsize=9.5, color=RED_DARK)
    a = axs[1]
    a.set_title("With annotation: the two known incidents are explained", loc="left", fontsize=9.5, color=AQUA_DARK)
    for d0, d1, txt in (("2025-03-12", "2025-03-14", "Website outage\n(3 days)"), ("2025-04-28", "2025-04-29", "Exceptional closure\n(2 days)")):
        a.axvspan(pd.Timestamp(d0) - pd.Timedelta(hours=12), pd.Timestamp(d1) + pd.Timedelta(hours=12), color=ORANGE, alpha=0.18)
        a.text(pd.Timestamp(d0) + (pd.Timestamp(d1) - pd.Timestamp(d0)) / 2, w.max() * 1.27, txt, ha="center", va="top", fontsize=8.5, color=INK2)
    fig.tight_layout()
    save(fig, "ch01-annotation.png")
    sel = w.loc["2025-03-12":"2025-03-14"].mean(), w.loc["2025-04-28":"2025-04-29"].mean(), w.drop(pd.to_datetime(["2025-03-12", "2025-03-13", "2025-03-14", "2025-04-28", "2025-04-29"])).median()
    return sel


@functools.lru_cache(maxsize=1)
def facts():
    """all the numbers quoted in the prose of the chapter (computed here, checked by asserts in the text)"""
    c = load()
    x = c["x"]
    F = {}
    t = x.groupby("year")["amount"].sum() / 1000
    F["t"] = t
    F["cat"] = category_revenue() / 1000
    F["share_cat"] = F["cat"] / F["cat"].sum() * 100
    m = monthly_revenue(2025) / 1000
    F["m"] = m
    F["channel_dec"] = (monthly_revenue(2025, "channel") / 1000).loc[12]
    F["channel_year"] = (monthly_revenue(2025, "channel") / 1000).sum()
    F["conv"] = source_conversion()
    v = city_revenue().sort_values(ascending=False)
    F["cities"] = v / v.sum() * 100
    F["other_cities"] = v.iloc[8:].sum() / v.sum() * 100
    orders = x[x["year"] == 2025].drop_duplicates("order_id")
    orders = orders.assign(day=orders["order_date"].dt.dayofweek)
    F["week"] = orders.groupby(["day", "month"]).size().unstack(fill_value=0)
    inc = c["inc"]
    F["inc"] = inc[inc["month"].str[:4] == "2025"].sum(numeric_only=True) / 1000
    j = c["j"].copy(); j["month"] = j["date"].dt.to_period("M")
    mo = j.groupby("month").agg(ads=("ad_spend", "sum"), orders=("order_count", "sum")).reset_index()
    mo["mn"] = mo["month"].dt.month
    F["r_all"] = np.corrcoef(mo["ads"], mo["orders"])[0, 1]
    rest = mo[~mo["mn"].isin([11, 12])]
    F["r_rest"] = np.corrcoef(rest["ads"], rest["orders"])[0, 1]
    F["ads_nd"], F["ads_rest"] = mo[mo["mn"].isin([11, 12])]["ads"].mean(), rest["ads"].mean()
    F["orders_nd"], F["orders_rest"] = mo[mo["mn"].isin([11, 12])]["orders"].mean(), rest["orders"].mean()
    F["oct_dec"] = {yr: (monthly_revenue(yr) / 1000).loc[[10, 12]].values for yr in (2023, 2024, 2025)}
    jj = c["j"].copy(); jj["month"] = jj["date"].dt.month
    F["promo_overall"] = jj.groupby("promo_active")["revenue"].mean()
    F["promo_month"] = jj[jj["month"].isin([1, 6, 7, 11])].groupby(["month", "promo_active"])["revenue"].mean().unstack()
    F["products"] = np.sort(x[x["year"] == 2025].groupby("product_id")["amount"].sum().values)[::-1] / 1000
    ret = c["ret"]
    xs = x[x["channel"] == "Social"]
    lin = xs[["line_id", "product_id"]].merge(ret[["line_id"]].assign(r=1), on="line_id", how="left").fillna({"r": 0})
    g = lin.groupby("product_id").agg(n=("line_id", "size"), r=("r", "sum"))
    g["rate"] = g["r"] / g["n"] * 100
    F["ret_g"] = g
    F["ret_avg"] = g["r"].sum() / g["n"].sum() * 100
    ji = pd.read_csv(f"{D}/daily_incidents.csv", parse_dates=["date"]).set_index("date")["revenue"] / 1000
    w = ji.loc["2025-03-01":"2025-05-15"]
    F["outage"] = w.loc["2025-03-12":"2025-03-14"].mean()
    F["closure"] = w.loc["2025-04-28":"2025-04-29"].mean()
    F["normal"] = w.drop(pd.to_datetime(["2025-03-12", "2025-03-13", "2025-03-14", "2025-04-28", "2025-04-29"])).median()
    F["april_22"] = w.loc["2025-04-22"]
    return F
