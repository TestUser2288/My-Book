## 9.2 Multi-armed bandits

This section isolates the most famous difficulty of reinforcement learning: the **dilemma between exploring and exploiting**. To see it in its pure form, we remove everything else: no state, no future that depends on the action, just a repeated decision and an immediate result. This is called a **multi-armed bandit** problem, after the slot machines nicknamed "one-armed bandits".

Our testing ground: the shop's home page can show **four banners** (A, B, C, D). Each visitor sees one banner and converts (buys) or not. The true conversion rates, **which the algorithm does not know**, are:

| Banner | A | B | C | D |
|---|---:|---:|---:|---:|
| Conversion rate | 4.0% | 5.2% | 5.8% | 7.0% |

The best banner is D. Over 10,000 visitors, knowing this in advance would bring in $0.07\times10{,}000=700$ conversions on average. But the owner does not know it: she has to find out **by showing** the banners, and every display of a bad banner is probably a lost conversion.

```python hide
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
style.setup()
# ---- Four banners for the home page: true conversion rates (unknown to the algorithm)
P = np.array([0.040, 0.052, 0.058, 0.070]); K = len(P); T = 10000; R = 200      # 200 repetitions, seed 900
def play(algo, P=P, T=T, R=R, seed=900, c=2.0, commit=2000, eps=0.1):
    rng = np.random.default_rng(seed); K = len(P)
    n = np.zeros((R, K)); s = np.zeros((R, K)); regret = np.zeros((R, T)); rr = np.arange(R); best = P.max()
    for t in range(T):
        avg = s / np.maximum(n, 1)
        if algo == "ab":
            if t == commit: choice = np.argmax(avg, axis=1)      # we commit, once and for all
            a = np.full(R, t % K) if t < commit else choice
        elif algo == "eps":
            a = np.where(rng.random(R) < eps, rng.integers(0, K, R), np.argmax(avg + (n == 0) * 1e9, axis=1))
        elif algo == "ucb":
            a = np.full(R, t) if t < K else np.argmax(avg + np.sqrt(c * np.log(t + 1) / np.maximum(n, 1)), axis=1)
        else:
            a = np.argmax(rng.beta(1 + s, 1 + n - s), axis=1)
        x = rng.random(R) < P[a]; n[rr, a] += 1; s[rr, a] += x; regret[:, t] = best - P[a]
    return np.cumsum(regret, axis=1), n, s
strategies = {"A/B test (2,000 visitors, then the best)": dict(algo="ab"), "ε-greedy (ε = 0.1)": dict(algo="eps"),
              "UCB1 (classic bonus)": dict(algo="ucb", c=2.0), "UCB with reduced bonus (c = 0.1)": dict(algo="ucb", c=0.1), "Thompson": dict(algo="ts")}
res = {name: play(**kw) for name, kw in strategies.items()}
print(f"{'strategy':48s} mean regret   std deviation   90th pct.   share of optimal arm   wrong final arm")
for name, (cr, n, _s) in res.items():
    f = cr[:, -1]; print(f"{name:48s} {f.mean():11.1f} {f.std():12.1f} {np.quantile(f, 0.9):13.1f} {(n[:, 3] / T).mean():20.3f} {(np.argmax(n, axis=1) != 3).mean():18.3f}")
print("sensitivity to the UCB bonus (mean regret):", {c: round(float(play("ucb", c=c)[0][:, -1].mean()), 1) for c in (2.0, 0.5, 0.1, 0.05)})
gaps = P.max() - P[:3]
bound = sum(8 * np.log(T) / d + (1 + np.pi ** 2 / 3) * d for d in gaps)
print(f"theoretical regret bound of UCB1 for T = {T}: {bound:.0f} (observed: {res['UCB1 (classic bonus)'][0][:, -1].mean():.0f})")
_, nT, sT = res['Thompson']; est = np.where(nT > 0, sT / np.maximum(nT, 1), np.nan)
print('Thompson: mean estimated rate per banner (true rate):', [(round(float(np.nanmean(est[:, k])), 4), float(P[k])) for k in range(K)])
print('Thompson: share of repetitions where banner A is shown fewer than 100 times:', round(float((nT[:, 0] < 100).mean()), 2))
perfect = 0.07 * T
print("expected conversions if we knew the best banner:", perfect, "| A/B:", round(perfect - res["A/B test (2,000 visitors, then the best)"][0][:, -1].mean(), 1), "| Thompson:", round(perfect - res["Thompson"][0][:, -1].mean(), 1))
# sample size of a classic A/B test (Volume I, section 3.4.5)
p1, p2 = 0.058, 0.070; pb = (p1 + p2) / 2
n_arm = 2 * (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) ** 2 * pb * (1 - pb) / (p2 - p1) ** 2
print(f"visitors per banner to tell 5.8% from 7.0% (5% risk, 80% power): {n_arm:.0f}; for the 4 banners: {4 * n_arm:.0f}")
# example by hand (UCB and Thompson at t = 1000)
bonus_A = np.sqrt(2 * np.log(1000) / 400); bonus_B = np.sqrt(2 * np.log(1000) / 100)
print(f"UCB1: bonus A {bonus_A:.4f} -> index {0.05 + bonus_A:.4f}; bonus B {bonus_B:.4f} -> index {0.06 + bonus_B:.4f}")
rng = np.random.default_rng(1); a = rng.beta(21, 381, 100000); b = rng.beta(7, 95, 100000)
print("Thompson: P(theta_B > theta_A) =", round(float((b > a).mean()), 3))

# figure 1: mean cumulative regret
fig, ax = plt.subplots(figsize=(9.5, 4.2)); cols = [MUTED, ORANGE, RED, VIOLET, AQUA]; xs = np.arange(1, T + 1)
shift = {"ε-greedy": 3.0, "A/B test": -2.0, "Reduced UCB": -1.0}
for (name, (cr, n, _s)), col in zip(res.items(), cols):
    lab = name.split(" (")[0] if "UCB" not in name else ("UCB1" if "classic" in name else "Reduced UCB")
    ax.plot(xs, cr.mean(0), color=col, lw=2); ax.text(T * 1.01, cr.mean(0)[-1] + shift.get(lab, 0.0), lab, color=col, va="center", fontsize=9)
ax.set_xlim(0, T * 1.2); ax.set_xlabel("visitors"); ax.set_ylabel("mean cumulative regret (lost conversions)"); ax.set_title("How many conversions do we lose while looking for the best banner?"); ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
plt.tight_layout(); plt.savefig("figures/ch09-bandit-regret.png", dpi=200, bbox_inches="tight"); plt.close()

# figure 2: Thompson, what we believe at t = 100, 1,000 and 10,000 (a single story)
rng = np.random.default_rng(4); n = np.zeros(K); s = np.zeros(K); moments = {100, 1000, 10000}; state = {}
for t in range(1, T + 1):
    a = int(np.argmax(rng.beta(1 + s, 1 + n - s))); x = rng.random() < P[a]; n[a] += 1; s[a] += x
    if t in moments: state[t] = (n.copy(), s.copy())
fig, axs = plt.subplots(1, 3, figsize=(11, 4.0), sharey=False); gx = np.linspace(0, 0.14, 500); names_b = ["A", "B", "C", "D"]; cb = [MUTED, BLUE, ORANGE, AQUA]
for ax, t in zip(axs, sorted(state)):
    nn, ss = state[t]
    for k in range(K): ax.plot(gx, stats.beta.pdf(gx, 1 + ss[k], 1 + nn[k] - ss[k]), color=cb[k], lw=1.8, label=f"{names_b[k]} ({int(nn[k]):,} displays)"); ax.axvline(P[k], color=cb[k], lw=0.8, ls=":")
    ax.set_title(f"after {t:,} visitors"); ax.set_xlabel("conversion rate"); ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2); ax.set_yticks([])
axs[0].set_ylabel("posterior density")
plt.tight_layout(); plt.savefig("figures/ch09-thompson-beliefs.png", dpi=200, bbox_inches="tight"); plt.close()
print("displays at t = 10,000:", state[10000][0].astype(int).tolist())

# ---- Contextual bandit: the best choice depends on the arrival channel
Pc = np.array([[0.060, 0.040, 0.030, 0.045], [0.040, 0.045, 0.070, 0.050], [0.035, 0.040, 0.045, 0.075]]); pc = np.array([0.3, 0.4, 0.3])
def play_ctx(mode, T=10000, R=200, seed=77):
    rng = np.random.default_rng(seed); n = np.zeros((R, 3, 4)); s = np.zeros((R, 3, 4)); regret = np.zeros(R); rr = np.arange(R)
    for t in range(T):
        ctx = rng.choice(3, R, p=pc)
        N = n.sum(1) if mode == "blind" else n[rr, ctx]; S = s.sum(1) if mode == "blind" else s[rr, ctx]
        a = np.argmax(rng.beta(1 + S, 1 + N - S), axis=1); x = rng.random(R) < Pc[ctx, a]
        n[rr, ctx, a] += 1; s[rr, ctx, a] += x; regret += Pc[ctx].max(1) - Pc[ctx, a]
    return regret
rc = {m: play_ctx(m) for m in ("blind", "contextual")}
for m, r in rc.items(): print(f"{m:11s} bandit: mean regret {r.mean():6.1f}  standard deviation {r.std():5.1f}")
print("best single arm (no context): banner D, mean rate", round(float((pc[:, None] * Pc).sum(0).max()), 4), "| policy per channel, mean rate", round(float((pc * Pc.max(1)).sum()), 4))
```
<!--output-->
```text
strategy                                         mean regret   std deviation   90th pct.   share of optimal arm   wrong final arm
A/B test (2,000 visitors, then the best)                63.8         51.2         126.0                0.598              0.315
ε-greedy (ε = 0.1)                                      64.6         50.9         138.6                0.618              0.280
UCB1 (classic bonus)                                   123.4          5.3         130.3                0.347              0.010
UCB with reduced bonus (c = 0.1)                        56.6         14.6          74.9                0.666              0.010
Thompson                                                46.2         23.2          74.1                0.715              0.070
sensitivity to the UCB bonus (mean regret): {2.0: 123.4, 0.5: 99.2, 0.1: 56.6, 0.05: 38.8}
theoretical regret bound of UCB1 for T = 10000: 12690 (observed: 123)
Thompson: mean estimated rate per banner (true rate): [(0.0343, 0.04), (0.0464, 0.052), (0.0531, 0.058), (0.0692, 0.07)]
Thompson: share of repetitions where banner A is shown fewer than 100 times: 0.04
expected conversions if we knew the best banner: 700.0000000000001 | A/B: 636.2 | Thompson: 653.8
visitors per banner to tell 5.8% from 7.0% (5% risk, 80% power): 6530; for the 4 banners: 26121
UCB1: bonus A 0.1858 -> index 0.2358; bonus B 0.3717 -> index 0.4317
Thompson: P(theta_B > theta_A) = 0.713
displays at t = 10,000: [394, 278, 512, 8816]
blind       bandit: mean regret  164.5  standard deviation  16.0
contextual  bandit: mean regret   80.1  standard deviation  20.5
best single arm (no context): banner D, mean rate 0.056 | policy per channel, mean rate 0.0685
```

