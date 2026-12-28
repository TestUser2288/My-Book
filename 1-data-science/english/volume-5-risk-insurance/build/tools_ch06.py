#!/usr/bin/env python3
"""Tools for chapter 6 (reinsurance): called from hidden blocks of the book and the workbook.

Contents: reading the data (`large_claims.csv`, `annual_cat.csv`), layer prices (empirical, GPD, programmed truth),
simulation of the annual loss, evaluation of reinsurance programs, and the chapter's figures.
The "truth" is that of `risk_data5.py`: claims = 96% lognormal(10.2; 1.5) + 4% GPD (ξ = 0.55, β = 300,000) above $500,000;
frequency 160·1.03^(year−2010); catastrophes: 45% of years with an event, Pareto (minimum $2 million, alpha = 1/0.9).
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import integrate, stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style  # noqa: E402
from style import AQUA, BLUE, INK, INK2, MUTED, ORANGE, RED, VIOLET  # noqa: E402

style.setup()
DATA = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
YEARS = np.arange(2010, 2025)
GROWTH = 0.03                                    # annual growth of the exposure (programmed truth)
LAMBDA_2025 = 160 * (1 + GROWTH) ** 15           # expected number of claims at the 2025 exposure level
LAYERS = [(5e5, 5e5), (1e6, 1e6), (2e6, 2e6)]    # (retention, limit) of the three "per risk" layers


def load():
    claims = pd.read_csv(os.path.join(DATA, "large_claims.csv"))
    cat = pd.read_csv(os.path.join(DATA, "annual_cat.csv"))
    return claims, cat


def layer(x, a, L):
    """part of the claim x paid by the layer "L xs a": min(max(x − a, 0), L)"""
    return np.minimum(np.maximum(np.asarray(x, dtype=float) - a, 0.0), L)


def _millions(x):
    """amount in millions, without useless zeros: 0.5; 1; 2"""
    return f"{x / 1e6:g}"


def factor_2025(year):
    """coefficient that brings a past year's exposure to the 2025 level"""
    return (1 + GROWTH) ** (2025 - np.asarray(year))


# ------------------------------------------------------------------------------------------------ layer prices
def burning_cost(claims, a, L, adjust=True):
    """annual average (at the 2025 exposure level if `adjust`) of the layer's loss, by the burning cost method"""
    per_year = claims.assign(c=layer(claims["amount"], a, L)).groupby("accident_year")["c"].sum().reindex(YEARS, fill_value=0.0)
    v = per_year.values * (factor_2025(YEARS) if adjust else 1.0)
    return v.mean(), per_year.values


def exceedance_rate(claims, u):
    """annual number of claims above u, brought to the 2025 exposure"""
    n = claims[claims["amount"] > u].groupby("accident_year").size().reindex(YEARS, fill_value=0).values
    return (n * factor_2025(YEARS)).mean()


def fit_gpd(claims, u):
    e = claims["amount"].values[claims["amount"].values > u] - u
    xi, _, beta = stats.genpareto.fit(e, floc=0)
    return xi, beta, len(e)


def gpd_price(a, L, u, xi, beta, lam_u):
    """E[min(max(X−a,0),L)] × λ_u for a GPD tail above u (a ≥ u): λ_u · ∫_a^{a+L} S(x) dx"""
    if abs(xi) < 1e-9:
        i = beta * (np.exp(-(a - u) / beta) - np.exp(-(a + L - u) / beta))
    else:
        i = beta / (1 - xi) * ((1 + xi * (a - u) / beta) ** (1 - 1 / xi) - (1 + xi * (a + L - u) / beta) ** (1 - 1 / xi))
    return lam_u * i


def _true_survival(x):
    body = stats.norm.sf((np.log(x) - 10.2) / 1.5)
    q = np.where(x <= 5e5, 1.0, (1 + 0.55 * (x - 5e5) / 3e5) ** (-1 / 0.55))
    return 0.96 * body + 0.04 * q


