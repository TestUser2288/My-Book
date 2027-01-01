## 5.3 Measuring the risk of re-identification

The previous section showed that a file without names is not anonymous for all that. We now have to **measure** this risk, with numbers, to decide what can be sent. We will follow the three questions of 5.2.5: **singling out** (how many people are unique?) with uniqueness and **k-anonymity**, **linkage** (can a row be linked to another source?) with the example of orders, and **inference** (do we learn something from a homogeneous group?) with **l-diversity**. We will end with **differential privacy**, which changes the point of view: instead of modifying the rows, it adds noise to the results.

### 5.3.1 Quasi-identifiers and uniqueness

The table that the owner would like to hand to the service provider contains, for the 6,000 customers, four ordinary columns: city, birth year, acquisition channel, and loyalty card; and some more private measures: estimated income, spending, satisfaction. No name, no email. How many customers are **unique** on these four columns, that is, the only one of their kind in the file?

For a given customer, we count the customers who share exactly the same values: this is the **size of their group**. A customer whose group has size 1 is **unique**: anyone who knows their four characteristics finds them with certainty. Let us add the columns one by one.

```python
QI = ["city", "birth_year", "acquisition_channel", "loyalty_card"]
rows = []
for k in range(1, 5):
    s = P.k_stats(x, QI[:k])
    rows.append([", ".join(QI[:k]), s["groups"], s["unique"], round(s["unique"] / len(x) * 100, 1)])
print(pd.DataFrame(rows, columns=["known columns", "groups", "unique customers", "% unique"]).to_string(index=False))
```
<!--output-->
```text
                                      known columns  groups  unique customers  % unique
                                               city      20                 0       0.0
                                   city, birth_year    1036               203       3.4
              city, birth_year, acquisition_channel    2088               830      13.8
city, birth_year, acquisition_channel, loyalty_card    2968              1581      26.4
```

The result is stark. The **city alone** points to no one (no unique customer); city and birth year already single out 3.4% of customers; adding the channel, 13.8%; with the loyalty card, **more than one customer in four (26.4%)** is unique. Four pieces of information that any relative, neighbor, or colleague may know are enough to pinpoint one customer in four.

Let us see what this means in practice. Imagine an employee of the service provider who knows that an acquaintance lives in City K, was born in 1992, came to the shop through the physical store, and has the loyalty card. They search the table they received.

```python
target = x.query("city == 'City K' and birth_year == 1992 and acquisition_channel == 'Shop' and loyalty_card == 1")
print(len(target), "row found\n" + target[["annual_income", "spend_2025", "avg_satisfaction"]].to_string(index=False))
```
<!--output-->
```text
1 row found
 annual_income  spend_2025  avg_satisfaction
       54000.0         0.0              4.61
```

Only one row matches: the employee has just learned the person's **estimated income**, **spending**, and **satisfaction**, although no name ever appeared in the file. This is the definition of a **re-identification**: the private values have been attached to a known person, through the quasi-identifiers alone.

![Share of unique customers by number of known columns (left) and distribution of group sizes for the four quasi-identifiers (right); groups of fewer than 5 people are in orange.](figures/ch05-uniqueness.png)