### 9.2.1 The exploration-exploitation dilemma

With every visitor, two temptations compete:

- **exploit**: show the banner that has worked best so far, to earn now;
- **explore**: show another banner, to find out whether it might be better, at the risk of losing now.

Neither attitude works in its pure form. An agent that never exploits wastes its visitors on trials. An agent that never explores can lock itself onto a bad banner: if, by bad luck, D converts poorly on its first ten displays, a pure exploiter will never give it another chance. The whole theory of bandits is about **dosing** exploration, and making it fade as we learn more.

### 9.2.2 Measuring the cost of ignorance: regret

To compare strategies, we define the **regret**: what we lose, on average, compared with someone who knows the best banner. If $\mu^*$ is the rate of the best banner and $\mu_{a_t}$ that of the banner shown to the $t$-th visitor, the **cumulative regret** after $T$ visitors is

$$R_T \;=\; \sum_{t=1}^{T}\big(\mu^*-\mu_{a_t}\big) \;=\; T\mu^*-\sum_{t=1}^T\mu_{a_t}.$$

It is a number of **lost conversions** (in expected value). A strategy that learns nothing (random display) has a regret that grows **linearly**: each visitor costs on average $0.07-0.055=0.015$ conversions, that is, 150 conversions lost over 10,000 visitors. A good strategy has a regret that grows **more and more slowly**, because it ends up showing the right banner almost all the time. It can even be proved that no strategy can do better, in general, than a regret that grows like $\ln T$ (a result of Lai and Robbins, 1985).