def true_price(a, L):
    """programmed truth: λ_2025 · ∫_a^{a+L} S(x) dx (numerical integration)"""
    val, _ = integrate.quad(_true_survival, a, a + L, limit=200)
    return LAMBDA_2025 * val


def true_cat_price(a, L, p=0.45, xm=2e6, alpha=1 / 0.9):
    """programmed truth of the catastrophes: p · ∫_a^{a+L} (xm/x)^alpha dx (a ≥ xm)"""
    return p * xm ** alpha / (1 - alpha) * ((a + L) ** (1 - alpha) - a ** (1 - alpha))


def year_bootstrap(claims, a, L, B=500, seed=7):
    """bootstrap by whole years: 15 years drawn with replacement; returns B adjusted burning costs"""
    rng = np.random.default_rng(seed)
    per_year = [claims.loc[claims["accident_year"] == y, "amount"].values for y in YEARS]
    c = np.array([layer(v, a, L).sum() for v in per_year]) * factor_2025(YEARS)
    idx = rng.integers(0, len(YEARS), (B, len(YEARS)))
    return c[idx].mean(axis=1)


def pareto_cat(cat, xm=2e6):
    nz = cat["cat_loss"].values[cat["cat_loss"].values > 0]
    alpha = len(nz) / np.log(nz / xm).sum()
    return alpha, len(nz) / len(cat)


def pareto_price(a, L, p, alpha, xm=2e6):
    if abs(alpha - 1) < 1e-9:
        return p * xm * np.log((a + L) / a)
    return p * xm ** alpha / (1 - alpha) * ((a + L) ** (1 - alpha) - a ** (1 - alpha))


# ------------------------------------------------------------------------------------------------ simulation of the annual loss
def simulate(N=20000, seed=2026, with_cat=False):
    """gross annual loss at the 2025 exposure level: Poisson(λ_2025) claims drawn with replacement from the observed claims"""
    claims, cat = load()
    rng = np.random.default_rng(seed)
    n = rng.poisson(LAMBDA_2025, N)
    idx = np.repeat(np.arange(N), n)
    cl = rng.choice(claims["amount"].values, n.sum())
    out = {"N": N, "idx": idx, "claims": cl, "gross": np.bincount(idx, weights=cl, minlength=N)}
    out["cat"] = rng.choice(cat["cat_loss"].values, N) if with_cat else np.zeros(N)
    return out


def aggregate(sim, v):
    return np.bincount(sim["idx"], weights=v, minlength=sim["N"])


def evaluate(res, res0):
    """indicators of an annual result `res`: mean, standard deviation, 0.5% quantile, K = E − q0.5% (unexpected loss at 99.5%)"""
    q = np.percentile(res, 0.5)
    return {"mean": res.mean(), "std": res.std(), "q05pct": q, "K": res.mean() - q}


# ------------------------------------------------------------------------------------------------ simulations "under the truth"
def draw_true_claims(rng, n):
    """n claims drawn from the programmed truth (lognormal + GPD mixture)"""
    body = np.exp(rng.normal(10.2, 1.5, n))
    gpd = 500000 + 300000 / 0.55 * ((1 - rng.random(n)) ** (-0.55) - 1)
    return np.where(rng.random(n) < 0.04, gpd, body)


def replay_experience(B=300, seed=99):
    """replays B times "fifteen years of observation" under the truth and computes the raw and adjusted burning costs of the three layers"""
    rng = np.random.default_rng(seed)
    adjusted = np.zeros((B, 3))
    raw = np.zeros((B, 3))
    for b in range(B):
        for i, y in enumerate(YEARS):
            x = draw_true_claims(rng, rng.poisson(160 * (1 + GROWTH) ** i))
            for j, (a, L) in enumerate(LAYERS):
                c = layer(x, a, L).sum()
                adjusted[b, j] += c * factor_2025(y) / len(YEARS)
                raw[b, j] += c / len(YEARS)
    return adjusted, raw


