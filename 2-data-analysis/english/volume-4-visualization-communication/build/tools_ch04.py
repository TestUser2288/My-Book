"""Chapter 4 (series 2, Volume IV): storytelling and report writing.
Functions shared by the book and the workbook: loading the shop's data, the promotion analysis (the one from Volume III, redone here so that it can be told),
the figures of the story (all drawn with matplotlib, in the book's style), the automated weekly report and its checks, readability measures."""
import os
import re
import sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import style as S  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch  # noqa: E402

SALES_TAX = 0.20
# darker shades of the palette, for small colored text and for fills behind white text (contrast of at least 4.5 to 1)
GREEN_D, ORANGE_D, RED_D, GRAY_D = "#0b7a53", "#b4431a", "#c0302f", "#63615c"


def fmt(x, digits=1, sign=False):
    """a number the American way: comma for thousands, period for decimals, a true minus sign"""
    s = f"{x:+,.{digits}f}" if sign else f"{x:,.{digits}f}"
    return s.replace("-", "−")


def usd(x, digits=0, sign=False):
    """an amount in dollars: the sign, then the dollar sign, then the number (−$17,884)"""
    s = fmt(x, digits, sign)
    return s[0] + "$" + s[1:] if s[0] in "+−" else "$" + s


# ----------------------------------------------------------------------------------------------- data
def load(D):
    j = pd.read_csv(os.path.join(D, "daily_activity.csv"), parse_dates=["date"])
    orders = pd.read_csv(os.path.join(D, "orders.csv"), parse_dates=["order_date"])
    lines = pd.read_csv(os.path.join(D, "order_lines.csv"))
    products = pd.read_csv(os.path.join(D, "products.csv"))
    deliveries = pd.read_csv(os.path.join(D, "deliveries.csv"), parse_dates=["order_date", "delivery_date"])
    x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id").merge(products[["product_id", "purchase_cost", "category"]], on="product_id")
    x["margin"] = x["amount"] / (1 + SALES_TAX) - x["quantity"] * x["purchase_cost"]
    margin_d = x.groupby("order_date")["margin"].sum().rename("margin").reset_index().rename(columns={"order_date": "date"})
    j = j.merge(margin_d, on="date")
    j["month"], j["year"], j["t"] = j["date"].dt.month, j["date"].dt.year, np.arange(len(j)) / 365.25
    j["ads7"] = j["ad_spend"].rolling(7, min_periods=1).sum() / 1000
    j["rain"] = (j["rain_mm"] > 1).astype(int)
    return {"days": j, "orders": orders, "lines": x, "deliveries": deliveries}


def promo_analysis(d):
    """the analysis of Volume III (chapter 3 and project): effect of the promotion on orders, margin counterfactual, tipping point"""
    j = d["days"]
    mod = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday) + t + rain + ads7", data=j).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    b, ci = mod.params["promo_active"], mod.conf_int().loc["promo_active"]
    e, e_low, e_high = np.exp(b) - 1, np.exp(ci[0]) - 1, np.exp(ci[1]) - 1
    pr, reg = j[j["promo_active"] == 1], j[j["promo_active"] == 0]
    mo_reg, mo_promo = reg["margin"].sum() / reg["order_count"].sum(), pr["margin"].sum() / pr["order_count"].sum()
    inc = lambda ee: pr["margin"].sum() - pr["order_count"].sum() / (1 + ee) * mo_reg
    extra_ads = pr["ad_spend"].sum() - len(pr) * reg["ad_spend"].mean()
    raw = j.groupby("promo_active")[["order_count", "revenue"]].mean()
    return dict(e=e, e_low=e_low, e_high=e_high, mo_reg=mo_reg, mo_promo=mo_promo, actual_margin=pr["margin"].sum(), days=len(pr), inc=inc(e), inc_if_high=inc(e_high), inc_if_low=inc(e_low),
                extra_ads=extra_ads, inc_ads=inc(e) - extra_ads, tipping=pr["order_count"].sum() * mo_reg / pr["margin"].sum() - 1, n_orders=pr["order_count"].sum(),
                raw_orders=raw.loc[1, "order_count"] / raw.loc[0, "order_count"] - 1, raw_revenue=raw.loc[1, "revenue"] / raw.loc[0, "revenue"] - 1, increment=inc)


