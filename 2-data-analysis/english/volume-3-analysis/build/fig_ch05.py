"""Figures of chapter 5 (time series). Each function writes one PNG in figures/ through style.save."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
from style import setup, save, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2, SURFACE

MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]


def _month_axis(ax, step=1):
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=step))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: MONTHS[mdates.num2date(v).month - 1]))


def years(m):
    setup()
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    for yr, c in ((2023, MUTED), (2024, AQUA), (2025, BLUE)):
        s = m[str(yr)]
        ax.plot(range(1, 13), s.values / 1000, marker="o", ms=4, color=c, label=str(yr))
    ax.set_xticks(range(1, 13)); ax.set_xticklabels(MONTHS)
    ax.set_ylabel("Monthly revenue, with tax ($ thousand)")
    ax.set_title("Three years overlaid: the season repeats, the level rises", loc="left")
    ax.set_xlim(0.7, 12.3); ax.legend(loc="upper left")
    save(fig, "ch05-years.png")


def components(m):
    setup()
    trend = m.rolling(12, center=True).mean().rolling(2, center=True).mean().shift(-1)
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.plot(m.index, m.values / 1000, color=BLUE, marker="o", ms=3.5, label="observed series")
    ax.plot(trend.index, trend.values / 1000, color=ORANGE, lw=2.6, label="trend (centered 2 × 12 moving average)")
    ax.fill_between(m.index, trend.values / 1000, m.values / 1000, where=trend.notna().values, color=BLUE, alpha=0.10)
    ax.set_ylabel("$ thousand per month"); ax.legend(loc="upper left")
    ax.set_title("Observed series = trend × season × residual", loc="left")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7))); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    save(fig, "ch05-components.png")


def time_steps(j):
    setup()
    d = j.loc["2025-09-01":"2025-12-31", "revenue"]
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.3))
    axes[0].plot(d.index, d.values / 1000, color=BLUE, lw=1.1); axes[0].set_title("Daily: noisy and jagged", loc="left", fontsize=10)
    s = d.resample("W").sum()
    axes[1].plot(s.index[:-1], s.values[:-1] / 1000, color=AQUA, marker="o", ms=3.5); axes[1].set_title("Weekly: the weekday pattern is gone", loc="left", fontsize=10)
    mm = d.resample("MS").sum()
    axes[2].bar(range(len(mm)), mm.values / 1000, color=VIOLET, width=0.6); axes[2].set_xticks(range(len(mm))); axes[2].set_xticklabels(["Sept.", "Oct.", "Nov.", "Dec."])
    axes[2].set_title("Monthly: readable, but 4 points", loc="left", fontsize=10)
    for a in axes[:2]:
        _month_axis(a)
    axes[0].set_ylabel("$ thousand")
    save(fig, "ch05-time-steps.png")


def indices(idx):
    setup()
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    c = [BLUE if v >= 1 else MUTED for v in idx.values]
    ax.bar(range(12), idx.values, color=c, width=0.65)
    ax.axhline(1, color=INK2, lw=0.9)
    for i, v in enumerate(idx.values):
        ax.text(i, v + 0.035, f"{v:.2f}", ha="center", fontsize=8, bbox=dict(facecolor=SURFACE, edgecolor="none", pad=0.6))
    ax.set_xticks(range(12)); ax.set_xticklabels(MONTHS); ax.set_ylabel("Seasonal index (average month = 1)")
    ax.set_title("December sells 58% more than an average month, February 32% less", loc="left")
    save(fig, "ch05-indices.png")


def decomposition(m):
    from statsmodels.tsa.seasonal import seasonal_decompose
    setup()
    dm = seasonal_decompose(m, model="multiplicative", period=12)
    fig, axes = plt.subplots(4, 1, figsize=(7.6, 7.0), sharex=True)
    panels = ("Observed ($ thousand)", "Trend ($ thousand)", "Season (index)", "Residual (index)")
    for ax, s, t, c in zip(axes, (dm.observed, dm.trend, dm.seasonal, dm.resid), panels, (BLUE, ORANGE, AQUA, VIOLET)):
        v = s.values / 1000 if t.endswith("thousand)") else s.values
        ax.plot(s.index, v, color=c, marker="o" if t.startswith("Res") else None, ms=3)
        ax.set_ylabel(t, fontsize=8.5)
    axes[3].axhline(1, color=MUTED, lw=0.8)
    axes[3].xaxis.set_major_locator(mdates.YearLocator()); axes[3].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    save(fig, "ch05-decomposition.png")


def weekdays(dow):
    setup()
    fig, ax = plt.subplots(figsize=(6.6, 3.1))
    ax.bar(range(7), dow.values, color=[MUTED] * 4 + [BLUE, RED, VIOLET], width=0.62)
    ax.axhline(1, color=INK2, lw=0.9)
    for i, v in enumerate(dow.values):
        ax.text(i, v + 0.035, f"{v:.2f}", ha="center", fontsize=8.5, bbox=dict(facecolor=SURFACE, edgecolor="none", pad=0.6))
    ax.set_xticks(range(7)); ax.set_xticklabels(["Mon.", "Tue.", "Wed.", "Thu.", "Fri.", "Sat.", "Sun."])
    ax.set_ylabel("Weekday index")
    ax.set_title("Saturday sells twice as much as Sunday", loc="left")
    save(fig, "ch05-weekdays.png")


def incidents(z, real, threshold=3.5):
    setup()
    fig, ax = plt.subplots(figsize=(8.4, 3.5))
    ax.scatter(z.index, z.values, s=5, color=MUTED, alpha=0.8, label="one day")
    ax.axhline(threshold, color=ORANGE, lw=1, ls="--"); ax.axhline(-threshold, color=ORANGE, lw=1, ls="--")
    f = z[z.abs() > threshold]
    ax.scatter(f.index, f.values, s=26, color=ORANGE, label=f"flagged (|z| > {threshold})", zorder=3)
    v = z.reindex(real).dropna()
    ax.scatter(v.index, v.values, s=70, facecolors="none", edgecolors=RED, lw=1.4, label="real incident (truth)", zorder=4)
    ax.set_ylim(-9, 14); ax.set_ylabel("Gap to the model (robust z-score)"); ax.legend(loc="upper left", ncol=3, fontsize=8)
    ax.set_title("Only the incidents that stand out from the daily noise are flagged", loc="left")
    save(fig, "ch05-incidents.png")


def averages(j):
    setup()
    d = j.loc["2025-09-01":"2025-12-31", "revenue"] / 1000
    fig, ax = plt.subplots(figsize=(8.4, 3.7))
    ax.plot(d.index, d.values, color=MUTED, lw=0.9, label="day")
    ax.plot(d.index, d.rolling(7).mean(), color=BLUE, lw=2, label="7-day moving average")
    ax.plot(d.index, d.ewm(alpha=0.15).mean(), color=ORANGE, lw=2, label="exponential (α = 0.15)")
    ax.plot(d.index, d.rolling(28).mean(), color=VIOLET, lw=2, label="28-day moving average")
    ax.set_ylabel("$ thousand per day"); ax.legend(ncol=2, fontsize=8, loc="upper left")
    ax.set_title("The longer the window, the smoother the curve, and the later it reacts", loc="left")
    _month_axis(ax)
    save(fig, "ch05-moving-averages.png")


def forecasts(tr, te, F, names):
    setup()
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    ax.plot(tr.index, tr.values / 1000, color=MUTED, label="training (2023-2024)")
    ax.plot(te.index, te.values / 1000, color=INK2, lw=2.6, label="actual 2025")
    for name, c in zip(names, (ORANGE, BLUE, AQUA)):
        ax.plot(te.index, np.asarray(F[name]) / 1000, color=c, ls="--", marker="o", ms=3, label=name)
    ax.set_ylabel("$ thousand per month"); ax.legend(fontsize=8, loc="upper left")
    ax.set_title("All three methods underestimate 2025: the level rose more than the past trend", loc="left", fontsize=10.5)
    save(fig, "ch05-forecasts-2025.png")


def origins(tot):
    setup()
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    names = list(tot.columns)
    ax.boxplot([tot[c].values for c in names], orientation="horizontal", tick_labels=names, patch_artist=True, boxprops=dict(facecolor="#cde2fb", edgecolor=BLUE),
               medianprops=dict(color=RED), flierprops=dict(markersize=3, markerfacecolor=MUTED, markeredgecolor=MUTED))
    ax.axvline(0, color=INK2, lw=0.9)
    ax.set_xlabel("Error on the total of the next 28 days (% of actual; negative = underestimate)")
    ax.set_title("Forty-eight origins: the spread matters as much as the mean", loc="left")
    save(fig, "ch05-origins.png")


def horizon(tab):
    setup()
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    for name, c in zip(tab.columns, (MUTED, BLUE)):
        ax.plot(tab.index, tab[name].values, marker="o", color=c, label=name)
    ax.set_xlabel("Number of days forecast (cumulative horizon)"); ax.set_ylabel("Error on the total (%)")
    ax.legend(); ax.set_ylim(0, None)
    ax.set_title("Forecasting a sum over a longer period: the relative error falls\n(if the season is known)", loc="left", fontsize=10)
    save(fig, "ch05-horizon.png")


def effects(tab):
    setup()
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    y = np.arange(len(tab))[::-1]
    ax.errorbar(tab["estimate"], y, xerr=[tab["estimate"] - tab["low"], tab["high"] - tab["estimate"]], fmt="o", color=BLUE, capsize=4, label="estimate and 95% interval")
    ax.scatter(tab["truth"], y, marker="D", color=RED, zorder=4, label="built-in truth")
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels(tab.index); ax.set_xlabel("Effect on orders (%)")
    ax.legend(fontsize=8, loc="center right")
    ax.set_title("The regression recovers the promotion; advertising stays in the noise", loc="left")
    save(fig, "ch05-regression-effects.png")


def scenarios(m, hist, scen):
    setup()
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.plot(range(1, 13), hist[2023] / 1000, color=MUTED, marker="o", ms=3, label="2023")
    ax.plot(range(1, 13), hist[2024] / 1000, color=AQUA, marker="o", ms=3, label="2024")
    ax.plot(range(1, 13), hist[2025] / 1000, color=BLUE, marker="o", ms=3, lw=2.4, label="2025")
    pos = sorted(scen.values())
    ytxt = [pos[1] / 1000 + d for d in (-13, 0, 13)]
    ytxt = dict(zip(pos, ytxt))
    for (name, v), c in zip(scen.items(), (MUTED, ORANGE, RED)):
        ax.scatter([12.35], [v / 1000], color=c, s=40, zorder=4)
        ax.annotate(f"{name}: {v / 1000:.0f}", (12.35, v / 1000), xytext=(12.7, ytxt[v]), textcoords="data", fontsize=8.5, color=c, va="center",
                    arrowprops=dict(arrowstyle="-", color=c, lw=0.6, shrinkA=0, shrinkB=3))
    ax.set_xticks(range(1, 13)); ax.set_xticklabels(MONTHS); ax.set_xlim(0.7, 15.5); ax.set_ylim(55, 235)
    ax.set_ylabel("$ thousand per month"); ax.legend(loc="upper left", fontsize=8)
    ax.set_title("December 2026: three growth scenarios", loc="left")
    save(fig, "ch05-scenarios.png")
