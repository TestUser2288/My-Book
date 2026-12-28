## 4.5 ➕ Takaful and Islamic finance: the surplus, the wakala and mudaraba models

> 🧭 **Optional section.** Section 4.3 presented the organization of Takaful. This one does the **accounts**: how the operator is paid, what becomes of the surplus, how a deficit is filled, and what this changes for each of the two sides. The parameters (20% fee, 30% of the profit, 70% of the surplus distributed) are **illustrative values**: real contracts set them differently and have them approved by their supervisory board. The section ends with an overview of the usual contracts of Islamic finance.

### 4.5.1 The underwriting surplus

The **underwriting surplus** (or underwriting result of the fund) is the difference between what the participants' fund **receives** and what it **pays out** over the year:

$$\text{surplus}=\underbrace{\text{contributions}}_{\text{in}}-\underbrace{\text{claims}}_{\text{out}}-\underbrace{\text{operator's remuneration}}_{\text{fee or profit share}}+\underbrace{\text{investment income}}_{\text{if the investments are compliant}}.$$

If the surplus is positive, it does not go to the operator: it is **shared between the participants and the reserve**. If it is negative, it is a **deficit**, which the operator fills with an interest-free loan (*qard hasan*) that it will recover from **later surpluses**, before any distribution. To simulate a fund over fifteen years, we track three variables from one year to the next: the **reserve** (surpluses set aside), the **debt** to the operator, and the **operator's result** (its remuneration minus its actual management expenses).

The data are those of `takaful_funds.csv`: three funds (family, auto, health) followed from 2010 to 2024, with, for each year, the contributions, the claims paid, the management expenses **actually incurred** by the operator (10% of contributions, for all three funds), and the investment return. Claims represent on average **73.6%** of contributions for the family fund, **78.1%** for auto, and **75.7%** for health, with year-to-year fluctuations of 4.5 to 7 points.

### 4.5.2 The wakala model: a commission on contributions

In **wakala** ("mandate"), the operator acts as an **agent** of the participants: for its management, it takes a percentage of the contributions fixed in advance. Investment income stays in the fund. For the operator, this income is **stable**: it does not depend on claims, and it exceeds its expenses if the percentage is higher than the actual cost of management (here, 20% against 10%: a margin of 10% of contributions). For the participants, it is a **certain** deduction that reduces the surplus.

The **break-even rate** for the participants is immediate: the average surplus is zero when the fee rate equals $1-\overline{\text{claims}/\text{contributions}}$, that is 26.4% for the family fund, **21.9% for auto**, and 24.3% for health (excluding investments). A rate of 20% therefore leaves the auto fund **an average margin of only 1.9 points of contributions**, far below the annual fluctuation of claims (4.5 points): the fund is in **deficit two years out of five** (6 years out of 15 in our data).

Wakala also carries an **incentive** to watch: a commission proportional to contributions rewards **growth** more than the **quality of underwriting**; some contracts add a **performance fee** on the surplus to realign interests.

### 4.5.3 The mudaraba model: a share of the investment profit

**Mudaraba** is a **partnership**: the participants bring the capital (their invested contributions), the operator brings its work and receives, as its only remuneration, **a share of the investment profit**. Here, 30% of the fund's investment income. The providers of capital give up control, but the operator shares in the **actual profit**.

The problem is one of **scale**: the investment income of a non-life insurance fund is **small** compared with management expenses, because the reserve is small relative to contributions. In the auto fund under mudaraba, this income represents on average only **1.7% of contributions**; the operator's 30% share comes to **0.5%**, against management expenses of 10%. The numbers below show it: **the operator of a pure mudaraba loses money on all three funds**. This is why mudaraba alone is mostly associated with savings products (family life insurance), where investments are the heart of the product, and why the hybrid model is found in property and health lines.

### 4.5.4 The hybrid model, the deficit, and the interest-free loan

The **hybrid** model combines the two: a **moderate** wakala for underwriting (12% here, slightly above the actual cost) and a mudaraba (30%) for investments. The operator covers its expenses with the commission, and shares in the financial performance of what it manages.

When a deficit exceeds the reserve, the operator's **interest-free loan** (qard hasan) fills the gap, and it is repaid **first** out of later surpluses. In the auto fund under wakala at 20%, this happens **twice**: \$0.1M in 2010 and \$1.5M in 2013 (a deficit of \$1.9M for a reserve of \$0.4M), repaid as early as 2014. The debt is therefore **small, but the reserve stays thin**: in 2024, the fund has only \$1.3M of reserve, less than 3% of annual contributions. That is not a cushion: it is a fragility that chapter 2 would express as a capital amount or a reinsurance need (chapter 6).

### 4.5.5 Comparing the three models on the data

Let us run the three models on each of the three funds, with the parameters above.

```python hide-code
tk = load("takaful_funds.csv")
models = [("wakala 20%", "wakala", dict(wakala=0.20)), ("mudaraba 30%", "mudaraba", dict()),
          ("hybrid 12% + 30%", "hybrid", dict(wakala=0.12))]
print("average surplus, loans, distributed, operator (its cumulative result), and reserve in 2024: in $ million")
rows = []
for fund in ("family", "auto", "health"):
    d = tk[tk["fund"] == fund]
    for name, mod, kw in models:
        r = simulate_fund(d, mod, **kw)
        rows.append({"fund": fund, "model": name, "average surplus": round(r["surplus"].mean() / 1e6, 1),
                     "deficit years": int((r["surplus"] < 0).sum()), "loans": round(r["new_qard"].sum() / 1e6, 1),
                     "distributed": round(r["distributed"].sum() / 1e6, 1), "operator": round(r["operator_result"].sum() / 1e6, 1),
                     "reserve 2024": round(r["closing_reserve"].iloc[-1] / 1e6, 1)})
comparison = pd.DataFrame(rows)
print(comparison.to_string(index=False))
r_m = simulate_fund(tk[tk["fund"] == "auto"], "mudaraba")
contrib_auto = tk[tk["fund"] == "auto"].sort_values("year")["contributions"].values
print("auto fund, mudaraba: investment income / contributions =", round((r_m["investment_income"] / contrib_auto).mean(), 4), "| operator's share / contributions =", round((r_m["operator_investment_share"] / contrib_auto).mean(), 4))
```
<!--output-->
```text
average surplus, loans, distributed, operator (its cumulative result), and reserve in 2024: in $ million
  fund            model  average surplus  deficit years  loans  distributed  operator  reserve 2024
family       wakala 20%              2.0              1    0.0         22.0      43.2           8.1
family     mudaraba 30%              8.1              0    0.0         85.1     -40.1          36.5
family hybrid 12% + 30%              4.4              0    0.0         46.5      10.3          19.9
  auto       wakala 20%              1.0              6    1.6         14.0      75.5           1.3
  auto     mudaraba 30%             11.7              0    0.0        122.9     -71.3          52.7
  auto hybrid 12% + 30%              5.3              0    0.0         55.7      17.0          23.9
health       wakala 20%              1.7              2    0.0         21.9      60.4           3.1
health     mudaraba 30%             10.0              0    0.0        105.2     -57.9          45.1
health hybrid 12% + 30%              5.0              0    0.0         52.5      13.4          22.5
auto fund, mudaraba: investment income / contributions = 0.0166 | operator's share / contributions = 0.005
```

Three observations can be read in this table.

1. **Wakala at 20% pays the operator well** (\$43M to \$76M over fifteen years) but **leaves little for the participants**: on the auto fund, \$14M distributed in total for \$755M of contributions (1.9%), and six years in deficit.
2. **Pure mudaraba ruins the operator** (−\$40M to −\$71M over fifteen years), because its income does not cover its expenses; the participants, for their part, benefit: up to \$123M distributed on the auto fund. A contract is viable only if **both sides can survive it**.
3. **The hybrid model** is a compromise: the operator earns \$10M to \$17M, the participants receive \$47M to \$56M, and no year is in deficit. But it is not "better" in absolute terms: it is a **different sharing of risk and profit**.

![Auto fund, fifteen years: on the left, the operator's cumulative result; on the right, the cumulative amounts distributed to the participants, by model. Wakala enriches the operator and leaves little for the participants; mudaraba does the opposite; the hybrid lies between the two.](figures/ch04-takaful-models.png)

```python hide
d_auto = tk[tk["fund"] == "auto"]
fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.5), sharex=True)
colors = {"wakala 20%": style.ORANGE, "mudaraba 30%": style.VIOLET, "hybrid 12% + 30%": style.AQUA}
for name, mod, kw in models:
    r = simulate_fund(d_auto, mod, **kw)
    axes[0].plot(r["year"], r["operator_result"].cumsum() / 1e6, color=colors[name], lw=1.8)
    axes[1].plot(r["year"], r["distributed"].cumsum() / 1e6, color=colors[name], lw=1.8)
    axes[0].text(2024.3, r["operator_result"].cumsum().iloc[-1] / 1e6, name, color=colors[name], fontsize=8, va="center")
    axes[1].text(2024.3, r["distributed"].cumsum().iloc[-1] / 1e6, name, color=colors[name], fontsize=8, va="center")
axes[0].axhline(0, color=style.MUTED, lw=0.8)
axes[0].set_title("operator's cumulative result ($ million)")
axes[1].set_title("distributed to participants, cumulative ($ million)", fontsize=10)
for a_ in axes:
    a_.set_xlim(2010, 2035)
axes[0].set_xlabel("year"); axes[1].set_xlabel("year")
fig.savefig("figures/ch04-takaful-models.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

> ⚠️ **Pitfall: illustrative parameters are not prices.** The three models were compared **with fixed parameters** (20%, 30%, 12% + 30%). Change them (a wakala rate of 15% or 25%, a mudaraba share of 50%) and the winners change. The right exercise is not to pick the "best model" but to **find the parameters for which neither side systematically loses**: this is the purpose of application 4.7 of the workbook. Do not forget either that we have simulated fifteen years of **a single draw**: the operator's result is a random variable.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (look for the parameters that balance the two sides) and exercise 4.10.

### 4.5.6 An overview of Islamic finance

Takaful is only one part: Islamic banking applies the same principles to financing. Here are the most common contracts, each described in one sentence.

| Contract | Principle | What the bank bears |
|---|---|---|
| ***Murabaha*** (cost-plus sale) | the bank buys an asset and resells it to the customer at cost **plus a known markup**, payable later | the credit risk on the claim, and the risk on the asset between purchase and sale |
| ***Ijara*** (leasing) | the bank buys an asset and leases it; possibly with a purchase at the end | ownership of the asset: structural maintenance, residual value |
| ***Mudaraba*** and ***musharaka*** (partnerships) | financing of a project by profit sharing (mudaraba: the bank brings the capital; musharaka: both sides do) | part of the business risk, **including losses** |
| ***Sukuk*** | certificates representing ownership of an asset or a cash flow, paid from the income of the asset | the risk of the underlying asset, depending on the structure |

A modeler's remark. Murabaha financing sets a **markup**, not an interest rate, and its documentation, its governance, and its legal treatment are distinct. But from the point of view of **financial calculation**, an investor comparing two offers always computes a **yield**: for an asset worth \$10,000 sold for \$10,800 payable in 12 monthly installments of \$900, the yield is equivalent to about 1.2% per month, or **15.4% per year** (the calculation of an internal rate of return, which the "8%" markup hides because it applies to the initial capital and not to the outstanding balance). As for **credit risk**, it is measured in the same way: PD, LGD, and EAD (chapter 1) apply to a murabaha claim, and so does the IRB formula of section 4.1. The **difference** lies elsewhere: in the fact that **a late payment cannot be penalized with interest** (mechanisms such as charitable donations are used), which changes the calculation of the **exposure at default**, and in the difficulty of using **conventional interest rate derivatives** to hedge the risk on the markup. These points go beyond the scope of this book: consult the standards of your supervisory board.

> ✅ **Key takeaways.**
> - The Takaful surplus goes back to the participants (distribution or reserve), a deficit is filled by an **interest-free loan** repaid out of surpluses; a **fund under wakala** needs a fee rate compatible with its ratio of claims to contributions.
> - **Wakala**: stable income for the operator, a certain deduction for the participants. **Mudaraba**: a share of the investment profit, not enough to cover the expenses of a non-life fund. **Hybrid**: a compromise.
> - Over our 15 years: wakala at 20% → operator +\$43M to +\$76M, 6 deficit years on the auto fund; pure mudaraba → operator −\$40M to −\$71M; hybrid → operator +\$10M to +\$17M, no deficit.
> - A contract is viable if **both sides** can survive it; the actuarial technique remains that of chapter 2.
> - The contracts of Islamic finance (murabaha, ijara, mudaraba, musharaka, sukuk) are **modeled** with the tools of credit risk, but their **treatment** (late payment, hedging) is specific to their framework.