# ----------------------------------------------------------------------------------------------- figures of the story
def _fig_title(ax, title, sub=None):
    ax.set_title(title, loc="left", fontsize=11.5, color=S.INK)
    if sub:
        ax.text(0, 1.015, sub, transform=ax.transAxes, fontsize=8.5, color=S.MUTED, va="bottom")


def fig_titles(d):
    """the same chart with two titles: one that describes, one that concludes"""
    S.setup()
    j = d["days"]
    m = j[j["year"] == 2025].groupby("month")["revenue"].sum() / 1000
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    share = (m.loc[11] + m.loc[12]) / m.sum() * 100
    for ax, title in zip(axes, ["Revenue by month in 2025", f"November and December bring in {share:.0f}% of the year's revenue"]):
        ax.bar(m.index, m.values, color=[S.ORANGE if k >= 11 else "#b9cdea" for k in m.index])
        ax.set_xticks(range(1, 13)); ax.set_xticklabels(list("JFMAMJJASOND"))
        ax.set_title(title, loc="left", fontsize=10, color=S.INK, wrap=True)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("revenue ($ thousand)")
    box = dict(fc=S.SURFACE, ec="none", pad=2)
    axes[0].text(0.02, 0.9, "before: it describes", transform=axes[0].transAxes, color=RED_D, fontsize=9, bbox=box)
    axes[1].text(0.02, 0.9, "after: it concludes", transform=axes[1].transAxes, color=GREEN_D, fontsize=9, bbox=box)
    fig.tight_layout()
    S.save(fig, "ch04-titles.png")


def fig_arc():
    S.setup()
    fig, ax = plt.subplots(figsize=(9, 3.2)); ax.axis("off")
    x = np.linspace(0, 1, 200)
    y = 0.15 + 0.7 * np.exp(-((x - 0.55) ** 2) / 0.03) + 0.1 * x
    ax.plot(x, y, color=S.BLUE, lw=3)
    for xx, lab, c in [(0.07, "1. Context\nwhat we know", S.MUTED), (0.35, "2. Tension\nthe awkward question", S.ORANGE), (0.6, "3. Evidence\nthe numbers that settle it", S.BLUE), (0.92, "4. Resolution\nwhat we do", S.AQUA)]:
        ax.scatter([xx], [np.interp(xx, x, y)], s=120, color=c, zorder=3)
        if xx == 0.6:
            ax.text(xx + 0.04, np.interp(xx, x, y) + 0.03, lab, ha="left", fontsize=9, color=S.INK)
        elif xx == 0.35:                                        # to the right and below: the curve goes up, so the text does not touch it
            ax.text(xx + 0.035, np.interp(xx, x, y) - 0.2, lab, ha="left", fontsize=9, color=S.INK)
        else:
            ax.text(xx, np.interp(xx, x, y) - 0.2, lab, ha="center", fontsize=9, color=S.INK)
    ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.1, 1.2)
    ax.text(0.5, 1.12, "The arc of a data story: from what we know to what we do", ha="center", fontsize=11, color=S.INK)
    S.save(fig, "ch04-arc.png")


