## 5.2 Life insurance mathematics

A life table gives probabilities; a life insurance contract gives **cash flows** that depend on the insured being alive or dead. This section connects the two: we compute what a sum paid on death and an annuity paid as long as the insured lives are worth today, we derive the **premium** from the equivalence principle, then the **reserve** that the insurer must hold during the contract, and we measure how sensitive these figures are to two assumptions that change from one year to the next: the discount rate and the table.

```python hide
I = 0.02                                         # technical rate for illustration (never a market rate)
V_, D_ = 1 / (1 + I), I / (1 + I)
qF80 = extend(q_from_m(tab[("F", 1980)]), P_GM)
qFins = extend(q_from_m(0.75 * tab[("F", 2019)]), P_GM)       # insured: 75% of the population rate (section 5.1.5)
AF, aF = actuarial_values(qF19, I)
AM, aM = actuarial_values(qM19, I)


def premium_per_1000(q, x, n=None):
    """annual level premium for a sum insured of $1,000: n-year term (n given) or whole life (n=None)"""
    A, a = actuarial_values(q, I)
    if n is None:
        return 1000 * A[x] / a[x]
    At, at = term_values(q, I, x, n)
    return 1000 * At / at


# example by hand: 3-year term at age 60, rounded q 0.013 / 0.014 / 0.015
qq = np.array([0.013, 0.014, 0.015])
pp = np.cumprod(np.r_[1, 1 - qq[:-1]])
A3 = sum(V_ ** (k + 1) * pp[k] * qq[k] for k in range(3))
a3 = sum(V_ ** k * pp[k] for k in range(3))
NUM("A3", round(A3, 6)); NUM("a3", round(a3, 6)); NUM("sum3", round(100000 * A3, 1)); NUM("P3", round(100000 * A3 / a3, 1))
assert abs(100000 * A3 - 3978.2) < 0.1 and abs(a3 - 2.90304) < 1e-4 and abs(100000 * A3 / a3 - 1370.4) < 0.1
NUM("d_i", round(D_, 6)); NUM("v_i", round(V_, 6))
NUM("A65", round(AF[65], 4)); NUM("a65", round(aF[65], 3)); NUM("id65", round(AF[65] - (1 - D_ * aF[65]), 12))
assert abs(AF[65] - (1 - D_ * aF[65])) < 1e-12 and np.allclose(AF, 1 - D_ * aF, atol=1e-10)
NUM("A30", round(AF[30], 4)); NUM("a30", round(aF[30], 3)); NUM("A50", round(AF[50], 4)); NUM("a50", round(aF[50], 3))
NUM("A40", round(AF[40], 4)); NUM("a40", round(aF[40], 3)); NUM("A60", round(AF[60], 4)); NUM("a60", round(aF[60], 3))
```
<!--output-->
```text
NUM A3 0.039782
NUM a3 2.903039
NUM sum3 3978.2
NUM P3 1370.4
NUM d_i 0.019608
NUM v_i 0.980392
NUM A65 0.7519
NUM a65 12.653
NUM id65 -0.0
NUM A30 0.415
NUM a30 29.833
NUM A50 0.5964
NUM a50 20.586
NUM A40 0.5001
NUM a40 25.494
NUM A60 0.7001
NUM a60 15.297
```

### 5.2.1 Discounting: what a future dollar is worth

A dollar paid in one year is worth less today than a dollar paid right away, because the money could be invested. With an annual interest rate $i$, the **present value** of a dollar paid in $n$ years is $v^n$, where $v = 1/(1+i)$ is the **discount factor**. We also define the rate of discount $d = 1 - v = i\,v$ and the force of interest $\delta = \ln(1+i)$. With $i=2\%$, we have $v=0.980392$ and $d=0.019608$: these are **rates for illustration**, chosen to keep the calculations readable, not market rates (the technical rate of a real contract is set by prudential rules and by the financial environment).

In life insurance, a cash flow is also **random**: we pay it only if the insured is alive (annuity) or only if they die (death benefit). The **actuarial present value** is the expected value of the present value of these flows: for each possible flow, we multiply its discounted amount by its probability.

Here is the simplest calculation by hand: a **3-year term insurance** taken out at age 60, which pays a sum of \$100,000 at the end of the year of death if death occurs within 3 years, with the rounded probabilities $q_{60}=0.013$, $q_{61}=0.014$, $q_{62}=0.015$ and $i=2\%$. There are three ways to pay: dying at 60, at 61 or at 62. The probabilities of these three events are $q_{60}$, $p_{60}q_{61}$ and $p_{60}p_{61}q_{62}$ (one must survive until the year of death), and the sums are paid in 1, 2 and 3 years respectively:

