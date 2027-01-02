"""Tools for chapter 5 (Volume IV, Series 2): the shop's numbers to present, and the chapter's figures.

The numbers quoted in the prose come from `facts(D)`; the figures are drawn with matplotlib (stakeholder map, structure of a presentation, etc.):
they are **diagrams**, not screenshots. `figures(f, sims)` draws them all again.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
import style as S

S.setup()


# ------------------------------------------------------------------------------------------------ numbers
def facts(D):
    import statsmodels.formula.api as smf
    j = pd.read_csv(os.path.join(D, "daily_activity.csv"), parse_dates=["date"])
    orders = pd.read_csv(os.path.join(D, "orders.csv")); lines = pd.read_csv(os.path.join(D, "order_lines.csv")); prod = pd.read_csv(os.path.join(D, "products.csv"))
    j["month"], j["t"] = j["date"].dt.month, np.arange(len(j)) / 365.25
    j["ads7"] = j["ad_spend"].rolling(7, min_periods=1).sum() / 1000
    j["rain"] = (j["rain_mm"] > 1).astype(int)
    mod = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday) + t + rain + ads7", data=j).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    b, ci = mod.params["promo_active"], mod.conf_int().loc["promo_active"]
    x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id").merge(prod[["product_id", "purchase_cost"]], on="product_id")
    x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
    mj = x.groupby("order_date")["margin"].sum().rename("margin").reset_index().rename(columns={"order_date": "date"})
    mj["date"] = pd.to_datetime(mj["date"])
    j = j.merge(mj, on="date")
    pr, npr = j[j["promo_active"] == 1], j[j["promo_active"] == 0]
    mo_np, mo_p = npr["margin"].sum() / npr["order_count"].sum(), pr["margin"].sum() / pr["order_count"].sum()

    def increment(e):
        return pr["margin"].sum() - pr["order_count"].sum() / (1 + e) * mo_np

    e, e_low, e_high = np.exp(b) - 1, np.exp(ci[0]) - 1, np.exp(ci[1]) - 1
    deliv = pd.read_csv(os.path.join(D, "deliveries.csv"))
    deliv["month"] = deliv["order_date"].str[5:7].astype(int)
    sess = pd.read_csv(os.path.join(D, "web_sessions.csv"))
    bud = pd.read_csv(os.path.join(D, "budget_actual_2025.csv"))
    conv = sess.groupby("source")["ordered"].mean()
    return {
        "e": e, "e_low": e_low, "e_high": e_high, "mo_np": mo_np, "mo_p": mo_p, "actual_margin": pr["margin"].sum(),
        "incr": increment(e), "incr_high": increment(e_high), "incr_low": increment(e_low), "threshold": pr["order_count"].sum() * mo_np / pr["margin"].sum() - 1,
        "promo_days": int(len(pr)), "extra_ads": pr["ad_spend"].sum() - len(pr) * npr["ad_spend"].mean(),
        "late": deliv["late"].mean(), "late_dec": deliv.loc[deliv["month"] == 12, "late"].mean(), "late_not_dec": deliv.loc[deliv["month"] != 12, "late"].mean(),
        "late_carrier": deliv.groupby("carrier")["late"].mean().to_dict(), "damaged_carrier": deliv.groupby("carrier")["damaged"].mean().to_dict(),
        "conv": conv.to_dict(), "conv_overall": sess["ordered"].mean(), "n_sessions": len(sess), "n_site_orders": int(sess["ordered"].sum()),
        "revenue_budget": bud["revenue_budget"].sum(), "revenue_actual": bud["revenue_actual"].sum(), "margin_budget": bud["margin_budget"].sum(), "margin_actual": bud["margin_actual"].sum(),
        "mod": mod, "j": j,
    }


def fmt(v, nd=1):
    return f"{v:,.{nd}f}"


# ------------------------------------------------------------------------------------------------ figures (diagrams)
def _box(ax, x, y, w, h, text, color=S.BLUE, fc=None, fs=8.5, bold=False, alpha=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc or color, ec=color, lw=1.2, alpha=alpha if fc is None else 1.0))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc="none", ec=color, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=S.INK, weight="bold" if bold else "normal", wrap=True)


def fig_room(name="ch05-room.png"):
    fig, ax = plt.subplots(figsize=(7.2, 3.1)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4.2)
    roles = [("Decision maker", "wants a decision\nand an order\nof magnitude", S.BLUE), ("Expert", "wants the method\nand its limits", S.VIOLET),
             ("User", "wants to know\nwhat changes in\ntheir work", S.AQUA), ("Skeptic", "wants to see\nwhat could\nbe wrong", S.RED)]
    for i, (t, s, c) in enumerate(roles):
        x = 0.3 + i * 2.4
        _box(ax, x, 1.6, 2.2, 2.4, "", c)
        ax.text(x + 1.1, 3.5, t, ha="center", fontsize=9.5, weight="bold", color=S.INK)
        ax.text(x + 1.1, 2.55, s, ha="center", va="center", fontsize=8.5, color=S.INK)
    ax.text(5, 0.9, "One analysis, four readings: prepare one sentence for each person.", ha="center", fontsize=9.5, color=S.INK2)
    ax.text(5, 0.35, "They do not have the same time, the same vocabulary, or the same fears.", ha="center", fontsize=8.5, color=S.INK2)
    S.save(fig, name)


def fig_power_interest(name="ch05-power-interest.png"):
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axhline(5, color=S.AXIS, lw=1); ax.axvline(5, color=S.AXIS, lw=1); ax.grid(False)
    for (x, y, t) in [(0.2, 9.4, "Keep informed"), (5.2, 9.4, "Involve closely"), (0.2, 0.25, "Monitor"), (5.2, 0.25, "Update regularly")]:
        ax.text(x, y, t, fontsize=9, color=S.INK2, style="italic")
    actors = [("The owner\n(decides)", 8.7, 8.4, S.BLUE), ("Logistics\nmanager", 7.9, 4.2, S.AQUA), ("Accountant", 3.2, 7.6, S.VIOLET),
              ("Shop assistants", 6.4, 2.6, S.ORANGE), ("Delivery\nprovider", 2.6, 3.0, S.MUTED), ("Bank", 1.5, 6.7, S.RED)]
    for t, x, y, c in actors:
        ax.scatter([x], [y], s=150, color=c, zorder=3); ax.text(x, y - 0.55, t, ha="center", va="top", fontsize=8.5, color=S.INK)
    ax.set_xlabel("Interest in the topic →"); ax.set_ylabel("Decision power →"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("\"Should we repeat the promotions?\": only the owner is to be involved closely", loc="left", fontsize=9.5)
    S.save(fig, name)


def fig_structure(name="ch05-structure-10min.png"):
    fig, ax = plt.subplots(figsize=(8.4, 2.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 2.9)
    blocks = [("Answer", 1, S.BLUE), ("Evidence 1", 2, S.AQUA), ("Evidence 2", 2, S.AQUA), ("Evidence 3", 2, S.AQUA), ("Proposed\naction", 1.2, S.ORANGE), ("Decision\nrequested", 1, S.RED), ("Next\nsteps", 0.8, S.VIOLET)]
    x = 0.1; tot = sum(b[1] for b in blocks); k = 9.8 / tot
    for t, m, c in blocks:
        _box(ax, x, 1.0, m * k - 0.06, 1.2, t, c, fs=7.8, alpha=0.2)
        ax.text(x + (m * k - 0.06) / 2, 0.65, f"{m:g} min", ha="center", fontsize=8, color=S.INK2)
        x += m * k
    ax.text(0.1, 2.5, "Ten minutes, seven blocks: the answer first, never the method first.", fontsize=9.5, color=S.INK2)
    ax.text(0.1, 0.15, "Questions come after, not during: say so at the start.", fontsize=8.5, color=S.INK2)
    S.save(fig, name)


def _sim(rgb, matrix):
    return np.clip(np.array(matrix) @ rgb, 0, 1)


def fig_color_blindness(name="ch05-color-blindness.png"):
    cols = [S.BLUE, S.ORANGE, S.AQUA, S.VIOLET, S.RED]
    names = ["BLUE", "ORANGE", "AQUA", "VIOLET", "RED"]
    def h2r(c):
        return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    gam = lambda v: np.where(v <= 0.0031308, 12.92 * v, 1.055 * np.clip(v, 0, None) ** (1 / 2.4) - 0.055)
    M = {"Normal vision": np.eye(3),
         "Protanopia (no red cones)": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
         "Deuteranopia (no green cones)": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
         "Tritanopia (no blue cones)": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]}
    fig, ax = plt.subplots(figsize=(7.2, 3.5)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-1.1, 4)
    for r, (k, m) in enumerate(M.items()):
        y = 3.1 - r * 0.9
        ax.text(0.0, y + 0.3, k, fontsize=8.5, va="center", color=S.INK)
        for i, c in enumerate(cols):
            rgb = h2r(c) if k == "Normal vision" else gam(_sim(lin(h2r(c)), m))
            ax.add_patch(Rectangle((3.9 + i * 1.2, y), 1.05, 0.6, fc=rgb, ec="white"))
            if r == 0:
                ax.text(3.9 + i * 1.2 + 0.52, 3.82, names[i].capitalize(), ha="center", fontsize=8.5, color=S.INK2)
    ax.text(0.0, -0.2, "Simulation (matrices of Machado et al., 2009). Orange, red, and aqua move closer together\nin protanopia and deuteranopia: back up the color with a label or a shape.", fontsize=8.2, color=S.INK2, va="top")
    S.save(fig, name)


def fig_three_audiences(name="ch05-three-audiences.png", f=None):
    fig, ax = plt.subplots(figsize=(8.2, 3.2)); ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(0, 4.6)
    txt = [("The owner", S.BLUE, "Promotions sell more,\nbut do not earn more:\nthey cost us about\n${p} of margin\nin three years."),
           ("Logistics", S.AQUA, "On promotion days,\norders go up by\nabout {e}%:\nplan for the staff\nand the parcels."),
           ("The lender", S.VIOLET, "Effect of promotions on\nthe margin: negative in\n{s}% of the simulations;\nbreaking even would take\n{sd}% more orders.")]
    for i, (t, c, s) in enumerate(txt):
        x = 0.2 + i * 3.95
        _box(ax, x, 0.8, 3.7, 3.6, "", c)
        ax.text(x + 1.85, 3.85, t, ha="center", fontsize=10.5, weight="bold", color=S.INK)
        ax.text(x + 1.85, 2.3, s.format(**f), ha="center", va="center", fontsize=9.2, color=S.INK)
    ax.text(6, 0.25, "Same analysis, same uncertainty: what changes is the question each person is asking.", ha="center", fontsize=9, color=S.INK2)
    S.save(fig, name)


def fig_uncertainty(f, name="ch05-uncertainty.png"):
    fig, axs = plt.subplots(1, 3, figsize=(8.2, 3.0), gridspec_kw={"width_ratios": [1, 1.2, 1.4]})
    e, lo, hi = f["e"] * 100, f["e_low"] * 100, f["e_high"] * 100
    ax = axs[0]; ax.bar([0], [e], color=S.BLUE, width=0.5); ax.set_xlim(-0.5, 0.5); ax.grid(axis="x", visible=False); ax.set_xticks([0]); ax.set_xticklabels(["estimated\neffect"]); ax.set_ylim(0, 40); ax.set_ylabel("additional orders (%)")
    ax.text(0, e + 1, f"{e:.0f}%", ha="center", fontsize=9); ax.set_title("A single number", loc="left", fontsize=9.5)
    ax = axs[1]; ax.errorbar([0], [e], yerr=[[e - lo], [hi - e]], fmt="o", color=S.BLUE, capsize=5, lw=2); ax.grid(axis="x", visible=False); ax.axhline(0, color=S.AXIS); ax.set_xlim(-1, 1); ax.set_ylim(0, 40); ax.set_xticks([0]); ax.set_xticklabels(["estimated\neffect"])
    ax.text(0.15, e, f"{e:.0f}%\n({lo:.0f} to {hi:.0f})", fontsize=8.5, va="center"); ax.set_title("A range", loc="left", fontsize=9.5)
    ax = axs[2]; ax.set_xlim(0, 1); ax.set_ylim(0, 40); ax.axis("off")
    ax.fill_between([0.1, 0.9], [lo, lo], [hi, hi], color=S.BLUE, alpha=0.15)
    ax.plot([0.05, 0.95], [e, e], color=S.BLUE, lw=2.5); ax.text(0.5, e + 1.5, f"{e:.0f}%: estimate", ha="center", fontsize=8.5, color=S.INK)
    ax.text(0.5, hi + 1.5, f"plausible up to {hi:.0f}%", ha="center", fontsize=8.5, color=S.INK2); ax.text(0.5, lo - 3.5, f"plausible from {lo:.0f}%", ha="center", fontsize=8.5, color=S.INK2)
    s = f["threshold"] * 100; ax.plot([0.05, 0.95], [s, s], color=S.RED, lw=2, ls="--"); ax.text(0.5, s + 1.2, f"break-even point: {s:.0f}%", ha="center", fontsize=8.5, color=S.INK)
    ax.set_title("A range and a threshold", loc="left", fontsize=9.5)
    S.save(fig, name)


def fig_recommendation(f, name="ch05-recommendation-chart.png"):
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    actual, cf = f["actual_margin"] / 1000, (f["actual_margin"] - f["incr"]) / 1000
    ax.bar(["Without promotions\n(estimated)", "With promotions\n(actual)"], [cf, actual], color=[S.INK2, S.BLUE], width=0.6)
    ax.set_ylim(0, cf * 1.2); ax.set_ylabel("Gross margin before tax ($ thousand)", fontsize=9); ax.grid(axis="x", visible=False)
    ax.plot([-0.3, 1.45], [cf, cf], color=S.INK2, lw=1, ls=":")
    ax.annotate("", xy=(1.45, actual), xytext=(1.45, cf), arrowprops=dict(arrowstyle="->", color=S.RED, lw=2))
    ax.text(1.52, (cf + actual) / 2, f"−${abs(round(f['incr'], -3)):,.0f}", color=S.RED, fontsize=11, weight="bold", va="center")
    for i, v in enumerate([round(cf), round(actual)]):
        ax.text(i, v / 2, f"${v * 1000:,.0f}", ha="center", va="center", fontsize=11.5, color="white", weight="bold")
    ax.set_xlim(-0.5, 2.2)
    ax.set_title(f"In three years, the {f['promo_days']} promotion days cost about ${round(abs(f['incr']), -3):,.0f} of margin", loc="left", fontsize=10)
    S.save(fig, name)


def fig_vague_request(name="ch05-vague-request.png"):
    fig, ax = plt.subplots(figsize=(7.8, 2.9)); ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(0.3, 4.2)
    stages = [("Request", "\"I want a\ndashboard.\"", S.MUTED), ("Need", "I have to decide\nwhat to restock\nevery Monday.", S.ORANGE), ("Decision", "Order or not,\nby product,\nevery week.", S.AQUA),
              ("Question", "Which products\nrisk running out\nwithin 15 days?", S.BLUE)]
    for i, (t, s, c) in enumerate(stages):
        x = 0.2 + i * 3.0
        _box(ax, x, 1.4, 2.6, 2.6, "", c)
        ax.text(x + 1.3, 3.5, t, ha="center", fontsize=10, weight="bold", color=S.INK); ax.text(x + 1.3, 2.4, s, ha="center", va="center", fontsize=8.8, color=S.INK)
        if i < 3:
            ax.add_patch(FancyArrowPatch((x + 2.63, 2.6), (x + 2.97, 2.6), arrowstyle="->", mutation_scale=14, color=S.INK2))
    ax.text(6, 0.7, "Why? → What will you do with it? → How will we know it worked?", ha="center", fontsize=9.5, color=S.INK2)
    S.save(fig, name)


def fig_triangle(name="ch05-negotiation.png"):
    fig, ax = plt.subplots(figsize=(5.2, 3.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0.3, 8)
    pts = np.array([[5, 7], [1, 1.2], [9, 1.2]]); ax.add_patch(plt.Polygon(pts, fc=S.BLUE, alpha=0.1)); ax.add_patch(plt.Polygon(pts, fc="none", ec=S.BLUE, lw=1.5))
    ax.text(5, 7.3, "Scope", ha="center", weight="bold", color=S.INK); ax.text(0.9, 0.5, "Deadline", ha="center", weight="bold", color=S.INK); ax.text(9.1, 0.5, "Reliability", ha="center", weight="bold", color=S.INK)
    ax.text(5, 2.75, "You can keep two,\nrarely all three.\nSaying no means offering\nthe trade-off.", ha="center", va="center", fontsize=8.8, color=S.INK)
    S.save(fig, name)


def fig_loop(name="ch05-loop.png"):
    fig, ax = plt.subplots(figsize=(6.4, 2.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(1.3, 5)
    names = [("Understand\nthe need", S.BLUE), ("Show\na draft", S.AQUA), ("Collect\nfeedback", S.ORANGE), ("Correct,\ndeliver", S.VIOLET)]
    for i, (t, c) in enumerate(names):
        x = 0.4 + i * 2.4
        _box(ax, x, 1.5, 2.0, 1.4, t, c, fs=9, alpha=0.18)
        if i < 3:
            ax.add_patch(FancyArrowPatch((x + 2.02, 2.2), (x + 2.38, 2.2), arrowstyle="->", mutation_scale=13, color=S.INK2))
    ax.add_patch(FancyArrowPatch((8.7, 3.0), (1.4, 3.0), connectionstyle="arc3,rad=0.2", arrowstyle="->", mutation_scale=13, color=S.INK2))
    ax.text(5, 4.6, "Show early, show often: a short feedback loop", ha="center", fontsize=9.5, color=S.INK2)
    S.save(fig, name)


def figures(f, sims):
    """draws all the chapter's figures from the computed numbers"""
    q = {"p": f"{round(-f['incr'], -3):,.0f}", "e": f"{f['e'] * 100:.0f}", "s": f"{(sims < 0).mean() * 100:.0f}", "sd": f"{f['threshold'] * 100:.0f}"}
    fig_room(); fig_three_audiences(f=q); fig_color_blindness(); fig_structure(); fig_recommendation(f); fig_uncertainty(f)
    fig_vague_request(); fig_power_interest(); fig_triangle(); fig_loop()


