## 4.3 Principles of Takaful

**Takaful** is a form of insurance designed to respect the principles of Islamic finance. The Arabic word means **mutual guarantee**: people commit to helping one another when a loss occurs, by means of a common fund. This section presents the principles, the two-fund structure, the governance, and what changes for the modeler. It requires no religious knowledge: we describe an **organization** and its financial consequences, as professional texts and operators describe them, while pointing out that **practices vary from one country, one school of law, and one supervisory board to another**.

### 4.3.1 Why a "different" insurance

Three prohibitions structure Islamic finance, and the first two bear directly on conventional insurance as specialists in this law understand it.

- ***Riba***: interest, that is, a gain drawn from the mere lending of money. A large part of a conventional insurer's investments (bonds, interest-bearing deposits) is therefore ruled out.
- ***Gharar***: excessive uncertainty about the object or the price of an exchange. In conventional insurance, the policyholder pays a certain premium against an uncertain compensation, which is analyzed as an exchange tainted by uncertainty.
- ***Maysir***: gambling, that is, a gain that depends only on luck.

Takaful responds by **changing the nature of the contract**. Participants do not **sell** a risk to a company; they **pay a contribution**, understood as a **donation** (*tabarru'*) to a common fund, meant to compensate those among them who suffer a loss. The uncertainty is no longer that of a commercial exchange but that of an **act of mutual help**; the company that manages the fund is not the insurer but an **operator** paid for its management. The money is invested in compliant assets (no interest, no prohibited activities).

### 4.3.2 Two funds, two logics

The whole mechanism rests on keeping two pools of assets separate.

![The two funds of Takaful. The participants' contributions feed the participants' fund, which pays the claims; the operator is paid for its management and, when there is a deficit, advances an interest-free loan.](figures/ch04-takaful-funds.png)

```python hide
from matplotlib.patches import FancyBboxPatch

def box(ax, x, y, w, h, text, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc=color, ec="none", alpha=0.18))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc="none", ec=color, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9, color=style.INK)

def arrow(ax, p, q, text, color=style.INK2, ls="-", dx=0.0, dy=0.035, ha="center"):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2, ls=ls))
    ax.text((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy, text, ha=ha, va="bottom", fontsize=8, color=color)

fig, ax = plt.subplots(figsize=(7.8, 4.2))
ax.set_xlim(-0.03, 1.04); ax.set_ylim(0, 1); ax.axis("off")
box(ax, 0.00, 0.40, 0.19, 0.22, "participants\n(insured)", style.AQUA)
box(ax, 0.36, 0.60, 0.28, 0.32, "PARTICIPANTS'\nFUND\ncontributions, claims,\nsurplus or deficit", style.BLUE)
box(ax, 0.36, 0.04, 0.28, 0.24, "OPERATOR'S\nFUND\nshareholders' capital", style.ORANGE)
box(ax, 0.80, 0.66, 0.19, 0.22, "claims\npaid", style.VIOLET)
box(ax, 0.80, 0.30, 0.19, 0.22, "compliant\ninvestments", style.MUTED)
arrow(ax, (0.20, 0.55), (0.35, 0.68), "contributions\n(tabarru')", style.AQUA, dx=-0.02, dy=0.035, ha="right")
arrow(ax, (0.65, 0.78), (0.79, 0.78), "claims", style.VIOLET)
arrow(ax, (0.44, 0.59), (0.44, 0.29), "management fee\n(wakala)", style.ORANGE, dx=-0.01, dy=0.0, ha="right")
arrow(ax, (0.56, 0.29), (0.56, 0.59), "interest-free loan\n(qard hasan)", style.ORANGE, ls="--", dx=0.01, dy=0.0, ha="left")
arrow(ax, (0.35, 0.64), (0.19, 0.46), "", style.AQUA, ls="--")
ax.text(0.17, 0.34, "surplus, if any\n(back to participants)", color=style.AQUA, fontsize=8, ha="center", va="top")
arrow(ax, (0.65, 0.68), (0.79, 0.47), "invested\nreserve", style.MUTED, dx=0.04, dy=-0.025, ha="left")
arrow(ax, (0.79, 0.34), (0.65, 0.20), "profit share\n(mudaraba)", style.ORANGE, dy=0.03, ha="right")
fig.savefig("figures/ch04-takaful-funds.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

- The **participants' fund** receives the contributions, pays the claims, holds the technical reserve, and receives the income from its investments. **It belongs collectively to the participants**: the operator is neither its owner nor its debtor.
- The **operator's fund** (or shareholders' fund) holds the capital of the management company. The operator receives a **remuneration**: an agency fee (**wakala**, from the word for "mandate"), a share of the investment profit (**mudaraba**, a partnership in which one side brings the capital and the other the work), or a combination of the two (hybrid model). Section 4.5 details these models and computes them on data.

What happens when the participants' fund is no longer enough, that is, when claims exceed the contributions and the reserve? In the most common model, **participants are not called on to pay more** (other arrangements exist, depending on the operator): the operator advances the fund an **interest-free loan** (*qard hasan*), repaid out of future surpluses. And when the fund produces a surplus? It goes back **to the participants**, as a reduction in the contribution or as a distribution, or it is kept in reserve, according to the operator's rules as approved by its supervisory board; **never directly to the operator**, as it would to a commercial insurer that keeps the underwriting result.

A minimal calculation helps fix ideas. A fund receives 1,000 of contributions and pays 700 of claims. With a wakala model at 20%, the operator takes 200; the **underwriting surplus** is $1{,}000-700-200=100$ (before investments), shared between participants and reserve. If the claims had been 850, the deficit would be 50: the operator lends 50 to the fund, which will repay it out of its future surpluses.

### 4.3.3 Sharia governance and investments

For a product to be recognized as compliant, a **Sharia supervisory body** (a board of scholars in Islamic law) approves the **contracts**, the **marketing documents**, the **investment policy**, and the **rules for sharing the surplus**; an **audit** then checks that they are applied. Investments are **screened**: no interest-bearing debt, no excluded sectors (alcohol, gambling, weapons, depending on the standards adopted), with **thresholds** on the level of debt and the share of non-compliant income. These thresholds **vary with the standards** each operator follows: we quote none of them.

**Reinsurance** has its equivalent, **retakaful**: a Takaful operator protects itself with a retakaful operator, with the same sharing logic.

### 4.3.4 Comparing commercial insurance, mutual insurance, and Takaful

| | Commercial insurance | Mutual insurance | Takaful |
|---|---|---|---|
| Who bears the risk? | the company (shareholders) | all the members | all the participants (common fund) |
| Nature of the payment | premium (price of the risk transfer) | contribution (sometimes adjustable) | contribution (tabarru'), a donation to a fund |
| Underwriting result | goes to the shareholders | to the members (refunds, reserves) | to the participants (reduction, distribution, reserves) |
| Role of the management company | insurer | mutual insurer | operator paid for its management |
| Investments | all authorized types | all authorized types | compliant assets only |
| Specific governance | board, key functions | members' general meeting | + Sharia supervisory board and audit |
| Deficit | the insurer's capital | supplementary call or reserves | interest-free loan from the operator, repaid later |

> 💡 **What changes for the modeler, and what does not.** The **actuarial mathematics of chapter 2 applies unchanged**: we model frequency and severity, build a **pure premium**, set reserves with chain ladder, measure risk with a value at risk. What changes comes down to **three things**: *who owns the surplus* (and so who benefits from better pricing), *who bears the deficit* (and so how the operator's capital and the need for a loan are computed), and *which assets are allowed* (and so which yield curve feeds the discounting). Section 4.5 puts numbers on the first point and the second.

On the prudential side, Takaful operators are generally subject to a solvency regime, but **the way capital requirements are applied to the two funds** (does the participants' fund have its own capital? must the operator cover its deficit?) **depends on each jurisdiction**: we will say no more about it, and invite you to read the local text.

> ⚠️ **Pitfall: confusing the roles.** The operator does not own the contributions. In a simulation model, mixing the two funds (for example computing "the company's" result as contributions minus claims) amounts to describing commercial insurance. Keep **two separate accounts**, and never let the interest-free loan disappear: it is a debt of the fund to the operator.

> 📒 **Practice.** Workbook, chapter 4: exercise 4.10 (the fee level that balances the operator) and application 4.7 (compare the models on one fund).

> ✅ **Key takeaways.**
> - Takaful replaces the premium/compensation exchange with a **contribution to a common fund** (tabarru') managed by a **paid operator**; it rules out interest, excessive uncertainty, and gambling.
> - Two separate pools of assets: the **participants' fund** (contributions, claims, surplus) and the **operator's fund**; a deficit is filled by an **interest-free loan**, a surplus goes back to the participants or to the reserves.
> - A **Sharia body** approves contracts and investments; investments are screened.
> - For the modeler, the **actuarial technique is identical**; the difference lies in who owns the surplus, who covers the deficit, and which assets are allowed.
> - Actual practices vary: read the local text and the opinion of the local governance body.