$$
A^{1}_{60:\overline{3}|} = v\,q_{60} + v^2\,p_{60}q_{61} + v^3\,p_{60}p_{61}q_{62}
= 0.012745 + 0.013281 + 0.013756 = 0.039782 .
$$

The \$100,000 benefit therefore has an actuarial value of **\$3,978.2**: this is the **pure single premium** of the contract, the sum which, paid today, would be enough to pay the claims on average. If the customer prefers to pay every year, in advance and for as long as they are alive, we first compute the present value of a **temporary annuity** of \$1 per year paid at the start of each year while the insured is alive:

$$
\ddot a_{60:\overline{3}|} = 1 + v\,p_{60} + v^2\,p_{60}p_{61} = 1 + 0.96765 + 0.93539 = 2.90304 .
$$

The annual premium $P$ must satisfy the **equivalence** "present value of premiums = present value of benefits", that is, $P\times 2.90304 = 3{,}978.2$ and $P = 3{,}978.2/2.90304 = $ **\$1,370.4 per year**. The calculation is checked in hidden code. That is the whole principle: the rest of the section applies it to longer horizons, replacing the three hand-picked probabilities with the table.

> 💡 **Intuition.** A premium is an **average price**, computed as if we knew the probabilities. Each individual customer will pay more or less than their actual cost; it is pooling (the law of large numbers) that makes the operation sustainable for the insurer. What the law of large numbers does not solve is the error on the probabilities themselves (section 5.3.4).

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.5.

### 5.2.2 Death benefit and life annuity

Let us extend the calculation of the previous section to the whole life of the insured. Write ${}_kp_x$ for the probability of surviving $k$ years from age $x$; the benefit of \$1 paid at the end of the year of death (**whole life insurance**) and the annuity of \$1 per year paid in advance while the insured is alive (**life annuity**) have the actuarial values

$$
A_x = \sum_{k\ge 0} v^{k+1}\; {}_kp_x\, q_{x+k},
\qquad
\ddot a_x = \sum_{k\ge 0} v^{k}\; {}_kp_x .
$$

These sums are computed backward along the table, since each value can be written from that of the next age:

$$
A_x = v\,q_x + v\,p_x\,A_{x+1},
\qquad
\ddot a_x = 1 + v\,p_x\,\ddot a_{x+1},
$$

with, at the closing age $\omega$ where $q_\omega = 1$, $A_\omega = v$ and $\ddot a_\omega = 1$ (the last payment is made once, then nothing more). The first recursion reads: "either I die this year, and the benefit is paid (discounted); or I survive, and I start again from $A_{x+1}$".

> 📐 **Relation between death benefit and annuity: $A_x = 1 - d\,\ddot a_x$.** Write $p_k = {}_kp_x$ for short, with $p_0=1$ and $q_{x+k}\,p_k = p_k - p_{k+1}$. Then
> $$A_x=\sum_{k\ge0}v^{k+1}(p_k-p_{k+1}) = v\sum_{k\ge0}v^kp_k - \sum_{k\ge0}v^{k+1}p_{k+1}.$$
> The first term equals $v\,\ddot a_x$. The second, setting $j=k+1$, equals $\sum_{j\ge1}v^jp_j=\ddot a_x - 1$. Hence $A_x = v\,\ddot a_x - \ddot a_x + 1 = 1-(1-v)\ddot a_x = 1 - d\,\ddot a_x$. $\square$
> The interpretation: a sum paid on death and a life annuity are two sides of the same thing. Knowing one gives the other, and the premiums of a portfolio of death insurance and annuities can be computed from a single quantity.

Let us apply this to the 2019 table for women, closed at age 120, with $i=2\%$:

```python
A, a = actuarial_values(qF19, I)                # A_x and ä_x for all ages, by backward recursion
for x in (30, 40, 50, 60, 65):
    print(f"age {x}:  A_x = {A[x]:.4f}   ä_x = {a[x]:.3f}   1 - d·ä_x = {1 - D_ * a[x]:.4f}")
```
<!--output-->
```text
age 30:  A_x = 0.4150   ä_x = 29.833   1 - d·ä_x = 0.4150
age 40:  A_x = 0.5001   ä_x = 25.494   1 - d·ä_x = 0.5001
age 50:  A_x = 0.5964   ä_x = 20.586   1 - d·ä_x = 0.5964
age 60:  A_x = 0.7001   ä_x = 15.297   1 - d·ä_x = 0.7001
age 65:  A_x = 0.7519   ä_x = 12.653   1 - d·ä_x = 0.7519
```