# ------------------------------------------------------------------------------------------------ additional calculations
def luminance(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(c1, c2="#ffffff"):
    """WCAG contrast ratio between two hexadecimal colors (1 to 21)"""
    l1, l2 = sorted([luminance(c1), luminance(c2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def contrast_table():
    cols = {"blue": S.BLUE, "orange": S.ORANGE, "aqua": S.AQUA, "violet": S.VIOLET, "red": S.RED, "text gray": S.INK2, "muted gray": S.MUTED}
    return pd.DataFrame({"color": list(cols), "on white": [round(contrast(c), 1) for c in cols.values()]})


def incremental_simulation(f, n=5000, seed=42):
    """simulated margin increment: effect drawn around the estimate, margin per ordinary order within ±10%"""
    rng = np.random.default_rng(seed)
    j = f["j"]; pr = j[j["promo_active"] == 1]
    b = np.log(1 + f["e"]); se = (np.log(1 + f["e_high"]) - np.log(1 + f["e_low"])) / (2 * 1.96)
    out = []
    for _ in range(n):
        e = np.exp(rng.normal(b, se)) - 1
        out.append(pr["margin"].sum() - pr["order_count"].sum() / (1 + e) * f["mo_np"] * rng.uniform(0.9, 1.1))
    return np.array(out)