Regret can only be measured in a simulation (it requires knowing $\mu^*$). We therefore compute it over **200 repetitions** of 10,000 visitors (seed 900), for each strategy.

### 9.2.3 The A/B test, seen as a strategy

The classic method is the **A/B test** (Volume I, section 3.4.5): split the visitors **equally** between the banners during a test period, then adopt the winner. How many visitors do we need? To tell D (7.0%) from C (5.8%) with a 5% risk and 80% power, the formula of Volume I gives about **6,530 visitors per banner**, so **26,121 visitors in total** for the four. That is more than twice our budget of 10,000 visitors: a rigorous test with four banners **is not possible** in this setting, and we would have paid dearly for exploration, since three visitors out of four would have seen an inferior banner.

We can still turn the A/B test into a strategy, with a smaller exploration budget: **test 2,000 visitors** (500 per banner), then **commit** to the banner that converted best (this is called *explore-then-commit*). The mean regret is then about 64 conversions, but the outcome is very uneven: the test itself costs 30 conversions, and in 31.5% of the repetitions **the wrong banner is chosen**, which brings the regret to at least 126. The test is too short to tell apart banners that are this close.

> ⚠️ **The A/B test is not "bad", it answers another question.** It is designed to **conclude** ("D is better than C, with this level of confidence"), not to **earn while learning**. If the goal is a final decision backed by evidence, it is the right tool; if the goal is to maximize sales while we search, bandits are more efficient. The two objectives are not fully compatible, as we will see in 9.2.9.

