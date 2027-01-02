## 3.2 Interpreting coefficients for non-specialists

A model that stays in a notebook has been of no use to anyone. The owner does not read regression tables: she wants a sentence, an order of magnitude, and an idea of how reliable it is. This section teaches you to translate coefficients into accurate sentences, to show them, to compare variables without abuse, and to avoid the wordings that make the model say what it does not say.

### 3.2.1 One sentence, three ingredients

A good sentence of interpretation contains **three** ingredients: the **effect** (how much?), its **uncertainty** (between what and what?), and its **conditions** (relative to what, with what else held equal?). For the promotion:

> "All else being equal (same day of the week, same month, same level of advertising, same weather, same trend), a promotion day goes with about **19% more orders**, that is, **5.7 more orders** per promotion day, with an uncertainty of between **4.2 and 7.1** orders (95% confidence interval)."

Going from the percentage to the number of orders takes a base: promotion days have 35.4 orders on average, which corresponds to 29.7 without the promotion; the difference is 5.7. For advertising, the sentence is different, because the interval contains zero:

> "The model does not detect an effect of advertising on the number of orders: \$1,000 more in weekly spend corresponds to +0.1% orders, with an uncertainty of −5.1% to +5.7%. Our data do not let us say whether the effect is zero or a few percent."

This is an honest sentence, and it is **useful**: it tells the owner that these data can neither justify the ad spend **nor** show that it is useless.

| Coefficient | What you say | What you do not say |
|---|---|---|
| Promotion: +19% | "A promotion day brings about 19% more orders, all else being equal" | "The promotion causes 19% more sales everywhere and always" |
| Advertising: +0.1% (−5.1; +5.7) | "No effect detected; an effect of a few percent is not ruled out" | "Advertising does not work" |
| Rain: −1.7% (−3.8; +0.5) | "Rainy days may be a little quieter; the effect, if there is one, is small" | "Rain has no effect" |
| Saturday: +46% | "For the same month and comparable conditions, a Saturday brings nearly 46% more orders than a Monday" | "We should stay open longer on Saturdays" |

```python hide
model_ci = model.conf_int()
mean_promo = days.loc[days["promo_active"] == 1, "order_count"].mean()
def extra_orders(beta): return mean_promo * (1 - 1 / np.exp(beta))
NUM("mean_promo", round(mean_promo, 1)); NUM("mean_promo_without", round(mean_promo / np.exp(model.params["promo_active"]), 1))
NUM("extra_promo", round(extra_orders(model.params["promo_active"]), 1)); NUM("extra_lo", round(extra_orders(model_ci.loc["promo_active", 0]), 1)); NUM("extra_hi", round(extra_orders(model_ci.loc["promo_active", 1]), 1))
```
<!--output-->
```text
NUM mean_promo 35.4
NUM mean_promo_without 29.7
NUM extra_promo 5.7
NUM extra_lo 4.2
NUM extra_hi 7.1
```

### 3.2.2 Points or percent? Relative effect, absolute effect, effect on revenue

Three confusions keep coming back.

**Relative or absolute.** "+19%" is a **relative** effect: it is worth 5.7 orders on a promotion day with 35 orders, but far less on a January day with 20 orders. Saying "+19%" requires stating the base; saying "+6 orders" requires stating which days you have in mind.

**Points or percent.** If the return rate goes from 6% to 8%, that is an increase of 2 percentage **points**, but of 33% **in relative terms** (Volume I, section 1.5.1). A regression coefficient on the logarithm is always relative; the coefficient of a linear regression on a rate is in points.

**Orders or revenue.** What the owner calls "paying off" is revenue, or even margin, not the number of orders. Let us redo the estimate on the day's revenue: there the promotion is worth +8.3%, instead of +19.2% for orders. Promotions bring customers in, but with discounts; in dollars, the effect of a promotion day is about **\$252** of extra revenue, with a very wide range, from \$23 to \$464 (leaving aside the effect on margin, which would have to be measured with the cost of the products: see chapter 9).