def true_annual_loss(a, L, N=20000, seed=5):
    """annual loss of a layer under the truth, at the 2025 exposure level (N simulated years)"""
    rng = np.random.default_rng(seed)
    n = rng.poisson(LAMBDA_2025, N)
    idx = np.repeat(np.arange(N), n)
    x = draw_true_claims(rng, n.sum())
    return np.bincount(idx, weights=layer(x, a, L), minlength=N)


def empirical_lev(x, d):
    """limited expected value E[min(X, d)] of the observed claims"""
    return np.minimum(x, d).mean()


def draw_cat(rng, N, p=0.45, alpha=1 / 0.9, xm=2e6):
    """N years of catastrophe losses: an event with probability p, then Pareto(xm, alpha)"""
    return np.where(rng.random(N) < p, xm * (1 - rng.random(N)) ** (-1 / alpha), 0.0)


# ------------------------------------------------------------------------------------------------ figures
def fig_forms():
    X = np.array([30, 45, 80, 120, 250, 600, 900, 2000.])
    cap = np.array([200, 300, 500, 800, 1000, 2500, 3000, 5000.])
    qs = 0.3 * X
    rate = np.maximum(0, 1 - 1000 / cap)
    sp = rate * X
    xl = layer(X, 500, 500)
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
    for ax, ced, title in zip(axs, [qs, sp, xl], ["30% quota share", "Surplus share (1,000)", "Excess of loss 500 xs 500"]):
        i = np.arange(8)
        ax.bar(i, X - ced, color=BLUE, label="kept")
        ax.bar(i, ced, bottom=X - ced, color=ORANGE, label="ceded")
        ax.set_xticks(i)
        ax.set_xticklabels([f"{int(v):,}" for v in X], fontsize=7.2)
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
        ax.set_title(f"{title}\nceded: {ced.sum():,.0f} thousand dollars", fontsize=9.5)
        ax.set_xlabel("claim ($ thousand)")
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("amount ($ thousand)")
    axs[0].legend(loc="upper left")
    style.save(fig, "ch06-forms.png")


def fig_burning(claims):
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.3), sharex=True)
    for ax, (a, L) in zip(axs, LAYERS):
        _, raw = burning_cost(claims, a, L, adjust=False)
        adj = raw * factor_2025(YEARS)
        ax.bar(YEARS - 0.2, raw / 1e6, width=0.4, color="#c3c2b7", label="raw")
        ax.bar(YEARS + 0.2, adj / 1e6, width=0.4, color=BLUE, label="2025 exposure")
        ax.axhline(true_price(a, L) / 1e6, color=ORANGE, ls="--", lw=1.6, label="programmed truth")
        ax.set_title(f"\\${_millions(L)}M xs \\${_millions(a)}M", fontsize=10)
        ax.set_xticks([2010, 2015, 2020, 2024])
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("annual loss of the layer ($ million)")
    axs[0].set_ylim(0, 8.6)
    axs[0].legend(loc="upper left", fontsize=8, ncol=1)
    style.save(fig, "ch06-burning.png")


def fig_gpd(claims):
    x = claims["amount"].values
    us = np.linspace(2e5, 1.6e6, 29)
    me = np.array([(x[x > u] - u).mean() for u in us])
    xis, ses, ns = [], [], []
    for u in us:
        xi, _, n = fit_gpd(claims, u)
        xis.append(xi); ns.append(n); ses.append((1 + xi) / np.sqrt(n))
    xis, ses = np.array(xis), np.array(ses)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5))
    axs[0].plot(us / 1e6, me / 1e6, color=BLUE)
    axs[0].set_xlabel("threshold u ($ million)")
    axs[0].set_ylabel("mean excess above u ($ million)")
    axs[0].set_title("Mean excess above u (rising curve: heavy tail)", fontsize=9)
    axs[1].fill_between(us / 1e6, xis - 1.96 * ses, xis + 1.96 * ses, color=BLUE, alpha=0.18)
    axs[1].plot(us / 1e6, xis, color=BLUE)
    axs[1].axhline(0.55, color=ORANGE, ls="--", lw=1.6)
    axs[1].text(1.6, 0.57, "true tail index: 0.55", color=ORANGE, ha="right", fontsize=8.5)
    axs[1].set_xlabel("threshold u ($ million)")
    axs[1].set_ylabel("estimated tail index ξ")
    axs[1].set_title("Stability of ξ across thresholds (band: ± 1.96 standard errors)", fontsize=9)
    style.save(fig, "ch06-gpd.png")