### 9.2.4 The ε-greedy strategy

The simplest rule for mixing exploration and exploitation: with probability $\varepsilon$ (here $0.1$), show a banner **at random**; otherwise, show the one with the best observed rate. The idea is appealing, but it has two flaws. First, the exploration is **constant**: even when D is obviously the best, 10% of visitors see a banner drawn at random, which costs, per visitor, $0.1\times0.015=0.0015$ conversions, that is, 15 conversions lost per 10,000 visitors, **forever**. Second, it is **blind**: it explores the banners that look bad just as much as the promising ones.

The result: a mean regret of about 65 conversions, with a large spread (standard deviation 51), and in 28% of the repetitions the banner shown most often **is not** D: the greedy rule locked itself onto a bad banner after an unlucky start.

### 9.2.5 UCB: optimism in the face of uncertainty

The idea of **UCB** (*upper confidence bound*) is to choose **the banner that could be the best**, giving it the benefit of the doubt in proportion to our uncertainty. For each visitor $t$, we compute an **index** for each banner:

$$\text{index}_a \;=\; \underbrace{\hat\mu_a}_{\text{observed rate}} \;+\; \underbrace{\sqrt{\frac{2\ln t}{n_a}}}_{\text{uncertainty bonus}},$$

where $n_a$ is the number of times $a$ has been shown. We show the banner with the highest index. A banner that has rarely been shown has a large bonus and will therefore be tried; as we get to know it better, the bonus shrinks and only the observed rate counts. Exploration **regulates itself**, banner by banner.

> 📐 **Where does the bonus come from?** From **Hoeffding's** inequality: for a rate observed over $n$ trials, $P(\mu\ge\hat\mu+\varepsilon)\le e^{-2n\varepsilon^2}$ (valid for outcomes between 0 and 1). The bonus is the value of $\varepsilon$ for which this error probability equals $t^{-4}$, that is, $e^{-2n\varepsilon^2}=t^{-4}$, which gives $\varepsilon=\sqrt{2\ln t/n}$. The index is therefore a **plausible upper bound** on the true rate: the probability that it falls below that rate is tiny. Auer, Cesa-Bianchi, and Fischer (2002) proved that this strategy, called UCB1, has a regret that grows like $\ln T$, with the bound
> $$\sum_{a\neq a^*}\Big(\frac{8\ln T}{\Delta_a}+\Big(1+\frac{\pi^2}{3}\Big)\Delta_a\Big),$$
> where $\Delta_a=\mu^*-\mu_a$ is the gap to the best banner.

**Worked by hand.** At visitor number $t=1{,}000$, banner A has been shown 400 times for 20 conversions (5.0%), and banner B 100 times for 6 conversions (6.0%). The bonuses are
$$\sqrt{\tfrac{2\ln1000}{400}}\approx0.186\quad(\text{A}),\qquad\sqrt{\tfrac{2\ln1000}{100}}\approx0.372\quad(\text{B}),$$
so the indices are $0.050+0.186=0.236$ for A and $0.060+0.372=0.432$ for B. We show **B**: little known, it gets a large benefit of the doubt.

But notice the **order of magnitude**: the bonus (0.19 to 0.37) is **several times larger** than the rates themselves (5 to 6%). The formula allows for outcomes spread over the whole interval $[0,1]$, whereas our conversions are rare. The result is **too much exploration**: UCB1 shows D only 35% of the time, and its mean regret (**123 conversions**) is the **worst** of all the strategies, although it is very consistent (standard deviation 5). The theoretical bound of 12,690 is true, but very pessimistic.