```python hide
mean_rev_promo = days.loc[days["promo_active"] == 1, "revenue"].mean()
extra_rev = mean_rev_promo * (1 - 1 / np.exp(model_rev.params["promo_active"]))
NUM("extra_rev", round(extra_rev, 0)); NUM("mean_rev_promo", round(mean_rev_promo, 0))
rev_lo, rev_hi = (mean_rev_promo * (1 - 1 / np.exp(v)) for v in ci_rev)
NUM("rev_lo", round(rev_lo, 0)); NUM("rev_hi", round(rev_hi, 0)); NUM("rev_lo_week", round(7 * rev_lo, 0)); NUM("rev_hi_week", round(7 * rev_hi, 0))
NUM("extra_days", 7); NUM("extra_rev_week", round(7 * extra_rev, 0))
```
<!--output-->
```text
NUM extra_rev 252.0
NUM mean_rev_promo 3300.0
NUM rev_lo 23.0
NUM rev_hi 464.0
NUM rev_lo_week 163.0
NUM rev_hi_week 3251.0
NUM extra_days 7
NUM extra_rev_week 1763.0
```

Here is the answer, in numbers, to the owner's decision (three weeks of promotion in January rather than two): **one more week of promotion**, that is, 7 days, represents about \$1,763 of extra revenue (from \$163 to \$3,251 according to the interval), **provided** that January days behave like the promotion days of the whole dataset (a strong assumption) and that the promotion does not merely bring forward purchases that would have taken place later, and before looking at margin. It is an order of magnitude, not a forecast.

### 3.2.3 Showing the effects

A table of coefficients is a poor medium. Two charts say what matters.

**The effect plot** shows, for each variable of interest, the estimate and its confidence interval, on the same scale (in percent), with a vertical line at zero. You see at a glance what is detected (the interval does not touch zero) and what is not. **The marginal effect plot** shows what the model predicts when **a single** variable changes, the others staying as they are: here, the average number of orders per day as a function of weekly ad spend.

![Left, estimated effects as a percentage of orders, with 95% confidence intervals (orange dot: the interval contains zero). Right, mean orders per day predicted by the model according to weekly ad spend, with the uncertainty band.](figures/ch03-effects.png)

```python hide
rng3 = np.random.default_rng(42)
eff_names = [("Promotion", "promo_active", 1), ("Rain (day > 1 mm)", "rainy_day", 1), ("Advertising, per $1,000 a week", "weekly_ads", 1), ("Saturday (vs. Monday)", "C(weekday)[T.6]", 1),
            ("Sunday (vs. Monday)", "C(weekday)[T.7]", 1), ("One more year", "t", 1)]
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [1.15, 1]})
for i, (lab, key_, _) in enumerate(eff_names[::-1]):
    est, lo_, hi_ = O.pct(model.params[key_]), O.pct(model_ci.loc[key_, 0]), O.pct(model_ci.loc[key_, 1])
    axs[0].plot([lo_, hi_], [i, i], color=BLUE, lw=2); axs[0].plot(est, i, "o", color=BLUE if lo_ > 0 or hi_ < 0 else ORANGE, ms=6)
axs[0].set_yticks(range(len(eff_names))); axs[0].set_yticklabels([n[0] for n in eff_names[::-1]], fontsize=8)
axs[0].axvline(0, color=INK2, lw=0.9); axs[0].set_xlabel("Effect on orders (%), 95% interval"); axs[0].set_title("Estimated effects", loc="left", fontsize=10)
vals = np.linspace(0.7, 3.7, 30)        # only the spend levels actually observed: no extrapolation
cov_b = model.cov_params().values; beta = model.params.values
draws = rng3.multivariate_normal(beta, cov_b, 300)
iads = model.model.exog_names.index("weekly_ads")
def mean_predicted(b, v):
    Xv = model.model.exog.copy(); Xv[:, iads] = v          # only advertising changes, everything else stays the same
    return np.exp(Xv @ b).mean()
center = np.array([mean_predicted(beta, v) for v in vals])
band = np.array([[mean_predicted(b, v) for v in vals] for b in draws])
axs[1].fill_between(vals, np.percentile(band, 2.5, axis=0), np.percentile(band, 97.5, axis=0), color=BLUE, alpha=0.2)
axs[1].plot(vals, center, color=BLUE, lw=1.8); axs[1].set_ylim(25, 45)
axs[1].set_xlabel("Ad spend of the last 7 days ($ thousand)"); axs[1].set_ylabel("Orders per day"); axs[1].set_title("Marginal effect of advertising", loc="left", fontsize=10)
fig.savefig("figures/ch03-effects.png", dpi=200, bbox_inches="tight"); plt.close(fig)
NUM("marg_low", round(center[0], 1)); NUM("marg_high", round(center[-1], 1)); NUM("marg_lo_high", round(np.percentile(band, 2.5, axis=0)[-1], 1)); NUM("marg_hi_high", round(np.percentile(band, 97.5, axis=0)[-1], 1))
NUM("marg_v_low", round(vals[0], 1)); NUM("marg_v_high", round(vals[-1], 1))
```
<!--output-->
```text
NUM marg_low 32.8
NUM marg_high 32.9
NUM marg_lo_high 29.2
NUM marg_hi_high 37.2
NUM marg_v_low 0.7
NUM marg_v_high 3.7
```