def fig_pyramid():
    S.setup()
    fig, ax = plt.subplots(figsize=(8.5, 3.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    ax.add_patch(plt.Polygon([[5, 5.7], [3.4, 3.6], [6.6, 3.6]], color=S.BLUE, alpha=0.9))
    ax.text(5, 4.15, "Answer", ha="center", color="white", fontsize=10, weight="bold")
    ax.add_patch(Rectangle((1.7, 2.1), 6.6, 1.35, color="#86b6ef", alpha=0.9))
    ax.text(5, 2.78, "Three key arguments", ha="center", fontsize=10, color=S.INK)
    ax.add_patch(Rectangle((0.2, 0.3), 9.6, 1.6, color="#cde2fb"))
    ax.text(5, 1.1, "Evidence: numbers, figures, method, limitations", ha="center", fontsize=10, color=S.INK)
    ax.annotate("read from top to bottom:\nthe answer first", xy=(8.8, 3.6), xytext=(7.7, 5.0), fontsize=8.5, color=S.INK2, arrowprops=dict(arrowstyle="->", color=S.MUTED))
    S.save(fig, "ch04-pyramid.png")


def _fig_effects(d, a):
    S.setup()
    fig, ax = plt.subplots(figsize=(8.2, 2.9))
    vals = [a["raw_orders"] * 100, a["e"] * 100]
    ax.barh([1, 0], vals, color=["#b9cdea", S.BLUE], height=0.5)
    ax.errorbar([a["e"] * 100], [0], xerr=[[a["e"] * 100 - a["e_low"] * 100], [a["e_high"] * 100 - a["e"] * 100]], color=S.INK, capsize=4, lw=1.4)
    ax.axvline(18, color=S.ORANGE, ls="--", lw=1.2); ax.text(18.5, 0.5, "built-in truth: +18%", color=ORANGE_D, fontsize=8, va="center", ha="left")
    ax.set_yticks([1, 0]); ax.set_yticklabels(["Raw\ncomparison", "With\ncontrols"])
    for v, y, col in zip(vals, [1, 0], [S.INK, "white"]):
        ax.text(v / 2, y, f"{v:+.1f}%", ha="center", va="center", color=col, fontsize=10, weight="bold")
    ax.set_xlim(0, 30); ax.set_xlabel("extra orders on promotion days (%)"); ax.grid(axis="y", visible=False)
    ax.set_title("Promotions add about 19% more orders, over twice what the raw comparison shows", loc="left", fontsize=10, color=S.INK)
    S.save(fig, "ch04-story-2-effect.png")


def _fig_margin(a):
    S.setup()
    N, mo = a["n_orders"], a["mo_reg"]
    without = N / (1 + a["e"]) * mo
    gain = (N - N / (1 + a["e"])) * mo
    discounts = a["actual_margin"] - without - gain
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    steps = [("Margin without\npromotions", without), ("Extra\norders", gain), ("Discounts on\nall orders", discounts), ("Actual\nmargin", a["actual_margin"])]
    base = 0
    for i, (lab, v) in enumerate(steps):
        if i in (0, 3):
            ax.bar(i, v / 1000, color=S.BLUE); ax.text(i, v / 1000 + 2, usd(v / 1000) + " thousand", ha="center", fontsize=9)
            base = v
        else:
            ax.bar(i, v / 1000, bottom=base / 1000, color=S.AQUA if v > 0 else S.RED)
            ax.text(i, (base + max(v, 0)) / 1000 + 2, usd(v / 1000, 0, True) + " thousand", ha="center", fontsize=9)
            base += v
    ax.set_xticks(range(4)); ax.set_xticklabels([e[0] for e in steps], fontsize=8.5); ax.set_ylabel("gross margin on promotion\ndays ($ thousand)")
    ax.set_ylim(0, 185); ax.grid(axis="x", visible=False)
    ax.set_title("Promotions sell more but earn less: the discounts eat up the gain in volume", loc="left", fontsize=10, color=S.INK)
    S.save(fig, "ch04-story-3-margin.png")
    return dict(without=without, gain=gain, discounts=discounts)


def _fig_tipping(a):
    S.setup()
    e = np.linspace(0, 0.5, 100)
    fig, ax = plt.subplots(figsize=(8.2, 3.2))
    ax.plot(e * 100, [a["increment"](v) / 1000 for v in e], color=S.BLUE)
    ax.axhline(0, color=S.INK2, lw=0.8)
    ax.axvspan(a["e_low"] * 100, a["e_high"] * 100, color=S.BLUE, alpha=0.15)
    ax.text((a["e_low"] + a["e_high"]) * 50, 13, "confidence interval\nof the effect", ha="center", fontsize=8, color=S.BLUE, va="top")
    ax.scatter([a["e"] * 100], [a["inc"] / 1000], color=S.BLUE, zorder=3)
    ax.scatter([a["tipping"] * 100], [0], color=S.ORANGE, zorder=3)
    ax.annotate(f"estimated effect: {a['e'] * 100:+.0f}%\nmargin increment: {usd(a['inc'] / 1000)} thousand", (a["e"] * 100, a["inc"] / 1000), xytext=(a["e"] * 100 + 7.5, a["inc"] / 1000 - 12),
                arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.8), fontsize=8.5)
    ax.annotate(f"tipping point: +{a['tipping'] * 100:.0f}%", (a["tipping"] * 100, 0), xytext=(a["tipping"] * 100 + 1.5, -9), fontsize=8.5, color=ORANGE_D)
    ax.set_xlabel("effect of the promotion on orders (%)"); ax.set_ylabel("margin increment ($ thousand)")
    ax.set_title("It would take over 35% more orders not to lose margin", loc="left", fontsize=10, color=S.INK)
    S.save(fig, "ch04-story-4-tipping.png")


def _fig_raw(d):
    S.setup()
    j = d["days"]
    fig, ax = plt.subplots(figsize=(8.2, 2.9))
    g = j.groupby("promo_active")[["order_count"]].mean()
    ax.bar([0, 1], [g.loc[0, "order_count"], g.loc[1, "order_count"]], color=["#b9cdea", S.ORANGE], width=0.5)
    for k, v in enumerate(g["order_count"]):
        ax.text(k, v + 0.5, f"{v:.1f}", ha="center", fontsize=10)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["ordinary days", "promotion days"]); ax.set_ylabel("orders per day"); ax.set_ylim(0, 45); ax.grid(axis="x", visible=False)
    ax.set_title("Promotion days bring in slightly more orders (but this number is misleading)", loc="left", fontsize=10, color=S.INK)
    S.save(fig, "ch04-story-1-raw.png")