The classic remedy is to **reduce the bonus**: replace the 2 with a constant $c$ to be tuned. The mean regret is 123.4 for $c=2$, 99.2 for $c=0.5$, **56.6 for $c=0.1$**, and 38.8 for $c=0.05$. In the table that follows, we keep $c=0.1$. Be careful, though: choosing $c$ by looking at the regret on *the same simulation* is a form of cheating (we already know that D wins). In practice, $c$ is a **hyperparameter**, to be tuned with the rigor of chapter 1 (section 1.5).

### 9.2.6 Thompson sampling

The other great idea is Bayesian, and it is more elegant. For each banner, we maintain a **belief** about its conversion rate, in the form of a probability distribution. With a uniform prior and "conversion / no conversion" outcomes, this belief is a **Beta distribution** (Volume II, section 6.1.3): after $s$ conversions in $n$ displays, the rate follows a $\mathrm{Beta}(1+s,\,1+n-s)$ distribution. **Thompson sampling** (1933) then proceeds as follows, for each visitor:

1. for each banner, **draw a rate at random** from its Beta distribution;
2. show the banner whose drawn rate is the highest;
3. observe the result and update the distribution of that banner.

```python noexec
# One round of Thompson (successes and trials: arrays of size 4; true_rates: unknown to the algorithm)
theta = rng.beta(1 + successes, 1 + trials - successes)   # one rate drawn from each Beta distribution
a = int(np.argmax(theta))                                 # show the banner with the highest drawn rate
x = rng.random() < true_rates[a]                          # does the visitor convert?
trials[a] += 1                                            # update: one more conversion, or not
successes[a] += x
```

The trick is that **the probability of showing a banner equals the probability that it is the best**, according to our beliefs (this is called *probability matching*). **Worked by hand**: at $t=1{,}000$, A (20 conversions out of 400) follows a $\mathrm{Beta}(21,\,381)$ distribution and B (6 out of 100) a $\mathrm{Beta}(7,\,95)$ distribution. Drawing many pairs of rates, we find that B's rate exceeds A's in **71% of cases**: if the choice were between these two banners only, B would be shown 71% of the time, and A 29%. Unlike UCB, the decision is **random**, and exploration naturally concentrates on the banners that are still plausible.

The figure shows how the beliefs evolve in one repetition (seed 4). After 100 visitors, everything is blurry; after 1,000, D emerges; after 10,000, the belief about D is narrow (8,816 displays) while those about the other three are wide: we **stopped looking at them**, and that is perfectly reasonable, since we understood that they were not as good.

![Beliefs of the Thompson algorithm about the rate of each banner, after 100, 1,000, and 10,000 visitors (a single repetition). The vertical dotted lines mark the true rates, unknown to the algorithm.](figures/ch09-thompson-beliefs.png)

### 9.2.7 Comparing the strategies

Here are the five strategies on the same 200 repetitions (seed 900):

| Strategy | Mean regret | Standard deviation | 90th percentile | Share of displays on D | Repetitions where the banner shown most is not D |
|---|---:|---:|---:|---:|---:|
| A/B test (2,000 visitors, then the best) | 63.8 | 51.2 | 126.0 | 59.8% | 31.5% |
| ε-greedy ($\varepsilon=0.1$) | 64.6 | 50.9 | 138.6 | 61.8% | 28.0% |
| UCB1 (classic bonus) | 123.4 | 5.3 | 130.3 | 34.7% | 1.0% |
| UCB with reduced bonus ($c=0.1$) | 56.6 | 14.6 | 74.9 | 66.6% | 1.0% |
| **Thompson** | **46.2** | 23.2 | **74.1** | 71.5% | 7.0% |

![Mean cumulative regret (lost conversions) of five display strategies over 10,000 visitors, averaged over 200 repetitions.](figures/ch09-bandit-regret.png)

What to read in this table:

- **Thompson** has the best mean regret (46.2), ahead of reduced UCB (56.6) and of the A/B test (63.8). On the total number of conversions, the gap remains modest: 636 for the A/B test against 654 for Thompson, out of the 700 that perfect knowledge would have brought.
- The difference is sharper in the **tail of the distribution**: the A/B test has a 31.5% chance of picking the wrong banner and a 90th percentile of regret of 126, against 7% and 74 for Thompson. The first is a **gamble**; the second is **robust**.
- **UCB1** is very consistent (standard deviation 5) but expensive: its exploration is too cautious for rates this small. With a reduced bonus, it becomes competitive.
- **ε-greedy** is dominated by Thompson and reduced UCB: higher mean regret, larger spread, and 28% of repetitions locked onto a bad banner. It combines constant exploration *and* the risk of getting stuck, and does no better than the A/B test.