At age 65, a sum of \$1 paid on death is worth \$0.7519 today and an annuity of \$1 per year paid in advance is worth \$12.653: in other words, the annuity is worth about twelve and a half years of payments, once discounted and weighted by survival. The last column, computed from the annuity, **recovers** $A_x$ up to rounding (the gap is below $10^{-10}$ at every age: this is the identity proved above).

The two quantities move in opposite directions with age: the older the insured, the closer the death benefit is to 1 (death is near) and the less the annuity costs (few years are left to pay). The figure shows both curves for the two sexes; the gap between men and women is that of their tables: the annuity of a man aged 65 costs less than that of a woman, his death benefit more.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.8))
xs = np.arange(20, 100)
ax[0].plot(xs, AF[xs], color=BLUE, lw=1.8, label="women"); ax[0].plot(xs, AM[xs], color=ORANGE, lw=1.8, label="men")
ax[0].set_xlabel("age"); ax[0].set_ylabel("death benefit $A_x$ (for \\$1)")
ax[0].legend(frameon=False, fontsize=9, loc="lower right")
ax[1].plot(xs, aF[xs], color=BLUE, lw=1.8); ax[1].plot(xs, aM[xs], color=ORANGE, lw=1.8)
ax[1].set_xlabel("age"); ax[1].set_ylabel("life annuity $\\ddot a_x$ (for \\$1 per year)")
fig.tight_layout(); fig.savefig("figures/ch05-actuarial-values.png", dpi=200, bbox_inches="tight"); plt.close(fig)
NUM("a65M", round(aM[65], 3)); NUM("A65M", round(AM[65], 4))
assert aM[65] < aF[65] and AM[65] > AF[65]
```
<!--output-->
```text
NUM a65M 11.353
NUM A65M 0.7774
```

![Actuarial value of a death benefit of \$1 (left) and of a life annuity of \$1 per year paid in advance (right), by age, at 2% and with the 2019 table: women in blue, men in orange. Simulated data.](figures/ch05-actuarial-values.png)

At age 65, a woman's annuity is worth 12.653 and a man's 11.353 (for \$1 per year); the death benefit is worth 0.7519 for a woman and 0.7774 for a man.

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.6.

### 5.2.3 Premiums: the equivalence principle

**Equivalence principle.** At issue, the actuarial value of the premiums the customer will pay must equal that of the benefits the insurer will pay:

$$
\mathbb E[\text{PV of premiums}] = \mathbb E[\text{PV of benefits}] .
$$

If the premium is paid all at once (**single premium**), it is simply the actuarial value of the benefits: $\Pi = C\,A_x$ for a sum insured $C$ in whole life insurance. If it is paid every year, in advance, as long as the insured is alive and the contract runs (**level premium**), it is the actuarial value of the benefits divided by that of the premium annuity:

$$
P = \frac{C\,A^{1}_{x:\overline{n}|}}{\ddot a_{x:\overline{n}|}} \quad\text{(} n \text{-year term)}, \qquad
P = \frac{C\,A_x}{\ddot a_x} \quad\text{(whole life)} .
$$

The premium obtained this way is the **pure premium**: it covers the average cost of mortality, nothing else. The **gross premium** adds the loadings (acquisition and administration expenses, safety and profit margin), often expressed as a percentage of the premium or of the sum insured.

The next table gives, for a sum insured of \$1,000, the annual pure premium of a 20-year term insurance and of a whole life insurance, at ages 30, 40, 50 and 60, for both sexes (2019 population table, $i=2\%$).

```python hide-code
rows = []
for x in (30, 40, 50, 60):
    rows.append((x, premium_per_1000(qF19, x, 20), premium_per_1000(qM19, x, 20), premium_per_1000(qF19, x), premium_per_1000(qM19, x)))
print(pd.DataFrame(rows, columns=["age", "20-year term F", "20-year term M", "whole life F", "whole life M"]).round(2).to_string(index=False))
```
<!--output-->
```text
 age  20-year term F  20-year term M  whole life F  whole life M
  30            1.74            2.26         13.91         15.19
  40            4.59            5.90         19.62         21.58
  50           12.31           16.04         28.97         32.43
  60           32.46           40.82         45.76         52.26