def fig_story(d, a):
    _fig_raw(d); _fig_effects(d, a); waterfall = _fig_margin(a); _fig_tipping(a)
    return waterfall


def fig_storyboard():
    S.setup()
    fig, axes = plt.subplots(1, 5, figsize=(11, 2.6))
    titles = ["1. Context", "2. The number\nthat misleads", "3. The real effect", "4. The cost", "5. What to do?"]
    bodies = ["Three promotions\na year, 153 days,\nsales go up", "+8% orders in the\nraw comparison,\nrevenue flat", "+19% orders on\ncomparable days", "Margin down by\n\\$18 thousand:\ndiscounts on\nall orders", "Cut the discount,\ntarget it, test the\nnext edition"]
    cols = [GRAY_D, ORANGE_D, S.BLUE, RED_D, GREEN_D]
    for ax, t, c, col in zip(axes, titles, bodies, cols):
        ax.axis("off"); ax.add_patch(FancyBboxPatch((0.03, 0.05), 0.94, 0.9, boxstyle="round,pad=0.01,rounding_size=0.04", fc="white", ec=col, lw=2, transform=ax.transAxes))
        ax.text(0.5, 0.8, t, ha="center", va="center", fontsize=9.5, color=col, weight="bold", transform=ax.transAxes)
        ax.text(0.5, 0.38, c, ha="center", va="center", fontsize=8.5, color=S.INK, transform=ax.transAxes)
    fig.suptitle("The storyboard: five pages, one message each, the recommendation at the end... and in the summary", fontsize=10, color=S.INK, y=1.02)
    S.save(fig, "ch04-storyboard.png")


def fig_cherry(d):
    import matplotlib.dates as mdates
    S.setup()
    j = d["days"].set_index("date")["order_count"].resample("W-SUN").sum().iloc[1:-1]       # complete weeks only (Monday to Sunday)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True)
    s = j["2024-10-01":"2024-12-22"]                          # the convenient window: it stops before the January drop
    axes[0].plot(s.index, s.values, color=S.RED); axes[0].set_title('"Our orders are skyrocketing!"\n(October to December 2024)', loc="left", fontsize=9.5, color=S.INK)
    axes[1].plot(j.index, j.values, color=S.BLUE); axes[1].axvspan(s.index[0], s.index[-1], color=S.RED, alpha=0.12)
    axes[1].set_title("The same series over three years:\nthe rise is the holiday season", loc="left", fontsize=9.5, color=S.INK)
    axes[0].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y")); axes[0].xaxis.set_major_locator(mdates.MonthLocator())
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%Y")); axes[1].xaxis.set_major_locator(mdates.YearLocator())
    axes[0].set_ylabel("orders per week"); axes[0].set_ylim(0, 480)
    fig.tight_layout(); S.save(fig, "ch04-cherry.png")