> 🧪 **Do not generalize this ranking.** It depends on the gap between the banners, on their number, on the number of visitors, and on the value of $c$. In this particular experiment (few visitors, low rates), Thompson loses about 18 fewer conversions than the A/B test; with 100,000 visitors, the advantage of adaptive methods would be much clearer, because a bad commitment is paid for with every visitor that follows. The message is not "Thompson wins", but **"an adaptive strategy reduces the cost and the variance of exploration"**.

### 9.2.8 When the best choice depends on the context

So far, the same banner was the best for all visitors. In reality, the best choice often depends on **who the visitor is**. A **contextual bandit** observes a **context** before choosing (the arrival channel, the device, the city) and learns one policy per context. Imagine that three arrival channels (Shop, Website, Social; 30, 40, and 30% of visitors) prefer different banners:

| Arrival channel | A | B | C | D | Best |
|---|---:|---:|---:|---:|:---:|
| Shop | 6.0% | 4.0% | 3.0% | 4.5% | A |
| Website | 4.0% | 4.5% | 7.0% | 5.0% | C |
| Social | 3.5% | 4.0% | 4.5% | 7.5% | D |

If we ignore the channel, the best **single** banner is D, with a mean rate of 5.6%; by choosing the right banner **for each channel**, we would reach 6.85%. Simulating Thompson (seed 77, 200 repetitions of 10,000 visitors), the algorithm that is **blind to the context** accumulates a mean regret of 164.5 conversions (compared with the ideal policy per channel), while the algorithm that maintains **one belief per channel** accumulates only 80.1. Knowing whom we are talking to halves the regret.

The full version of contextual bandits replaces the table "one channel = one row" with a **model** (logistic regression, a tree) that predicts the conversion probability from many variables; the best-known methods (LinUCB, Thompson with regression) derive from it. They are not run here.

### 9.2.9 Precautions

Bandits are powerful, and dangerous when we forget their assumptions.

- **Rates change.** A conversion rate varies with the season, promotions, the weather (Volume II, chapter 4). A bandit that has "finished exploring" no longer adapts; we must forget the past (sliding window, forgetting factor) or keep some residual exploration.
- **Results arrive late.** If we only find out after 10 days that an order has been returned, the bandit learns from incomplete signals.
- **We optimize what we measure.** If the reward is the click, the "clickbait" banner will win, even if it disappoints the customer afterwards.
- **Adaptive allocation biases the estimates.** A banner that is rarely shown is often one that **got off to a bad start**: its observed rate is therefore, on average, **underestimated**. In our 200 repetitions of Thompson, the mean estimated rates of banners A, B, C, and D are 3.43%, 4.64%, 5.31%, and 6.92%, against true rates of 4.0, 5.2, 5.8, and 7.0%. The three abandoned banners are all **underestimated**.
- **Randomization becomes an algorithmic choice.** A randomized A/B test gives a clean **causal** comparison (Volume II, chapter 7, section 7.1). The probabilities of a bandit change over time, which complicates inference: we can restore it by recording the display probabilities and weighting by them (Volume II, section 7.2), but it is no longer a simple calculation of means.

| | **A/B test** | **Bandit** |
|---|---|---|
| Objective | **conclude** with confidence | **earn** while learning |
| Allocation | fixed, equal | adaptive |
| Cost of exploration | high and known in advance | low, but variable |
| Quality of inference | excellent | degraded (estimation bias) |
| Use it when | the decision is final and must be justified | the context changes fast and every display counts |

> ✅ **Key takeaways**
> - A **bandit** is the simplest decision problem: no state, an immediate result, and an **explore / exploit** dilemma.
> - **Regret** measures the conversions lost compared with perfect knowledge; a good strategy has a regret that grows slowly (like $\ln T$).
> - **ε-greedy** explores at a constant rate; **UCB** explores where uncertainty is large (watch the constants); **Thompson** draws at random according to its Bayesian beliefs. The last two explore in a **directed** way.
> - **Context** reduces regret when the best choice depends on the visitor; an **A/B test** is still preferable when you need to **conclude**.

> 📒 **Practice.** Workbook, chapter 9: applications 9.2 and 9.3, exercises 9.5 to 9.8.
