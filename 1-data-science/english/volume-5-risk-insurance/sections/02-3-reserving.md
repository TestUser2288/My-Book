## 2.3 Claims reserving

Pricing sets the price of a risk *before* it materializes. Reserving deals with what has **already** happened but is not yet fully paid: a December accident, reported in January, settled over three years after expert reports and appeals. At the end of each financial year, the mutual insurer must record among its liabilities an estimate of these future payments, the **claims reserve** (or outstanding claims provision). It is often the largest item on its balance sheet, and the one with the greatest uncertainty.

### 2.3.1 Why reserve, and what do we reserve for?

A claim goes through several states: it occurs, it is **reported** (sometimes months later), it is assessed by a claims handler (a **case reserve**), then paid in one or several installments, sometimes after being reopened. At a given date, the claims that have occurred fall into three groups:

- claims **reported and open** (we know they exist, not their final cost);
- claims **incurred but not reported** (**IBNR**);
- claims **reported whose final cost will turn out higher or lower than the case estimate** (the "IBNER", *incurred but not enough reported*).

The reserve covers all three. It is not an accounting fact that we would simply record: it is an **estimate**. Under-reserving gives flattering results today that are paid for tomorrow (and sometimes makes insurers disappear); over-reserving ties up capital and distorts prices. Hence the importance of measuring it **with its uncertainty** (section 2.5) and of judging it **in hindsight**: the day the claims are settled, we know whether the reserve was sufficient (favorable or adverse development).

### 2.3.2 The development triangle

We group the claims by **accident year** and follow their cumulative payments year after year: the **development delay** $j$ is 0 in the accident year, 1 the following year, and so on. The data form a **triangle**: at the end of 2024, the 2015 claims have ten years of history (delays 0 to 9), those of 2024 only one (delay 0). The part of the square below the diagonal is **the future**: that is what we have to estimate.

We write $C_{i,j}$ for the **cumulative payment** of accident year $i$ at delay $j$. Here is our liability triangle (a coverage that develops slowly), in millions of dollars:

```python hide
tri_li = pd.read_csv("data/triangle_liability.csv"); tru_li = pd.read_csv("data/triangle_liability_truth.csv")
tri_pr = pd.read_csv("data/triangle_property.csv"); tru_pr = pd.read_csv("data/triangle_property_truth.csv")
C_li = cumulative_triangle(tri_li).values; I_li = cumulative_triangle(tri_li, "incremental_payment").values
V_li = tru_li.pivot(index="accident_year", columns="delay", values="cumulative_payment").values        # true full square (13 delays)
C_pr = cumulative_triangle(tri_pr).values
V_pr = tru_pr.pivot(index="accident_year", columns="delay", values="cumulative_payment").values
years = np.sort(tri_li["accident_year"].unique())
shown = pd.DataFrame(C_li / 1e6, index=years, columns=range(C_li.shape[1])).round(1)
```

```python hide-code
print(shown.to_string(na_rep=""))
```
<!--output-->
```text
        0     1     2     3     4     5     6     7     8     9
2015  5.6  14.2  22.6  29.6  35.7  40.3  43.7  45.3  46.9  47.7
2016  6.5  15.7  25.7  34.0  41.4  46.6  50.4  52.7  54.7      
2017  6.9  17.5  28.3  36.2  43.3  48.4  53.2  55.7            
2018  5.6  15.6  26.0  33.7  40.6  46.2  50.1                  
2019  7.0  18.2  29.1  37.7  45.1  51.2                        
2020  9.2  22.3  35.2  45.8  55.6                              
2021  8.1  19.9  32.7  43.2                                    
2022  8.1  20.3  32.2                                          
2023  9.7  24.2                                                
2024  9.1                                                      
```

Each row reads from left to right: for the year 2015, \$5.6M was paid in the first year, then a cumulative \$14.2M after two years, and so on up to \$47.7M. The **upper triangle** is known; the **lower triangle** is empty, and it is what makes up the reserve to be set aside.

```python hide
NUM("c2015_0", C_li[0, 0] / 1e6); NUM("c2015_1", C_li[0, 1] / 1e6); NUM("c2015_9", C_li[0, 9] / 1e6)
NUM("c2024_0", C_li[9, 0] / 1e6)
```
<!--output-->
```text
NUM c2015_0 5.6
NUM c2015_1 14.24
NUM c2015_9 47.68
NUM c2024_0 9.12
```

> ⚠️ **Reading the diagonals.** A diagonal of the triangle is a **calendar year**: the lowest diagonal contains the 2024 payments, all accident years together. An event that affects all the payments of one year (an upward revision of compensation, a faster settlement process) shows up on **a diagonal**, not on a row or a column. This point will be crucial in section 2.5.

### 2.3.3 The chain ladder method