def fig_structure():
    S.setup()
    fig, ax = plt.subplots(figsize=(9, 3.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
    blocks = [("Summary", "the answer and the recommendation", 1.0, GREEN_D), ("Question", "what we wanted to know, and why", 0.9, S.BLUE), ("Data", "where from, when, what, limitations", 0.9, S.BLUE),
              ("Method", "in a few lines", 0.9, S.BLUE), ("Results", "figures and tables, one message each", 1.2, S.BLUE), ("Limitations", "what the analysis does not say", 0.9, ORANGE_D),
              ("Recommendations", "action, owner, date, indicator", 1.0, GREEN_D), ("Appendices", "details, code, data", 0.7, GRAY_D)]
    y = 4.7
    for t, c, h, col in blocks:
        ax.add_patch(Rectangle((0.2, y - h * 0.5), 2.2, h * 0.5, color=col)); ax.text(1.3, y - h * 0.25, t, ha="center", va="center", color="white", fontsize=9.5, weight="bold")
        ax.text(2.6, y - h * 0.25, c, va="center", fontsize=9, color=S.INK)
        y -= h * 0.5 + 0.08
    ax.text(7.2, 4.2, "What a busy\ndecision maker reads:", fontsize=9, color=S.INK2); ax.text(7.2, 3.55, "summary + recommendations\n(one page)", fontsize=9, color=GREEN_D)
    ax.text(7.2, 2.2, "What a colleague redoing\nthe work reads:", fontsize=9, color=S.INK2); ax.text(7.2, 1.55, "data + method\n+ appendices", fontsize=9, color=S.BLUE)
    S.save(fig, "ch04-structure.png")


def fig_one_pager(a):
    S.setup()
    fig = plt.figure(figsize=(6.2, 8.2)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 13)
    ax.add_patch(Rectangle((0.2, 0.2), 9.6, 12.6, fc="white", ec=S.AXIS, lw=1.2))
    ax.text(0.7, 12.2, "Promotions: selling more, earning less", fontsize=13, weight="bold", color=S.INK)
    ax.text(0.7, 11.7, "Note to the owner: decision requested by November 15", fontsize=8.5, color=S.MUTED)
    ax.add_patch(Rectangle((0.7, 10.0), 8.6, 1.35, fc="#e8f6f0", ec="none"))
    ax.text(0.9, 11.15, "Recommendation: do not repeat the promotion as it is.", fontsize=9.3, weight="bold", color=GREEN_D, va="top")
    ax.text(0.9, 10.7, "Cut the discount, limit it to high-margin products,\nand test the winter edition on some of the days.", fontsize=8.3, color=S.INK, va="top")
    ax.text(0.7, 9.6, "Three numbers to remember", fontsize=10, weight="bold", color=S.INK)
    bullets = [f"+{a['e'] * 100:.0f}% orders on comparable days (interval: {a['e_low'] * 100:.0f}% to {a['e_high'] * 100:.0f}%)",
               f"margin per order: \\${fmt(a['mo_reg'], 0)} without a promotion, \\${fmt(a['mo_promo'], 0)} with one",
               f"estimated loss of margin: \\${fmt(-a['inc'] / 1000, 0)} thousand; tipping point: +{a['tipping'] * 100:.0f}% orders"]
    for i, t in enumerate(bullets):
        ax.text(0.9, 9.1 - 0.45 * i, "•  " + t, fontsize=8.3, color=S.INK)
    ax2 = fig.add_axes([0.15, 0.17, 0.75, 0.37])
    vals = [(a["actual_margin"] - a["inc"]) / 1000, a["actual_margin"] / 1000]
    ax2.bar(["Margin without\npromotions", "Actual\nmargin"], vals, color=["#b9cdea", S.RED], width=0.5)
    ax2.set_ylabel("gross margin ($ thousand)"); ax2.grid(axis="x", visible=False); ax2.set_ylim(0, 175)
    ax2.set_title(f"Over {a['days']} days, promotions cost ${fmt(-a['inc'] / 1000, 0)} thousand in margin", loc="left", fontsize=9, color=S.INK)
    for k, v in enumerate(vals):
        ax2.text(k, v + 3, usd(v) + " thousand", ha="center", fontsize=9)
    ax.text(0.7, 0.85, "Limitations: the effect is estimated, not measured by an experiment;\nthe long-term value of the customers gained is not counted.", fontsize=7.5, color=S.MUTED, style="italic")
    S.save(fig, "ch04-one-pager.png")


def fig_slides():
    S.setup()
    fig, axes = plt.subplots(2, 4, figsize=(10, 4.8))
    titles = ["Promotions: selling more,\nearning less", "What we saw:\n+8% orders", "On comparable days:\n+19% orders", "Each order earns\n\\$8 less",
              "Result: \\$18 thousand\nof margin lost", "Even in the best case,\nmargin falls", "Recommendation:\ncut the discount, test", "Appendix:\nmethod and limitations"]
    cols = [S.BLUE, GRAY_D, S.BLUE, ORANGE_D, RED_D, RED_D, GREEN_D, GRAY_D]
    contents = ["title", "figure", "figure", "figure", "figure", "figure", "3 bullets", "short text"]
    for k, (ax, t, c, ct) in enumerate(zip(axes.ravel(), titles, cols, contents)):
        ax.axis("off"); ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec=S.AXIS, transform=ax.transAxes))
        ax.add_patch(Rectangle((0, 0.72), 1, 0.28, fc=c, transform=ax.transAxes))
        ax.text(0.05, 0.86, t, color="white", fontsize=7.5, va="center", weight="bold", transform=ax.transAxes)
        ax.add_patch(Rectangle((0.08, 0.1), 0.84, 0.52, fc="#f3f2ee", ec="none", transform=ax.transAxes))
        ax.text(0.5, 0.36, ct, ha="center", va="center", fontsize=8, color=S.MUTED, transform=ax.transAxes)
        ax.text(0.97, 0.02, str(k + 1), ha="right", fontsize=7, color=S.MUTED, transform=ax.transAxes)
    fig.suptitle("Eight slides for ten minutes: the title of each one is its conclusion", fontsize=10, color=S.INK)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.03, wspace=0.08, hspace=0.12)
    S.save(fig, "ch04-slides.png")