def layer_table(claims):
    """table of the estimates ($ million): raw, adjusted, bootstrap interval, GPD (threshold 500,000), truth"""
    xi, beta, _ = fit_gpd(claims, 5e5)
    lam = exceedance_rate(claims, 5e5)
    rows = []
    for a, L in LAYERS:
        boot = year_bootstrap(claims, a, L)
        rows.append({"layer": f"{_millions(L)} xs {_millions(a)}", "raw": burning_cost(claims, a, L, False)[0] / 1e6,
                     "adjusted": burning_cost(claims, a, L, True)[0] / 1e6, "ci_low": np.percentile(boot, 2.5) / 1e6,
                     "ci_high": np.percentile(boot, 97.5) / 1e6, "gpd": gpd_price(a, L, 5e5, xi, beta, lam) / 1e6,
                     "true": true_price(a, L) / 1e6})
    return pd.DataFrame(rows)


def fig_layers(claims):
    t = layer_table(claims)
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4))
    for ax, (_, r) in zip(axs, t.iterrows()):
        ax.axhline(r["true"], color=ORANGE, ls="--", lw=1.6)
        ax.errorbar([1], [r["adjusted"]], yerr=[[r["adjusted"] - r["ci_low"]], [r["ci_high"] - r["adjusted"]]], fmt="o", color=BLUE, capsize=4)
        ax.plot([0], [r["raw"]], "o", color=MUTED)
        ax.plot([2], [r["gpd"]], "s", color=VIOLET)
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(["raw", "adjusted\n(+ interval)", "GPD"], fontsize=8.5)
        ax.set_xlim(-0.6, 2.6)
        ax.set_ylim(0, max(r["ci_high"], r["true"]) * 1.25)
        ax.set_title(f"{r['layer']} ($ million)", fontsize=10)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("expected annual loss ($ million)")
    axs[2].text(2.55, axs[2].get_ylim()[1] * 0.05, "orange line: truth", color=ORANGE, ha="right", fontsize=8.5)
    style.save(fig, "ch06-layers.png")


def cat_table(cat, B=2000, seed=11):
    c = cat["cat_loss"].values
    alpha, p = pareto_cat(cat)
    rng = np.random.default_rng(seed)
    rows = []
    for a, L in [(5e6, 5e6), (1e7, 1e7), (2e7, 2e7)]:
        bs = np.array([layer(rng.choice(c, len(c)), a, L).mean() for _ in range(B)])
        rows.append({"layer": f"{_millions(L)} xs {_millions(a)}", "empirical": layer(c, a, L).mean() / 1e6,
                     "pareto": pareto_price(a, L, p, alpha) / 1e6, "true": true_cat_price(a, L) / 1e6,
                     "ci_low": np.percentile(bs, 2.5) / 1e6, "ci_high": np.percentile(bs, 97.5) / 1e6})
    return pd.DataFrame(rows), alpha, p