```

```python hide
NUM("p30", round(premium_per_1000(qF19, 30, 20), 3)); NUM("p60", round(premium_per_1000(qF19, 60, 20), 3))
NUM("pv40", round(premium_per_1000(qF19, 40), 3)); NUM("pv60", round(premium_per_1000(qF19, 60), 3))
NUM("rat_p60_p30", round(premium_per_1000(qF19, 60, 20) / premium_per_1000(qF19, 30, 20), 1))
NUM("ratio_mf60", round(premium_per_1000(qM19, 60, 20) / premium_per_1000(qF19, 60, 20), 2))
```
<!--output-->
```text
NUM p30 1.738
NUM p60 32.462
NUM pv40 19.617
NUM pv60 45.763
NUM rat_p60_p30 18.7
NUM ratio_mf60 1.26
```

The table is instructive. For women, the 20-year term insurance costs \$1.74 per year for \$1,000 at age 30 and \$32.46 at age 60: **19 times more**, because mortality grows exponentially. Whole life insurance, which is certain to pay one day, is much more expensive at age 30 than term insurance (since the premium finances a sum that will actually be paid), but the relative gap narrows with age. Men pay more than women: at age 60, their term premium is 1.26 times that of a woman.

> ⚠️ **Pricing by sex: a regulatory point.** The figures above price men and women differently because **their tables differ**. In some jurisdictions, the use of sex as a rating factor is prohibited or restricted: pricing then uses a single table, which shifts a cost from one population to the other. This is a matter of local rules, which this volume does not settle: always check the law in force.

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.5.

### 5.2.4 Policy reserves

With a level premium, the customer pays **too much** at the beginning (since mortality is still low) and **not enough** at the end (since it has become high): the surplus of the early years is set aside to cover the deficit of the later ones. This reserve, which the insurer must build up and keep on its balance sheet at every moment of the contract, is the **policy reserve**. With the **prospective method**, it is the difference between what remains to be paid to the insured and what remains to be received from them:

$$
{}_tV = C\,A^{1}_{x+t:\overline{n-t}|} - P\,\ddot a_{x+t:\overline{n-t}|} \qquad (\text{at age } x+t, \text{ just before the premium due at } t).
$$

With the **retrospective method**, it is the accumulation of the past: the premiums received, accumulated at rate $i$ and with survival ("spread over the insured who are still there"), minus the claims paid, accumulated in the same way:

$$
{}_tV = \frac{1}{{}_tp_x}\left[P\sum_{k=0}^{t-1}(1+i)^{t-k}\,{}_kp_x \;-\; C\sum_{k=0}^{t-1}(1+i)^{t-k-1}\,{}_kp_x\,q_{x+k}\right].
$$

> 📐 **The two methods agree (sketch).** By construction (equivalence), the actuarial value of the benefits minus that of the premiums, over the whole term of the contract, is zero. Cut this term in two at time $t$. The future part, seen from $t$ for an insured still alive, equals ${}_tV$ (this is the prospective definition). The past part, seen from $t$ (accumulated at rate $i$ and with survival, that is, divided by ${}_tp_x$), equals "claims paid minus premiums received", which is the opposite of the retrospective expression; since the two parts add up to zero, the two expressions are equal. They remain so only **if the technical basis (table, rate) is the same from start to finish**: if we change the table during the contract, the two methods diverge.

For a 20-year term insurance taken out at age 40 for a sum insured of \$100,000, the annual pure premium is 100 × the premium per thousand, that is, about \$459.5, and the reserve follows a hump-shaped curve: positive, growing at first, then brought back to zero at maturity (the contract leaves nothing more to pay).

```python hide
C_, X_, N_ = 100000.0, 40, 20
A_t, a_t = term_values(qF19, I, X_, N_)
P_ = C_ * A_t / a_t
V = np.array([prospective_reserve(qF19, I, X_, N_, C_, P_, t) for t in range(N_ + 1)])
# retrospective method
def retro(t):
    kp = np.cumprod(np.r_[1.0, 1 - qF19[X_:X_ + t]])        # {}_k p_x for k=0..t
    acc = sum(P_ * (1 + I) ** (t - k) * kp[k] for k in range(t)) - sum(C_ * (1 + I) ** (t - k - 1) * kp[k] * qF19[X_ + k] for k in range(t))
    return acc / kp[t]