# ----------------------------------------------------------------------------------------------- readability
JARGON = ["counterfactual", "heteroscedasticity", "autocorrelation", "coefficient", "confidence interval", "p-value", "regression", "logarithm", "standard deviation", "significant", "estimator", "residual"]
# a period after one of these does not end a sentence...
ABBREVIATIONS = {"mr", "mrs", "ms", "dr", "prof", "vs", "e.g", "i.e", "cf", "approx"}
# ... nor after one of these when a number follows ("No. 3", "Nov. 10")
BEFORE_NUMBER = {"no", "nos", "fig", "figs", "vol", "ch", "sec", "p", "pp", "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec"}


def sentences(text):
    """the sentences of an English text; decimals (7.8), abbreviations (e.g., vs., Dr., No. 3, Nov. 10) and closing quotation marks do not fool it"""
    t, out, start = text.strip(), [], 0
    for m in re.finditer(r"[.!?…]+[\"'”’)\]]*\s+", t):
        last, following = t[start:m.start()].split(), t[m.end():m.end() + 1]
        word = last[-1].lstrip("(\"'“‘[").lower() if last else ""
        if m.group()[0] == "." and (word in ABBREVIATIONS or (word in BEFORE_NUMBER and following.isdigit())):
            continue
        if following.islower():                                               # "No! they said", "wait... and see", "the U.S. market"
            continue
        out.append(t[start:m.end()].strip()); start = m.end()
    return [s for s in out + [t[start:].strip()] if s]


def words(text):
    """the words of a text; a number counts as one word, with its commas and decimals ("17,884", "7.8%"), and so does a compound ("long-term")"""
    return re.findall(r"\w+(?:[.,'’/-]\w+)*", text)


def readability(text):
    s, w = sentences(text), words(text)
    jarg = sum(len(re.findall(r"\b" + re.escape(j) + r"(?:s|ly)?\b", text.lower())) for j in JARGON)
    return {"sentences": len(s), "words": len(w), "words_per_sentence": round(len(w) / max(len(s), 1), 1), "technical_terms": jarg, "numbers": len(numbers_in_text(text))}