On the right, the curve is almost **flat**: from \$0.7 thousand to \$3.7 thousand of weekly spend, mean orders go from 32.8 to 32.9 a day, and the uncertainty band at the right edge (29.2 to 37.2) covers an increase as well as a decrease. Showing this band to the owner is worth more than a long speech: the model has no answer about advertising.

> 💡 **Intuition.** Effect plots make visible something that tables hide: a "non-significant" effect is not a zero effect, it is an **interval that contains zero**, and its width matters. An interval running from −5% to +6% does not say "zero"; it says "we do not know". A narrow interval, like that of rain, says more: if there is an effect, it is small.

### 3.2.4 Comparing variables: standardization and importance

"Which variable matters most?" is a natural question. The trap is that coefficients **cannot** be compared directly, because the units differ: a coefficient for the promotion (0 or 1) and a coefficient for advertising (per thousand dollars) do not measure the same "step".

A first approach is to **standardize**: measure the effect of one standard deviation of the variable. Weekly ad spend has a standard deviation of \$0.68 thousand (between \$0.7 thousand and \$3.7 thousand); one standard deviation of advertising corresponds to +0.1% orders. This is no more telling than the coefficient per thousand dollars, but it allows a comparison with the standard deviation of another continuous variable.

A second approach measures the **contribution of each variable to the explained variance**: by how much does $R^2$ fall when the variable or the group of variables (day of the week, month, and so on) is removed from the model?