The most widespread method is the *chain ladder*. Its idea fits in one sentence: **past years show how payments accumulate from one delay to the next, and recent years will follow the same pattern.**

For each delay $j$, we measure the **development factor**: the ratio of the sum of the cumulative payments at delay $j+1$ to the sum at delay $j$, computed over the years where both are known:
$$\hat f_j=\frac{\sum_{i}C_{i,j+1}}{\sum_{i}C_{i,j}}.$$
Then we **extend** each row by multiplying its last known cumulative payment by the remaining factors: $\hat C_{i,J}=C_{i,\,I-i}\prod_{j=I-i}^{J-1}\hat f_j$. The reserve of year $i$ is the **estimated ultimate** minus the cumulative amount already paid.

> 📐 **Why this average?** Mack (1993) formulates the chain ladder with three assumptions: (1) the accident years are independent; (2) $E[C_{i,j+1}\mid C_{i,0},\dots,C_{i,j}]=f_j\,C_{i,j}$; (3) $\mathrm{Var}(C_{i,j+1}\mid\cdot)=\sigma_j^2\,C_{i,j}$. Under these assumptions, the estimator $\hat f_j$ above is the **weighted least squares** solution: it minimizes $\sum_i C_{i,j}\bigl(C_{i,j+1}/C_{i,j}-f\bigr)^2$. Differentiating, $\sum_i C_{i,j}\bigl(C_{i,j+1}/C_{i,j}-f\bigr)=\sum_i C_{i,j+1}-f\sum_iC_{i,j}=0$, hence $f=\sum_iC_{i,j+1}/\sum_iC_{i,j}$. The average is **weighted by volume**: large years count more than small ones.

**Worked by hand.** A triangle with four years, in thousands of dollars.

| Year | Delay 0 | Delay 1 | Delay 2 | Delay 3 |
|---|---|---|---|---|
| 1 | 100 | 150 | 165 | 170 |
| 2 | 110 | 168 | 185 | |
| 3 | 120 | 185 | | |
| 4 | 130 | | | |

Factors: $\hat f_0=(150+168+185)/(100+110+120)=503/330=1.524$; $\hat f_1=(165+185)/(150+168)=350/318=1.101$; $\hat f_2=170/165=1.030$. Year 4, paid 130 at delay 0, is extended to $130\times1.524\times1.101\times1.030=224.7$; its reserve is therefore $224.7-130=94.7$. Year 3 is extended from 185 to $209.8$ (reserve 24.8), year 2 from 185 to $190.6$ (reserve 5.6). The total reserve is 125.1 thousand dollars, three quarters of which comes from the last year: **recent years, which have developed little, carry almost all the uncertainty**.

```python hide
Ch = np.array([[100, 150, 165, 170], [110, 168, 185, np.nan], [120, 185, np.nan, np.nan], [130, np.nan, np.nan, np.nan]])
fh = chain_ladder_factors(Ch); _, uh = project(Ch, fh); rh = uh - latest_cumulative(Ch)
for k in range(3): NUM(f"h_f{k}", fh[k])
NUM("h_u4", uh[3]); NUM("h_r4", rh[3]); NUM("h_u3", uh[2]); NUM("h_r3", rh[2]); NUM("h_u2", uh[1]); NUM("h_r2", rh[1]); NUM("h_tot", rh.sum())
```
<!--output-->
```text
NUM h_f0 1.5242424242424242
NUM h_f1 1.10062893081761
NUM h_f2 1.0303030303030303
NUM h_u4 224.70011723871073
NUM h_r4 94.70011723871073
NUM h_u3 209.78654469220507
NUM h_r3 24.78654469220507
NUM h_u2 190.6060606060606
NUM h_r2 5.606060606060595
NUM h_tot 125.0927225369764
```

Let us apply it to the liability triangle. One call is enough:

```python
f = chain_ladder_factors(C_li)              # development factors f_0, ..., f_8
Cp, ult = project(C_li, f)                  # completed triangle, ultimate of each year
```

```python hide
f = chain_ladder_factors(C_li); Cp, ult = project(C_li, f)
paid = latest_cumulative(C_li); res_cl = ult - paid
NUM("f0", f[0]); NUM("f1", f[1]); NUM("f2", f[2]); NUM("f8", f[8])
NUM("cdf0", np.prod(f)); NUM("res_cl", res_cl.sum() / 1e6); NUM("res_cl_9", res_cl[9] / 1e6); NUM("paid_tot", paid.sum() / 1e6)
NUM("share_res_9", res_cl[9] / res_cl.sum()); NUM("share_res_8_9", (res_cl[8] + res_cl[9]) / res_cl.sum())
```
<!--output-->
```text
NUM f0 2.520108043217287
NUM f1 1.6124634858812075
NUM f2 1.303507014028056
NUM f8 1.0166311300639659
NUM cdf0 8.630400909787898
NUM res_cl 230.15917292553132
NUM res_cl_9 69.58925629726566
NUM paid_tot 423.68
NUM share_res_9 0.30235273881428776
NUM share_res_8_9 0.5568666399256548
```