# ----------------------------------------------------------------------------------------------- automated weekly report
def week_kpis(d, start):
    """indicators of the week starting on `start` (a Monday), compared with the previous week and with the same week a year earlier"""
    j = d["days"].set_index("date"); orders = d["orders"]; x = d["lines"]; deliveries = d["deliveries"]
    start = pd.Timestamp(start)
    def agg(a):
        end = a + pd.Timedelta(days=6)
        js = j.loc[a:end]
        xs = x[(x["order_date"] >= a) & (x["order_date"] <= end)]
        os_ = orders[(orders["order_date"] >= a) & (orders["order_date"] <= end)]
        ds = deliveries[(deliveries["order_date"] >= a) & (deliveries["order_date"] <= end)]
        late = ds.assign(days_taken=(ds["delivery_date"] - ds["order_date"]).dt.days).eval("days_taken > promised_days")
        return dict(revenue=js["revenue"].sum(), orders=int(js["order_count"].sum()), order_value=xs["amount"].sum() / max(len(os_), 1), margin=xs["margin"].sum(),
                    on_time=1 - late.mean() if len(ds) else np.nan, days=len(js))
    cur, prev, year = agg(start), agg(start - pd.Timedelta(days=7)), agg(start - pd.Timedelta(days=364))
    return {"start": start, "end": start + pd.Timedelta(days=6), "cur": cur, "prev": prev, "year": year}


def weekly_noise(d, start, n=26, yearly=False):
    """standard deviation (as a proportion) of the change in weekly revenue over the n weeks before `start`: from one week to the next, or from one year to the next (same week last year)"""
    j = d["days"].set_index("date")["revenue"]
    s = j.resample("W-SUN").sum()
    s = s[s.index < pd.Timestamp(start)]
    v = (s / s.shift(52) - 1).dropna().tail(n) if yearly else s.pct_change().dropna().tail(n)
    return float(v.std())


def change_sentence(cur, ref, noise, ref_name):
    """text generated with a guardrail: a change is commented on only if it leaves the ordinary variation (1.5 times the standard deviation `noise`)"""
    v, band = cur / ref - 1, fmt(1.5 * noise * 100, 0)
    if abs(v) < 1.5 * noise:
        return f"no unusual change from {ref_name} ({fmt(v * 100, 1, True)}%, within the ordinary variation of ±{band}%)"
    direction = "up" if v > 0 else "down"
    return f"{direction} {fmt(abs(v) * 100, 1)}% from {ref_name} (beyond the ordinary variation of ±{band}%)"


def checks_before_sending(d, start):
    """the checks that block sending: complete data, fresh data, matching totals"""
    j = d["days"]; orders = d["orders"]; x = d["lines"]
    start = pd.Timestamp(start); end = start + pd.Timedelta(days=6)
    js = j[(j["date"] >= start) & (j["date"] <= end)]
    xs = x[(x["order_date"] >= start) & (x["order_date"] <= end)]
    os_ = orders[(orders["order_date"] >= start) & (orders["order_date"] <= end)]
    return {"seven days present": len(js) == 7,
            "latest date in the data covers the week": j["date"].max() >= end,
            "daily file revenue = order lines revenue (within $1)": bool(abs(js["revenue"].sum() - xs["amount"].sum()) < 1),
            "daily file orders = distinct orders": int(js["order_count"].sum()) == os_["order_id"].nunique(),
            "no missing value in the week": not js.isna().any().any()}


def report_md(d, start):
    k = week_kpis(d, start); b = weekly_noise(d, start); by = weekly_noise(d, start, yearly=True)
    c, p, y = k["cur"], k["prev"], k["year"]
    day = lambda t: f"{t:%A, %B} {t.day}, {t.year}"
    lines = [f"# Weekly report: {day(k['start'])}, to {day(k['end'])}", "",
             f"**In one sentence.** Revenue of {usd(c['revenue'])}: " + change_sentence(c["revenue"], y["revenue"], by, "the same week last year") + ".", "",
             "| Indicator | This week | Previous week | Same week last year |", "|---|---:|---:|---:|",
             f"| Revenue ($) | {fmt(c['revenue'], 0)} | {fmt(p['revenue'], 0)} | {fmt(y['revenue'], 0)} |",
             f"| Orders | {c['orders']} | {p['orders']} | {y['orders']} |",
             f"| Average order value ($) | {fmt(c['order_value'], 1)} | {fmt(p['order_value'], 1)} | {fmt(y['order_value'], 1)} |",
             f"| Gross margin before tax ($) | {fmt(c['margin'], 0)} | {fmt(p['margin'], 0)} | {fmt(y['margin'], 0)} |",
             f"| On-time deliveries (%) | {fmt(c['on_time'] * 100, 1)} | {fmt(p['on_time'] * 100, 1)} | {fmt(y['on_time'] * 100, 1)} |", "",
             "**Reading the result.** Week-over-week revenue: " + change_sentence(c["revenue"], p["revenue"], b, "the previous week") + ".", "",
             f"*Ordinary variation = 1.5 times the standard deviation of the last 26 changes: ±{fmt(1.5 * b * 100, 0)}% from week to week, ±{fmt(1.5 * by * 100, 0)}% from year to year.*"]
    return "\n".join(lines), k, b