![Drop in the model's R2 when each group of variables is removed.](figures/ch03-importance.png)

```python hide
def r2_without(removed):
    fm = O.FORMULA
    for term in removed:
        fm = fm.replace(" + " + term, "").replace(term + " + ", "")
    return smf.ols(fm, data=days).fit().rsquared
groups = {"day of the week": ["C(weekday)"], "month": ["C(month)"], "trend (t)": ["t"], "promotion": ["promo_active"], "advertising": ["weekly_ads"], "rain": ["rainy_day"]}
r2_full = smf.ols(O.FORMULA, data=days).fit().rsquared
drop = {k: r2_full - r2_without(v) for k, v in groups.items()}
fig, ax = plt.subplots(figsize=(6.6, 3.2))
ks = list(drop)[::-1]
ax.barh(ks, [drop[k] * 100 for k in ks], color=[BLUE if k in ("promotion",) else MUTED for k in ks])
for i, k in enumerate(ks):
    ax.text(drop[k] * 100 + 0.4, i, f"{drop[k] * 100:.1f} pts", va="center", fontsize=8)
ax.set_xlabel("Drop in R2, in points, when the variable is removed"); ax.set_title("What explains the variability of orders?", loc="left")
fig.savefig("figures/ch03-importance.png", dpi=200, bbox_inches="tight"); plt.close(fig)
for k, name in [("day of the week", "day"), ("month", "month"), ("trend (t)", "trend"), ("promotion", "promo"), ("advertising", "ads"), ("rain", "rain")]:
    NUM(f"imp_{name}", round(drop[k] * 100, 1))
NUM("ads_sd_pct", round(O.pct(model.params["weekly_ads"] * days["weekly_ads"].std()), 1))
```
<!--output-->
```text
NUM imp_day 32.1
NUM imp_month 15.2
NUM imp_trend 1.9
NUM imp_promo 1.4
NUM imp_ads 0.0
NUM imp_rain 0.0
NUM ads_sd_pct 0.1
```

The **day of the week** alone explains 32 points of $R^2$, the month 15, the trend 2, the promotion 1, advertising and rain almost nothing. Should we conclude that the promotion is "not very important"? No, and that is the lesson of this section: **importance for explaining variance is not a lever for action**. The day of the week explains a lot of the variation, but you cannot switch it on; the promotion explains little of it because it concerns only 153 days out of 1,090, but it is **the** variable that the owner can decide on. For a decision, look at the **effect of the variable you can control**, with its interval, not at its rank in a league table of importance.

> ⚠️ **Pitfall.** Rankings of importance depend on the **variability** of each variable in the data (a variable that hardly varies explains little) and on the **method** when variables are linked to one another (what advertising and the month explain in common is credited to neither of them here), and they say nothing about **causation**. Use them to understand the structure of the model, not to rank actions.

### 3.2.5 Wordings to avoid

Here are the sentences you will hear most often, and their corrected version.

| Faulty wording | Why it is faulty | Correct version |
|---|---|---|
| "The promotion **causes** 19% of orders." | A regression on observational data measures an association, adjusted for the variables included: forgotten factors may remain. | "On comparable days, promotion days have 19% more orders." |
| "The rain coefficient is small, **so rain does not matter**." | An interval that contains zero says "uncertain", not "zero". And the effect is offset between channels. | "No net effect of rain detected; it may be small." |
| "p < 0.05: **the effect is important**." | The p-value says whether the effect can be told apart from chance, not whether it is large. | "The effect is X%, with an interval from … to …." |
| "$R^2$ of 78%: **the model is excellent for predicting**." | $R^2$ is calculated on the data used for fitting; it says nothing about the error made on new days. | "On 2025, which the model has not seen, the average error is 4.4 orders a day." |
| "Every dollar of advertising brings in 0.06 orders." | This is the coefficient of the model with no controls (section 3.1.2), where the season hides inside advertising. | "After controlling for the season, we do not detect an effect of advertising." |
| "All else being equal, a promotion on a Sunday…" | If the combination does not exist in the data (or hardly), the model extrapolates. | Check that comparable days exist before projecting. |

### 3.2.6 Presenting the model to the owner in five lines

Here is what you can write to her, without a single technical term, with the numbers calculated above. Each of the five lines answers a question she is asking herself.

> **Subject: what 3 years of sales say about promotions and advertising.**
> 1. **Promotion**: on comparable days (same day of the week, same month, same trend), a promotion day brings about 19% more orders, that is, 6 a day, with a range of 4 to 7.
> 2. **Revenue**: because of the discounts, the effect on revenue is smaller (+8%), that is, about \$252 per promotion day, and poorly known (between \$23 and \$464); the margin remains to be checked.
> 3. **Advertising**: our data do not let us detect an effect; a deliberate experiment (changing the spend at random over a number of weeks) would be needed to settle the question.
> 4. **Calendar**: the day of the week and the month weigh far more than everything else; a Saturday brings nearly 46% more orders than a Monday.
> 5. **Reliability**: as a forecast, the model is off by 4.4 orders a day on average in 2025, that is, 13%; this is useful for planning, not for steering day by day.

> ✅ **Key takeaways.**
> - A sentence of interpretation contains the **effect**, its **uncertainty**, and its **conditions**.
> - An interval that contains zero says "**we do not know whether there is an effect**", not "zero"; its width says how large the effect could be.
> - Distinguish **relative from absolute**, **points from percent**, **orders from revenue**.
> - Show **effect plots** with their intervals rather than tables.
> - **Importance for the variance** is not a **lever for action**.
> - Avoid "causes", "does not matter", "significant, therefore important": a regression on observational data does not establish causation.

> 📒 **Practice.** Workbook, chapter 3: application 3.6 and exercises 3.11 and 3.12.