```python hide
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.4), gridspec_kw={"width_ratios": [1, 1.1]})
pct = [r[3] for r in rows]
a1.bar(range(1, 5), pct, color=[MUTED, MUTED, BLUE, BLUE], width=0.6)
for i, p in enumerate(pct):
    a1.text(i + 1, p + 0.8, f"{p:.1f}%", ha="center", fontsize=9, color=INK2)
a1.set_xticks(range(1, 5)); a1.set_xticklabels(["city", "+ birth\nyear", "+ channel", "+ loyalty\ncard"], fontsize=8.5)
a1.set_ylabel("unique customers (%)"); a1.set_ylim(0, 32); a1.set_title("The more columns known, the more unique you are", loc="left", fontsize=10)
gs = P.group_sizes(x, QI)
cl = pd.cut(gs, [0, 1, 2, 4, 9, 100], labels=["1", "2", "3-4", "5-9", "10 or more"]).value_counts().sort_index()
a2.bar(range(len(cl)), cl.values / len(x) * 100, color=[ORANGE, ORANGE, ORANGE, BLUE, BLUE], width=0.6)
for i, v in enumerate(cl.values):
    a2.text(i, v / len(x) * 100 + 0.8, f"{v / len(x) * 100:.1f}%", ha="center", fontsize=9, color=INK2)
a2.set_xticks(range(len(cl))); a2.set_xticklabels(cl.index); a2.set_xlabel("size of a customer's group"); a2.set_ylabel("customers (%)"); a2.set_ylim(0, 32)
a2.set_title("Three customers in four: a group of fewer than 5", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig("figures/ch05-uniqueness.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM pc_u1", rows[0][3]); print("NUM u2", rows[1][2]); print("NUM pc_u2", rows[1][3]); print("NUM pc_u3", rows[2][3]); print("NUM u4", rows[3][2]); print("NUM pc_u4", rows[3][3])
print("NUM pc_cl", [round(v / len(x) * 100, 1) for v in cl.values])
```
<!--output-->
```text
NUM pc_u1 0.0
NUM u2 203
NUM pc_u2 3.4
NUM pc_u3 13.8
NUM u4 1581
NUM pc_u4 26.4
NUM pc_cl [np.float64(26.4), np.float64(22.8), np.float64(26.1), np.float64(21.6), np.float64(3.2)]
```

> ⚠️ **Pitfall.** People sometimes answer: "but the attacker does not know these four things". The danger is precisely that **you do not know what they know**. The uniqueness calculation does not say that the attack will take place: it says **how many people would be exposed if it did**. It is a safety test, just as a bridge is tested for a load we hope it will never carry.

### 5.3.2 k-anonymity

**k-anonymity** is the measure of this risk. A file is said to be **k-anonymous** for a set of quasi-identifiers if **each combination of values appears at least k times**: each person is then indistinguishable from at least k − 1 others. The smallest group gives the file's value of k. In our table, the smallest group has size 1: the file is **1-anonymous**, which means that it is not anonymous at all.