# ----------------------------------------------------------------------------------------------- cherries, checking the numbers, report in HTML
def cherry_numbers(d):
    """average weekly orders in October, then from late November to late December, for each year: the "rise" of the fall and the real comparison (December against December)"""
    s = d["days"].set_index("date")["order_count"].resample("W-SUN").sum().iloc[1:-1]
    r = {}
    for y in (2023, 2024, 2025):
        a, b = s[f"{y}-10-01":f"{y}-10-28"].mean(), s[f"{y}-11-25":f"{y}-12-22"].mean()
        r[y] = {"october": a, "december": b, "rise": b / a - 1}
    r["dec_over_dec_2024"] = r[2024]["december"] / r[2023]["december"] - 1
    r["dec_over_dec_2025"] = r[2025]["december"] / r[2024]["december"] - 1
    return r


SCALES = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "k": 1e3, "K": 1e3, "M": 1e6, "B": 1e9, "bn": 1e9}
# a number with its thousands commas and decimals, then an optional scale; letters stuck in front (Q4, B2B) make it a label, not a number
NUMBER = re.compile(r"(?<![A-Za-z\d])(?<!\d\.)(?<!\d,)(\d{1,3}(?:,\d{3})+(?![\d])|\d+)(\.\d+)?(?:[\s-](thousand|million|billion)\b|(k|K|M|B|bn)(?!\w))?|(?<![\w.,])(\.\d+)")


def numbers_in_text(text):
    """the numbers written in an English text, as absolute values: $18,000, −$19,000, 19.2%, $18 thousand, $1.3 million, $18K; numbers spelled out ("twice") are not seen"""
    out = []
    for whole, dec, word, letter, bare in NUMBER.findall(text):
        value = float(bare) if bare else float(whole.replace(",", "") + dec)
        out.append(value * SCALES.get(word or letter, 1))
    return out


def _roundings(p):
    """the acceptable ways to write a computed number: itself, rounded to 0, 1 or 2 decimals, or to 2 to 4 significant digits (one alone would be too lenient: 25 would become 30)"""
    p = abs(float(p))
    out = {p}
    for q in (p, p * (1 + 1e-12)):                                        # 24.5 may be written 24 or 25
        out |= {round(q, k) for k in (0, 1, 2)}
        if p > 0:
            out |= {round(q, k - 1 - int(np.floor(np.log10(p)))) for k in range(2, 5)}
    return out


def check_numbers(text, allowed):
    """the numbers of the text that match no computed value, roundings included: probable copying mistakes"""
    ok = set().union(*[_roundings(p) for p in allowed]) if len(allowed) else set()
    return [n for n in numbers_in_text(text) if not any(abs(n - r) <= 1e-9 * max(1, r) for r in ok)]


def report_html(md):
    """the Markdown report becomes an HTML page (with pandoc if it is installed), with a plain style sheet"""
    import shutil, subprocess
    css = ("body{font-family:Helvetica,Arial,sans-serif;max-width:760px;margin:24px auto;color:#1f2937;line-height:1.45;font-size:15px}"
           "h1{font-size:21px;border-bottom:3px solid #1d4f9f;padding-bottom:6px}table{border-collapse:collapse;width:100%;margin:14px 0}"
           "th,td{padding:6px 10px;border-bottom:1px solid #d9dce3}th{text-align:left;background:#eef3fb}td:not(:first-child),th:not(:first-child){text-align:right}em{color:#667085}")
    if shutil.which("pandoc"):
        body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=md, capture_output=True, text=True, check=True).stdout
    else:
        body = "<pre>" + md + "</pre>"
    return f"<!doctype html><html lang='en'><meta charset='utf-8'><style>{css}</style><body>{body}</body></html>"