def fig_cat(cat):
    c = cat["cat_loss"].values
    nz = np.sort(c[c > 0])[::-1]
    t, alpha, p = cat_table(cat)
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.5), gridspec_kw={"wspace": 0.28})
    rank = np.arange(1, len(nz) + 1) / len(nz)
    axs[0].loglog(nz / 1e6, rank, "o", color=BLUE, ms=5, label="observed (17 events)")
    xs = np.linspace(2, 40, 100)
    axs[0].loglog(xs, (2 / xs) ** alpha, color=VIOLET, label=f"fitted Pareto (alpha = {alpha:.2f})")
    axs[0].loglog(xs, (2 / xs) ** (1 / 0.9), color=ORANGE, ls="--", label="truth (alpha = 1.11)")
    axs[0].set_xticks([2, 5, 10, 20, 40]); axs[0].set_xticklabels(["2", "5", "10", "20", "40"]); axs[0].minorticks_off()
    axs[0].set_yticks([0.05, 0.1, 0.2, 0.5, 1]); axs[0].set_yticklabels(["5%", "10%", "20%", "50%", "100%"])
    axs[0].set_xlabel("loss of an event ($ million, log scale)")
    axs[0].set_ylabel("share of events above")
    axs[0].legend(fontsize=8, loc="lower left")
    axs[0].set_title("Tail of the events: few points, a lot of uncertainty", fontsize=9)
    ypos = np.arange(3)
    for i, r in t.iterrows():
        axs[1].plot([r["ci_low"], r["ci_high"]], [i, i], color=BLUE, lw=3, alpha=0.35)
        axs[1].plot(r["empirical"], i, "o", color=BLUE)
        axs[1].plot(r["pareto"], i, "s", color=VIOLET)
        axs[1].plot(r["true"], i, "D", color=ORANGE)
    axs[1].set_yticks(ypos)
    axs[1].set_yticklabels(list(t["layer"]))
    axs[1].set_xlabel("expected annual loss (\\$ million)\nlayers \"limit xs retention\" in \\$ million")
    axs[1].set_title("Blue: observed (band: bootstrap) · violet: Pareto · orange: truth", fontsize=9)
    axs[1].grid(axis="y", visible=False)
    style.save(fig, "ch06-cat.png")


def fig_programs(res0, programs):
    """programs: dict name -> (net annual result, cost, ΔK)"""
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.7))
    bins = np.linspace(-16e6, 12e6, 70)
    colors = {"none": MUTED, "XL 1M xs 1M": BLUE, "20% quota share": AQUA, "stop-loss": ORANGE}
    for name, col in colors.items():
        r = res0 if name == "none" else programs[name][0]
        h, e = np.histogram(r, bins=bins, density=True)
        axs[0].plot(0.5 * (e[1:] + e[:-1]) / 1e6, h * 1e6, color=col, label=name, lw=1.7)
    axs[0].set_xlabel("annual result ($ million)")
    axs[0].set_ylabel("density")
    axs[0].set_ylim(0, 0.15)
    axs[0].legend(fontsize=8, loc="upper right")
    axs[0].set_title("Distribution of the annual result under each program", fontsize=9.5)
    xs = np.linspace(0, 1.6, 10)
    axs[1].plot(xs, xs / 0.08, color=MUTED, ls="--", lw=1)
    axs[1].text(0.62, 7.4, "above the line: the protection is\nworth its cost at 8% on capital", color=MUTED, fontsize=8, ha="left", va="top")
    offsets = {"XL 1M xs 1M": (6, 9), "XL 0.5M xs 0.5M": (6, -16), "20% quota share": (6, -14), "XL 2M xs 2M": (6, -12)}
    for name, (_, cost, dk) in programs.items():
        axs[1].plot(cost / 1e6, dk / 1e6, "o", color=BLUE)
        dx, dy = offsets.get(name, (6, 5))
        axs[1].annotate(name, (cost / 1e6, dk / 1e6), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, ha="right" if dx < 0 else "left")
    axs[1].set_xlim(0, 1.6)
    axs[1].set_ylim(0, 8)
    axs[1].set_xlabel("cost of the protection ($ million per year)")
    axs[1].set_ylabel("capital saved ($ million)")
    axs[1].set_title("What does one dollar of saved capital cost?", fontsize=9.5)
    style.save(fig, "ch06-programs.png")


if __name__ == "__main__":
    claims, cat = load()
    fig_forms(); fig_burning(claims); fig_gpd(claims); fig_layers(claims); fig_cat(cat)