The calculation is a simple count of groups: we group by the quasi-identifiers and take the size of each group (`groupby(...).size()`, or here `group_sizes`, which copies the group's size onto each row). The distribution of sizes tells us how exposed the file is.

```python
gs = P.group_sizes(x, QI)
classes = pd.cut(gs, [0, 1, 2, 4, 9, 100], labels=["1", "2", "3-4", "5-9", "10 or more"]).value_counts().sort_index().rename_axis("group size")
print(pd.DataFrame({"customers": classes, "%": (classes / len(x) * 100).round(1)}).to_string())
print("customers in a group of fewer than 5:", int((gs < 5).sum()), f"({(gs < 5).mean() * 100:.1f}%)")
```
<!--output-->
```text
            customers     %
group size                 
1                1581  26.4
2                1366  22.8
3-4              1567  26.1
5-9              1293  21.6
10 or more        193   3.2
customers in a group of fewer than 5: 4514 (75.2%)
```

For a common threshold of k = 5, **more than three customers in four** (75.2%) are in a group of fewer than 5 people. There is nothing sacred about the threshold of 5: the larger k is, the stronger the protection and the more the information degrades. You choose it according to how sensitive the data are and the setting (who will receive the file?), and you **write it down** in the dataset's documentation.

### 5.3.3 Generalizing and suppressing to reach k

There are two levers for raising k. **Generalization** replaces a precise value with a broader one: a city with a region, a birth year with a ten-year band. It merges tiny groups into larger ones. **Suppression** removes the rows that remain isolated once the generalization is done.

Here, we group the 20 cities into **4 regions** of 5 cities, and the birth years into **ten-year bands** ("1985-1994"). Let us compare several recipes.

```python
g = P.generalize(x)
recipes = {"raw": QI, "city, 10-year band, channel, card": ["city", "band", "acquisition_channel", "loyalty_card"],
           "region, band, channel, card": ["region", "band", "acquisition_channel", "loyalty_card"], "region, band": ["region", "band"]}
res = pd.DataFrame({name: P.k_stats(g, cols) for name, cols in recipes.items()}).T
res["% to suppress for k = 5"] = (res["below_k"] / len(g) * 100).round(1)
print(res.to_string())
```
<!--output-->
```text
                                   groups  k_min  unique  below_k  % to suppress for k = 5
raw                                  2968      1    1581     4514                     75.2
city, 10-year band, channel, card     710      1     142      741                     12.4
region, band, channel, card           176      1      16       79                      1.3
region, band                           31      4       0        4                      0.1
```

Generalization brings the risk down very quickly. Going from city to region and from year to band, the number of unique customers falls from 1,581 to 16, and the number of customers in a small group from 4,514 to 79. The most generalized recipe (region and band only) has no unique customer but gives up the channel and the card. The recipe "region, band, channel, card" **keeps all four columns** and leaves only 79 customers to suppress to reach k = 5, or **1.3%**.

```python
ng = P.group_sizes(g, recipes["region, band, channel, card"])
k5 = g[ng >= 5]
print("rows kept:", len(k5), "| suppressed:", len(g) - len(k5), "| k obtained:", P.k_stats(k5, recipes["region, band, channel, card"])["k_min"])
```
<!--output-->
```text
rows kept: 5921 | suppressed: 79 | k obtained: 5
```

After suppression, the smallest group has 5 people: the file is **5-anonymous** for these four columns. Note that suppression removed **rare** customers, who may therefore be atypical: it is not neutral, and you have to say how many rows were removed and which ones (for example, the very young or the very old in a sparsely populated region).

### 5.3.4 What you lose

No protection is free. Let us measure what generalization cost for three uses of the table: the correlation between age and income, the mean income, and the **geography** of income.

```python
mid = 2025 - (g["band"].str[:4].astype(int) + 4.5)                       # age approximated by the middle of the band
print("age-income correlation: exact", round(float(np.corrcoef(g["age"], g["annual_income"])[0, 1]), 3), "| with the band", round(float(np.corrcoef(mid, g["annual_income"])[0, 1]), 3))
print("mean income: before", round(g["annual_income"].mean()), "| after suppressing the rare rows", round(k5["annual_income"].mean()))
cm, rm = g.groupby("city")["annual_income"].mean(), g.groupby("region")["annual_income"].mean()
print("gap between the richest and the poorest city:", round(cm.max() - cm.min()), "$ | between regions:", round(rm.max() - rm.min()), "$")
```
<!--output-->
```text
age-income correlation: exact 0.36 | with the band 0.354
mean income: before 28322 | after suppressing the rare rows 28281
gap between the richest and the poorest city: 7638 $ | between regions: 3854 $
```

Three results. The age-income **correlation** is almost intact (0.360 against 0.354): a ten-year band is enough to study the overall relationship. The **mean** income barely moves (\$28,322, then \$28,281): suppressing 1.3% of the rows does not change the overall picture. The **geography**, on the other hand, is lost: the gap in mean income between the richest and the poorest city is \$7,638, whereas the gap between regions is only \$3,854. If the service provider wanted to know which cities have the highest incomes, generalization has **taken the answer away**.

> 💡 **Intuition.** Protection is paid for in **resolution**: you see less finely. The right setting depends on the recipient's question: if it is about overall trends (age, channel), generalization costs little; if it is about particular cases (a neighborhood, a city), it costs a lot, and you must either give up sending the file, or accept a level of risk, or set up **controlled access** instead of sending anything (5.4).

### 5.3.5 Linkage: an amount and a date are enough

Uniqueness is not only about profiles. **Transaction data** are the hardest to protect, because an order is almost always unique. Suppose we want to hand the service provider the website's 2025 orders, **without identities** (one pseudonym per customer), with the date and the amount of each order. Can a third party who knows **a single** order of a customer (because they saw it on a receipt, on a screen, in an email) find this customer in the file?

```python
so = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")].copy()
so["total"] = so["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
so["month"], so["dollar"] = so["order_date"].str[:7], so["total"].round(0)
knowledge = {"the amount alone": ["total"], "the month and the amount": ["month", "total"], "the date and the amount to the dollar": ["order_date", "dollar"], "the date and the exact amount": ["order_date", "total"]}
print(pd.Series({k: round((so.groupby(c)["total"].transform("size") == 1).mean() * 100, 1) for k, c in knowledge.items()}, name="% of unique orders").to_string())
```
<!--output-->
```text
the amount alone                         17.1
the month and the amount                 54.3
the date and the amount to the dollar    90.5
the date and the exact amount            97.2
```

Of the website's 6,078 orders in 2025, the **date and the exact amount** pinpoint **97.2%** uniquely; with the amount rounded to the dollar, 90.5%; the month and the amount, 54.3%; the amount alone, already 17.1%. And once the order is found, you learn **all the rest of the customer's history** under their pseudonym.

```python
known = so.iloc[100]
match = so[(so["order_date"] == known["order_date"]) & (so["total"] == known["total"])]
history = so[so["customer_id"] == match["customer_id"].iloc[0]]
print("known order:", known["order_date"], known["total"], "$ | matching orders:", len(match))
print("customer's other orders:", len(history) - 1, "| customer's total spending:", round(history["total"].sum(), 2), "$")
```
<!--output-->
```text
known order: 2025-01-07 99.81 $ | matching orders: 1
customer's other orders: 3 | customer's total spending: 439.73 $
```

A single known order (January 7, \$99.81) matches **a single row** of the file; by finding it, the attacker discovers that this customer placed 3 other orders on the website in 2025 and spent \$439.73 in all. There was no name in the file: the pattern "date, amount" was enough to link the row to a person known from another source. This is the **linkage** attack.

![Share of the website's orders found uniquely, by what the attacker knows: an amount and a date identify almost any order.](figures/ch05-linkage.png)

```python hide
names = list(knowledge.keys())
val = [round((so.groupby(c)["total"].transform("size") == 1).mean() * 100, 1) for c in knowledge.values()]
fig, ax = plt.subplots(figsize=(7.4, 2.9))
ax.barh(range(4)[::-1], val, color=[MUTED, MUTED, BLUE, ORANGE], height=0.6)
for i, v in zip(range(4)[::-1], val):
    ax.text(v + 1, i, f"{v:.1f}%", va="center", fontsize=9, color=INK2)
ax.set_yticks(range(4)[::-1]); ax.set_yticklabels(names, fontsize=9); ax.set_xlim(0, 112); ax.set_xlabel("orders found uniquely (%)")
ax.set_title("What the attacker knows about an order, and how often it is enough", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig("figures/ch05-linkage.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM n_site", len(so)); print("NUM pc_link", val); print("NUM n_others", len(history) - 1); print("NUM spend_history", round(history["total"].sum(), 2)); print("NUM n_match", len(match))
```
<!--output-->
```text
NUM n_site 6078
NUM pc_link [np.float64(17.1), np.float64(54.3), np.float64(90.5), np.float64(97.2)]
NUM n_others 3
NUM spend_history 439.73
NUM n_match 1
```

There are remedies, but they have a **cost**: remove the exact date (keep the month), round the amounts, or, better, **do not share transactions** and provide instead **indicators per customer** (number of orders, average order value, favorite category), which are harder to use as a linkage key. In every case, **measure** uniqueness again after the transformation, as we have just done.

### 5.3.6 l-diversity: when a homogeneous group gives people away

k-anonymity protects against the **identification** of the row, not against **inference**: if the k people in a group share the same value of a sensitive attribute, knowing which group someone belongs to is enough to know that value, without finding them among the others. **l-diversity** requires that, in each group, the sensitive attribute take **at least l distinct values**.

Let us illustrate this on the 5-anonymous table obtained in 5.3.3. As the "sensitive" attribute, take the fact of being **dissatisfied** (average satisfaction of 3 or less), which applies to 14.9% of customers.

```python
k5 = k5.assign(dissatisfied=(k5["avg_satisfaction"] <= 3).astype(int))
grp = k5.groupby(recipes["region, band, channel, card"]).agg(n=("dissatisfied", "size"), share=("dissatisfied", "mean"))
print("dissatisfaction rate:", round(k5["dissatisfied"].mean() * 100, 1), "% | groups:", len(grp), "| groups with no dissatisfied customer:", int((grp["share"] == 0).sum()), "| customers concerned:", int(grp.loc[grp["share"] == 0, "n"].sum()))
print("most exposed group:", grp.sort_values("share").iloc[-1].round(3).to_dict())
```
<!--output-->
```text
dissatisfaction rate: 14.9 % | groups: 136 | groups with no dissatisfied customer: 13 | customers concerned: 114
most exposed group: {'n': 7.0, 'share': 0.429}
```

Of the 136 groups, **13** have no dissatisfied customer, so their 114 members are known **not** to be dissatisfied, simply from knowing their group. Conversely, in the most exposed group (7 people), 43% are dissatisfied, whereas the overall proportion is 15%: belonging to this group **almost triples** the probability of being unhappy. Here the attribute is not really sensitive; replace it with information about health or finances and the leak becomes serious. k-anonymity is therefore **necessary but not sufficient**: also check the **diversity** of the sensitive values in the groups, and merge the homogeneous groups.

### 5.3.7 Differential privacy, in one page

The previous methods modify the **rows**. **Differential privacy** changes the point of view: the data stay intact inside the organization, and only **noisy results** (counts, means) are published, with noise calculated so that **the presence or absence of one person barely changes** what is published. One parameter, **ε** (epsilon), sets the balance: the smaller ε is, the stronger the noise and the greater the protection.

For a **count**, one person changes the result by at most 1. We then add **Laplace noise of scale 1/ε**: the typical error (the median of the absolute value of the noise) is $\ln 2/\varepsilon \approx 0.69/\varepsilon$, **whatever** the count. Let us simulate it for three group sizes.

```python
rng = np.random.default_rng(0)
err = {e: np.median(np.abs(P.laplace_noise(0, e, rng, 100_000))) for e in (0.1, 0.5, 1, 5)}        # median absolute error
tab = pd.DataFrame({f"count of {n}": {f"ε = {e}": f"{v:.2f} ({v / n * 100:.1f}%)" for e, v in err.items()} for n in (5, 50, 500)})
print(tab.to_string())
```
<!--output-->
```text
            count of 5   count of 50 count of 500
ε = 0.1  6.92 (138.4%)  6.92 (13.8%)  6.92 (1.4%)
ε = 0.5   1.38 (27.5%)   1.38 (2.8%)  1.38 (0.3%)
ε = 1     0.70 (13.9%)   0.70 (1.4%)  0.70 (0.1%)
ε = 5      0.14 (2.8%)   0.14 (0.3%)  0.14 (0.0%)
```

The absolute error depends only on ε (about 7 for ε = 0.1, 0.7 for ε = 1); the **relative error**, however, depends on the size of the group: for a count of 5, the noise at ε = 1 represents about 14%; at ε = 0.1, it exceeds 100%, and the result is unusable. This is the central lesson: **small groups are not protected with noise, they are masked** (section 5.4).

What ε guarantees is easier to see with an attack. Imagine that we publish the number of dissatisfied customers in a group, **then** the same number without a given person (for example, after they leave). With exact counts, the difference reveals that person's value for certain: this is a **differencing attack**. With Laplace noise, the attacker guesses "this person is dissatisfied" when the difference exceeds 0.5. How often does this succeed?

```python
rng = np.random.default_rng(1)
for e in (0.1, 1, 5):
    yes = 1 + rng.laplace(0, 1 / e, 100_000) - rng.laplace(0, 1 / e, 100_000)        # the person is dissatisfied
    no = rng.laplace(0, 1 / e, 100_000) - rng.laplace(0, 1 / e, 100_000)             # the person is not
    print(f"ε = {e}: guesses \"dissatisfied\" in {(yes > 0.5).mean() * 100:.0f}% of cases if they are, {(no > 0.5).mean() * 100:.0f}% if they are not")
```
<!--output-->
```text
ε = 0.1: guesses "dissatisfied" in 51% of cases if they are, 48% if they are not
ε = 1: guesses "dissatisfied" in 62% of cases if they are, 38% if they are not
ε = 5: guesses "dissatisfied" in 91% of cases if they are, 9% if they are not
```

For ε = 0.1, the attacker guesses "dissatisfied" in 51% of cases when the person is, and in 48% when they are not: **they might as well toss a coin**, and they learn almost nothing. For ε = 5, they are right 91% of the time with 9% false alarms: the protection is weak. With exact counts, success would be 100% with 0% false alarms. The parameter ε is therefore an **amount of protection**, which is spent with each published result: publishing the same noisy count ten times lets anyone average the ten, for a result about three times more precise, hence the notion of a **budget**.

```python hide
rng = np.random.default_rng(0)
fig, ax = plt.subplots(figsize=(6.6, 3.3))
eps = np.array([0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10])
for n, c in zip((5, 50, 500), (RED, ORANGE, BLUE)):
    rel = [np.median(np.abs(P.laplace_noise(n, e, rng, 20_000) - n)) / n * 100 for e in eps]
    ax.plot(eps, rel, marker="o", ms=4, color=c, lw=1.4)
    ax.text(eps[-1] * 1.08, rel[-1], f"count of {n}", fontsize=8.5, color=c, va="center")
ax.axhline(10, color=MUTED, lw=0.8, ls="--"); ax.text(3, 11.5, "10% error", fontsize=8, color=MUTED)
ax.set_xscale("log"); ax.set_yscale("log"); number = lambda v, _: f"{v:g}"; ax.xaxis.set_major_formatter(number); ax.yaxis.set_major_formatter(number); ax.set_xlim(0.04, 40); ax.set_xlabel("ε (smaller = more protection)"); ax.set_ylabel("median relative error (%)")
ax.set_title("Laplace noise weighs mostly on small counts", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig("figures/ch05-noise.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM n_grp", len(grp)); print("NUM n_grp0", int((grp["share"] == 0).sum())); print("NUM n_grp0_cu", int(grp.loc[grp["share"] == 0, "n"].sum())); print("NUM pc_dissat", round(k5["dissatisfied"].mean() * 100, 1))
print("NUM max_share", round(float(grp.sort_values("share").iloc[-1]["share"]), 3)); print("NUM max_n", int(grp.sort_values("share").iloc[-1]["n"]))
```
<!--output-->
```text
NUM n_grp 136
NUM n_grp0 13
NUM n_grp0_cu 114
NUM pc_dissat 14.9
NUM max_share 0.429
NUM max_n 7
```

![Median relative error of a noisy count by ε, for three group sizes (logarithmic scales): for a count of 5, the error exceeds 10% as soon as ε is below about 1.4.](figures/ch05-noise.png)

> ⚠️ **Pitfall.** Differential privacy protects against attacks **on the published results**, not against a leak of the source file or poor access management. It also assumes a **total budget**: each question put to the file uses up some protection. As an analyst in a small business, remember the idea (calibrated noise, small groups unusable) and leave complete systems to specialized teams.

> ✅ **Key takeaways.** Measure the risk: **uniqueness** (one customer in four is unique with four ordinary columns), **k-anonymity** (size of the smallest group), **linkage** (a date and an amount find 97% of orders), **l-diversity** (a homogeneous group gives people away). Generalization (city → region, year → band) and the suppression of a few rare rows take the table from 1-anonymous to 5-anonymous for 1.3% of rows lost, at the price of a loss of geographic resolution. Differential privacy adds noise to the results: it does not rescue small groups, which are masked instead.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 to 5.6, exercises 5.7 to 5.10.