V_retro = np.array([retro(t) for t in range(N_ + 1)])
assert np.allclose(V, V_retro, atol=1e-6), np.abs(V - V_retro).max()
# Thiele's recursion in discrete time: (V_t + P)(1+i) = q S + p V_{t+1}
for t in range(N_):
    assert abs((V[t] + P_) * (1 + I) - (qF19[X_ + t] * C_ + (1 - qF19[X_ + t]) * V[t + 1])) < 1e-6
assert abs(V[0]) < 1e-6 and abs(V[N_]) < 1e-6
NUM("P40", round(P_, 1)); NUM("p40_per_1000", round(1000 * A_t / a_t, 2)); t_peak = int(np.argmax(V)); NUM("t_peak", t_peak); NUM("V_peak", round(V.max(), 1)); NUM("V10", round(V[10], 1))
NUM("method_gap", f"{np.abs(V - V_retro).max():.1e}")
fig, ax = plt.subplots(figsize=(8.0, 3.8))
ax.plot(np.arange(N_ + 1), V, color=BLUE, lw=2.0, marker="o", ms=3.5)
ax.set_xlabel("years elapsed $t$"); ax.set_ylabel("policy reserve ${}_tV$ (\\$)")
ax.set_xticks(range(0, N_ + 1, 5)); ax.text(0.6, V.max() * 0.93, f"maximum: ${V.max():,.0f} in year {t_peak}", fontsize=9, color=INK2)
fig.savefig("figures/ch05-reserve.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM P40 459.5
NUM p40_per_1000 4.59
NUM t_peak 11
NUM V_peak 2213.7
NUM V10 2174.3
NUM method_gap 8.1e-12
```

![Policy reserve of a 20-year term insurance taken out at age 40, sum insured of \$100,000 and pure level premium, as a function of the number of years elapsed (2019 table, i = 2%).](figures/ch05-reserve.png)

The reserve reaches \$2,214 in year 11, about 2.2% of the sum insured, then falls back toward zero. This is not an accounting detail: it is money that, **at every moment**, belongs in practice to the insured and that the insurer must be able to back with assets (chapter 7 on asset-liability matching). The hidden code checks that the two methods give the same values (maximum gap of the order of 8.1e-12), that the reserve is zero at the start and at the end, and that **Thiele's recursion** in discrete time, $(\,{}_tV+P)(1+i) = q_{x+t}\,C + p_{x+t}\,{}_{t+1}V$, holds at every step: "what I hold at the start of the year, plus the premium, with interest, pays the possible claim and funds next year's reserve for the survivors".

> 🧭 **Going further: Thiele in continuous time.** In continuous time, the same relation becomes Thiele's differential equation, $\dfrac{d\,{}_tV}{dt} = \delta\,{}_tV + P - \mu_{x+t}\,\big(C - {}_tV\big)$: the reserve grows with interest and premiums and shrinks by the **sum at risk** $C - {}_tV$ multiplied by the force of mortality. The way it reads, "the reserve is funded by the gap between the premium and the cost of risk", helps to understand savings contracts, which we do not cover.

> ⚠️ **What this reserve leaves out.** We assumed that all the insured stay until the end of the contract. In practice, **surrenders** and **lapses** (choices of the customer) play a central role in life insurance savings products, and future expenses were not counted. A real reserve includes the best estimate of the cash flows, with these elements, and a risk margin (chapter 4, section 4.2).

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercise 5.8.

### 5.2.5 Sensitivity: technical rate, table and longevity

A premium or a reserve depends on two assumptions **that age**. Let us measure their influence on two opposite contracts: a 20-year term insurance at age 40 (the risk is that the insured dies) and a life annuity at age 65 (the risk is that they live a long time).

```python hide-code
def contract_costs(q, i=I):
    """(annual premium per $1,000 of a 20-year term at age 40; cost of an annuity of $1,000 a year at age 65)"""
    At, at = term_values(q, i, 40, 20)
    return 1000 * At / at, 1000 * actuarial_values(q, i)[1][65]
res = pd.DataFrame({"1980 table": contract_costs(qF80), "2019 table": contract_costs(qF19), "insured (0.75 × 2019)": contract_costs(qFins)},
                   index=["term premium", "annuity cost"]).T
res.columns = ["20-year term at age 40: annual premium per $1,000", "life annuity at age 65: cost of $1,000 a year"]
print(res.round(1).rename(columns=lambda c: c.split(": ")[0] + " ($)" if "term" in c else "annuity at age 65 ($)").to_string())
```
<!--output-->
```text
                       20-year term at age 40 ($)  annuity at age 65 ($)
1980 table                                    8.2                10947.6
2019 table                                    4.6                12652.9
insured (0.75 × 2019)                         3.5                14079.7
```

```python hide
r80, r19, ra = contract_costs(qF80), contract_costs(qF19), contract_costs(qFins)
NUM("var_term_abs", round(100 * (1 - r19[0] / r80[0]))); NUM("var_annuity", round(100 * (r19[1] / r80[1] - 1), 1)); NUM("annuity_shortfall", round(100 * (1 - r80[1] / r19[1]), 1))
NUM("var_term_ins_abs", round(100 * (1 - ra[0] / r19[0]))); NUM("var_annuity_ins", round(100 * (ra[1] / r19[1] - 1), 1))
assert r19[0] < r80[0] and r19[1] > r80[1] and ra[0] < r19[0] and ra[1] > r19[1]
for ii in (0.01, 0.02, 0.03):
    NUM(f"annuity_i{int(round(ii * 100))}", round(contract_costs(qF19, ii)[1]))
    NUM(f"term_i{int(round(ii * 100))}", round(contract_costs(qF19, ii)[0], 2))
c1, c3 = contract_costs(qF19, 0.01), contract_costs(qF19, 0.03)
assert abs(c3[1] / c1[1] - 1) > abs(c3[0] / c1[0] - 1)
NUM("sens_annuity", round(100 * (1 - c3[1] / c1[1]))); NUM("sens_term", round(100 * (1 - c3[0] / c1[0])))
NUM("V_peak_pct", round(100 * V.max() / C_, 1))
```
<!--output-->
```text
NUM var_term_abs 44
NUM var_annuity 15.6
NUM annuity_shortfall 13.5
NUM var_term_ins_abs 25
NUM var_annuity_ins 11.3
NUM annuity_i1 13720
NUM term_i1 4.78
NUM annuity_i2 12653
NUM term_i2 4.59
NUM annuity_i3 11723
NUM term_i3 4.42
NUM sens_annuity 15
NUM sens_term 8
NUM V_peak_pct 2.2
```

The table is read in two steps. **From one table to the other**, the two contracts move in **opposite directions**. Between 1980 and 2019 mortality fell: the term insurance became 44% cheaper, while the annuity costs 15.6% more, because it will be paid for longer. Using the 1980 table to price an annuity in 2019 would therefore have **underestimated** its cost by 13.5% (\$1,705 missing out of \$12,653): that is longevity risk in one sentence.

**From the population to the insured**, moving to the mortality of people with death cover (0.75 × the 2019 table, section 5.1.5) lowers the term premium by 25% and **raises** the cost of the annuity by 11.3%: the same selection that makes death insurance cheaper makes annuities more expensive. This is why insurers use **separate** tables for the two types of contract, and why medical selection makes no sense for annuities (we tend to see the opposite: customers who know they are in good health buy annuities).

**The technical rate** acts differently, because the flows are far away. When it goes from 1% to 2% and then to 3%, the cost of an annuity of \$1,000 per year at age 65 goes from \$13,720 to \$12,653 and then to \$11,723, and the annual premium per thousand of the term insurance from \$4.78 to \$4.59 and then to \$4.42. Between 1% and 3%, the annuity falls by 15% and the term insurance by 8%: **the more distant the flow, the more discounting matters**.

> 🧪 **A natural hedge.** A mutual insurer that holds both death contracts and annuities enjoys a partial hedge: if mortality falls faster than expected, it loses on the annuities and gains on the death contracts. The hedge remains imperfect, because the ages and the amounts do not match. Chapters 6 (reinsurance) and 7 (asset-liability) discuss how such a balance is managed.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercise 5.7.

> ✅ **Key takeaways (5.2).**
> - The actuarial value of a flow is its discounted amount, weighted by its probability. $A_x = \sum v^{k+1}{}_kp_x q_{x+k}$ and $\ddot a_x=\sum v^k {}_kp_x$ are computed by backward recursion, and $A_x = 1-d\,\ddot a_x$.
> - The **equivalence principle** sets the pure premium: $P = C\,A/\ddot a$. The gross premium adds the loadings.
> - The **policy reserve** is ${}_tV = $ future benefits − future premiums (prospective method); it equals the retrospective method as long as the technical basis does not change.
> - The table and the technical rate are **assumptions**: a table that is too old underprices annuities, selection makes death cover cheaper but annuities more expensive, and discounting weighs more on distant flows.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.5 to 5.8.