The factors go from $\hat f_0=2.52$ (between the first and the second delay, payments are multiplied by 2.52) to $\hat f_8=1.017$ (between the ninth and the tenth, they grow by less than 2%). Their product, 8.6, says that an accident year is paid only about 12% of its ultimate at the end of its first year. The estimated ultimate of the last year is therefore 8.6 times its initial payment. The total estimated reserve is **\$230.2M**, of which 56% is for the last two accident years: compared with a total of \$423.7M paid to date, the reserve amounts to 54%.

```python hide
NUM("pc_dev0", 1 / np.prod(f)); NUM("prop_res", res_cl.sum() / paid.sum())
```
<!--output-->
```text
NUM pc_dev0 0.11586947239796026
NUM prop_res 0.5432382291482518
```

### 2.3.4 The development tail

Our triangle stops at delay 9, but liability claims are still being settled well after ten years: a small percentage remains to be paid for **every** year, even the oldest. The chain ladder "as is" gives a **zero** reserve for the year 2015, which is wrong: the triangle simply does not contain the information about what happens after delay 9. We add a **tail factor** $f_{\text{tail}}$ that multiplies all the ultimates. It cannot be read in the data; it has to be **chosen**.

There are three ways to do so. (1) **Add nothing** ($f_{\text{tail}}=1$), valid only for a coverage that develops quickly. (2) **Extrapolate** the decay of the factors: we observe that $\hat f_j-1$ decreases roughly geometrically with $j$, we fit $\ln(\hat f_j-1)=a+bj$ on the last delays and extend it. (3) **Import** a value from an external source (a longer triangle, a market benchmark, an industry study).

```python hide
ft, rate = tail_factor(f, start=4)
V_ult = V_li[:, -1]
ft_true = V_li[:, -1].sum() / V_li[:, 9].sum()
_, ult_ft = project(C_li, f, ft); _, ult_true_t = project(C_li, f, ft_true)
NUM("ft", ft); NUM("decay_rate", rate); NUM("ft_true", ft_true)
NUM("res_ft", (ult_ft - paid).sum() / 1e6); NUM("res_tt", (ult_true_t - paid).sum() / 1e6)
res_true = V_ult - paid
NUM("res_true", res_true.sum() / 1e6)
NUM("gap_no_tail", abs(res_cl.sum() - res_true.sum()) / res_true.sum())
NUM("gap_ft", ((ult_ft - paid).sum() - res_true.sum()) / res_true.sum())
```
<!--output-->
```text
NUM ft 1.0293124542492975
NUM decay_rate 0.6102370810826699
NUM ft_true 1.0171096853040025
NUM res_ft 249.3248037683095
NUM res_tt 241.34615541371645
NUM res_true 242.12
NUM gap_no_tail 0.04940040919572391
NUM gap_ft 0.02975716078105693
```

Extrapolation (2) gives a tail factor of 1.029 here, with $\hat f_j-1$ multiplied by 0.61 from one delay to the next. With this factor, the reserve goes from \$230.2M (no tail) to \$249.3M. **The difference, \$19.2M, is several times larger than the statistical estimation error of the triangle** (about \$5.4M, section 2.5). A change of one percentage point in the tail factor moves the reserve by \$6.5M: this is typically where the actuary's judgment comes in, and where a "cautious" and an "optimistic" actuary differ the most.

```python hide
NUM("diff_tail", (ult_ft - paid).sum() / 1e6 - res_cl.sum() / 1e6)
NUM("one_point", (ult * 0.01).sum() / 1e6)
```
<!--output-->
```text
NUM diff_tail 19.16563084277817
NUM one_point 6.538391729255314
```

### 2.3.5 Judging reserves in hindsight

Since the triangle is simulated, we have what reality refuses: **the actual future payments** (the full square). So we can do what every insurer does, ten years late: compare the reserve that was set aside with what was paid.

```python hide
tab_ay = pd.DataFrame({"paid": paid / 1e6, "CL reserve": res_cl / 1e6, "CL reserve + tail": (ult_ft - paid) / 1e6, "actually due": res_true / 1e6}, index=years)
tab_ay.loc["total"] = tab_ay.sum(); tab_ay = tab_ay.round(1)
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
dev = np.arange(len(f) + 1)
pc_est = 1 / np.array([np.prod(f[j:]) * ft for j in dev])
import risk_data5
pc_true = risk_data5.PATTERN_LIABILITY[: len(dev)]
ax[0].plot(dev, 100 * pc_est, "o-", color=BLUE, lw=1.8, ms=4, label="chain ladder (with extrapolated tail)")
ax[0].plot(dev, 100 * pc_true, "s--", color=ORANGE, lw=1.5, ms=4, label="programmed payment pattern")
ax[0].set_xlabel("development delay (years)"); ax[0].set_ylabel("share of the ultimate already paid (%)")
ax[0].set_title("The payment pattern: estimated and true"); ax[0].legend(frameon=False, fontsize=8, loc="lower right")
ix = np.arange(len(years)); w = 0.27
ax[1].bar(ix - w, res_cl / 1e6, w, color=MUTED, label="chain ladder without tail")
ax[1].bar(ix, (ult_ft - paid) / 1e6, w, color=BLUE, label="with extrapolated tail")
ax[1].bar(ix + w, res_true / 1e6, w, color=ORANGE, label="actually paid later")
ax[1].set_xticks(ix); ax[1].set_xticklabels([str(a)[2:] for a in years]); ax[1].set_xlabel("accident year (20xx)")
ax[1].set_ylabel("reserve ($ million)"); ax[1].set_title("Reserve by accident year"); ax[1].legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig("figures/ch02-reserve.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

```python hide-code
print(tab_ay.to_string())
```
<!--output-->
```text
        paid  CL reserve  CL reserve + tail  actually due
2015    47.7         0.0                1.4           0.7
2016    54.7         0.9                2.5           2.1
2017    55.7         3.1                4.8           4.3
2018    50.1         5.0                6.6           6.1
2019    51.2        10.0               11.8          11.8
2020    55.6        19.5               21.7          22.3
2021    43.2        27.2               29.3          26.2
2022    32.2        36.2               38.2          36.2
2023    24.2        58.6               61.0          60.3
2024     9.1        69.6               71.9          72.1
total  423.7       230.2              249.3         242.1
```

![Left: share of the ultimate already paid by delay, estimated by chain ladder and programmed. Right: reserve by accident year, with and without a tail factor, compared with the payments actually made later.](figures/ch02-reserve.png)

Three observations. **The chain ladder without a tail underestimates the reserve by 5%** (\$230.2M against \$242.1M actually paid). **With the extrapolated tail, it overestimates it** by 3% (\$249.3M), because the decay estimated on a few noisy delays is slower than the real decay. **With the right tail factor** (the one we can only know here: 1.017), we would get \$241.3M, within 0.3% of reality. The lesson is clear: **on this triangle, the chain ladder estimates the dynamics of the observed delays very well; what makes the difference is what it does not see.**

```python hide
NUM("gap_ft_abs", abs(((ult_ft - paid).sum() - res_true.sum()) / res_true.sum()))
NUM("gap_tt_abs", abs(((ult_true_t - paid).sum() - res_true.sum()) / res_true.sum()))
f_p = chain_ladder_factors(C_pr); _, ult_p = project(C_pr, f_p); paid_p = latest_cumulative(C_pr)
res_p = (ult_p - paid_p).sum(); true_p = (V_pr[:, -1] - paid_p).sum()
NUM("res_p", res_p / 1e6); NUM("true_p", true_p / 1e6); NUM("gap_p", (res_p - true_p) / true_p)
```
<!--output-->
```text
NUM gap_ft_abs 0.02975716078105693
NUM gap_tt_abs 0.003196120049081301
NUM res_p 31.917367030338646
NUM true_p 32.3
NUM gap_p -0.011846221970939784
```

**A coverage that develops quickly.** The property triangle (claims settled almost entirely within three years) behaves quite differently. The chain ladder without a tail gives \$31.9M against \$32.3M actually paid: a gap of −1.2%. When the tail is negligible, **the method works remarkably well**, and the tail problem disappears. This is why actuaries separate their triangles by **coverage** and never mix slow and fast development.

> ⚠️ **What the chain ladder assumes.** A development pattern that is **stable** over time and independent of the level of the accident year; no change in claims handling, no sudden revision of compensation, no change in the mix of coverages. Each of these assumptions breaks in real life, and each break creates a bias that applies to the *whole* reserve. Section 2.5 gives the tools to diagnose these breaks, estimate the uncertainty, and complete the method with prior information.

> ✅ **Key takeaways.**
> - A reserve is an **estimate of future payments** for claims that have already occurred; it is measured with its uncertainty and judged in hindsight.
> - The **triangle** arranges the payments by accident year and delay; the **diagonals** are calendar years.
> - The **chain ladder** multiplies the last cumulative payment of each year by the mean **development factors** (weighted by volume); recent years carry most of the uncertainty.
> - The **tail** is not in the triangle: it has to be chosen, and it is often the largest source of error.
> - For a coverage that develops quickly, the chain ladder works very well; for a long one, everything is in the tail.

> 📒 **Practice.** Workbook, chapter 2: application 2.6 and exercises 2.7 to 2.8 (chain ladder by hand, development tail, comparison with reality).
