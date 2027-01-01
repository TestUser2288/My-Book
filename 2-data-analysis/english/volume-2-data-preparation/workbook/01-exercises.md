# Chapter 1: Data Cleaning — exercises and applications

> 🧭 This chapter of the workbook extends chapter 1 of the book. The **applications** are small guided studies on the shop's messy files, to be redone step by step; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) ask you to produce a result yourself, with a detailed solution at the end of the chapter. The `truth_*` files serve only to **judge** a cleaning: open them at the end, like an answer key. All the code can be replayed in one go, in order.

```python
import os, io, re, sys, glob, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
```

## Applications

### Application 1.1 — Profiling a file before any calculation (sections 1.1.1 and 1.1.2)

**Goal.** An analyst's first move is a **profile** of the file: how many rows, which types, how many missing values, which special values. You do it **before** computing anything at all.

**Step 1: a profile by column.** A small function that summarizes each column: type, missing values, distinct values, minimum, and maximum.

```python
def profile_table(t):
    p = pd.DataFrame({"type": t.dtypes.astype(str), "missing": t.isna().sum(), "share_%": (t.isna().mean() * 100).round(1), "distinct": t.nunique()})
    p["min"] = [t[c].min() if pd.api.types.is_numeric_dtype(t[c]) else "" for c in t.columns]
    p["max"] = [t[c].max() if pd.api.types.is_numeric_dtype(t[c]) else "" for c in t.columns]
    return p
print(profile_table(profile).to_string())
```
<!--output-->
```text
                        type  missing  share_%  distinct     min       max
customer_id            int64        0      0.0      6000       1      6000
age                    int64        0      0.0        68      18        85
acquisition_channel      str        0      0.0         3                  
annual_income        float64     1039     17.3       555  6900.0  104400.0
orders_2025            int64        0      0.0        24       0        25
spend_2025           float64      297      5.0      2838     0.0   3382.33
avg_satisfaction     float64      562      9.4       312     1.0       5.0
site_minutes         float64        0      0.0       533     0.2      86.4
```

**Reading the result.** Three columns have missing values (income, spending, satisfaction). The columns without holes still have **values to look at**: the minimum of `age`, the maximum of `site_minutes`, any zeros.

**Step 2: the special values of a column of amounts.** The file `entered_amounts.csv` contains amounts typed by hand. We look for the values that **resemble** codes rather than amounts: zeros, negatives, 9999.

```python
entered = pd.read_csv(os.path.join(D, "entered_amounts.csv"))
print("zero amounts:", int((entered["amount"] == 0).sum()), "| negative:", int((entered["amount"] < 0).sum()), "| equal to 9999:", int((entered["amount"] == 9999).sum()))
print("amounts above $1,000:", int((entered["amount"] > 1000).sum()))
```
<!--output-->
```text
zero amounts: 10 | negative: 22 | equal to 9999: 9
amounts above $1,000: 28
```

**Reading the result.** Zeros, negatives, and "9999" are not plausible amounts for a shop whose average line is worth about forty dollars: they are **suspects** to examine (section 1.2), not missing values. You **list** them; you do not replace them yet.

**Step 3: what can be deduced.** Customers with no order necessarily spent \$0.

```python
no_order = profile["orders_2025"] == 0
deduced = profile["spend_2025"].where(~no_order, 0.0)
print("spending values missing before:", int(profile["spend_2025"].isna().sum()), "| after deduction:", int(deduced.isna().sum()))
```
<!--output-->
```text
spending values missing before: 297 | after deduction: 196
```

**Your turn.** Apply `profile_table` to the file `crm_customers.csv` read **without** `dtype=str`, then with `dtype=str`, and compare the types you get (exercise 1.1).

### Application 1.2 — Testing the missingness mechanism (section 1.1.3)

**Goal.** For each column with holes, determine whether the absence depends on **what we know** (MAR) or looks random.

**Step 1: a chi-square test by column and by variable.**

```python
from scipy.stats import chi2_contingency
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
profile["order_class"] = pd.cut(profile["orders_2025"], [-1, 0, 3, 10, 1000], labels=["0", "1 to 3", "4 to 10", "more than 10"])
for col in ["spend_2025", "annual_income", "avg_satisfaction"]:
    ps = {v: chi2_contingency(pd.crosstab(profile[v], profile[col].isna()))[1] for v in ["age_class", "acquisition_channel", "order_class"]}
    print(f"{col:17s}", {k: float(f"{p:.2g}") for k, p in ps.items()})
```
<!--output-->
```text
spend_2025        {'age_class': 0.72, 'acquisition_channel': 0.53, 'order_class': 0.54}
annual_income     {'age_class': 7.2e-49, 'acquisition_channel': 1.4e-09, 'order_class': 0.13}
avg_satisfaction  {'age_class': 0.76, 'acquisition_channel': 0.36, 'order_class': 0.28}
```

**Reading the result.** Income depends on age and on channel (tiny p-values). **Spending** depends neither on age, nor on channel, nor on the number of orders (0.72, 0.53, 0.54): the absence is compatible with chance, including among the customers with no order (101 out of 2,125, or 4.8%, against 5.1% elsewhere). Those 101 holes, out of 297, can be **deduced** all the same: the deduction rests on a logical rule, not on the mechanism. **Satisfaction** depends on nothing visible.

**Step 2: predicting the absence.** Another way to test MAR: try to **predict** the absence from the known columns. An area under the ROC curve (the probability that a customer whose value is missing receives a higher score than a customer whose value is known) close to 0.5 means "no better than chance".

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
X = pd.get_dummies(profile[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
for col in ["annual_income", "spend_2025", "avg_satisfaction"]:
    y = profile[col].isna().astype(int)
    p = LogisticRegression(max_iter=2000).fit((X - X.mean()) / X.std(), y).predict_proba((X - X.mean()) / X.std())[:, 1]
    print(f"{col:17s} area under the ROC curve for predicting the absence: {roc_auc_score(y, p):.3f}")
```
<!--output-->
```text
annual_income     area under the ROC curve for predicting the absence: 0.618
spend_2025        area under the ROC curve for predicting the absence: 0.524
avg_satisfaction  area under the ROC curve for predicting the absence: 0.521
```

**Reading the result.** A value of 0.62 for income, clearly above 0.5, confirms that the absence can be **predicted** from age and channel (MAR). The values close to 0.5 for spending (0.52) and for satisfaction (0.52) do **not** prove that the mechanism is random: for satisfaction, it depends on the missing value itself (MNAR), which is invisible here.

**Step 3: the truth (only to judge, at the end).**

```python
true_class = pd.cut(truth["avg_satisfaction"], [0, 2.5, 3.5, 4.5, 5.01], labels=["≤ 2.5", "2.5-3.5", "3.5-4.5", "> 4.5"])
print((profile["avg_satisfaction"].isna().groupby(true_class, observed=True).mean() * 100).round(1).to_string())
```
<!--output-->
```text
avg_satisfaction
≤ 2.5      37.6
2.5-3.5     7.5
3.5-4.5     8.9
> 4.5       7.1
```

**Your turn.** Repeat the test for `spend_2025`, keeping only the customers **who placed an order**: is the absence random there? (exercise 1.3)

### Application 1.3 — Detecting outliers: a precision/recall trade-off (sections 1.2.2 and 1.2.3)

**Goal.** See how the threshold of a statistical method shifts the balance between "too many false alarms" and "missed anomalies", and compare with the business rule.

**Step 1: prepare.**

```python
entered = entered.merge(pd.read_csv(os.path.join(D, "truth_amounts.csv")), on="line_id")
entered["true_anomaly"] = entered["anomaly"].notna()
m = entered["amount"]
mad = (m - m.median()).abs().median()
score = (0.6745 * (m - m.median()) / mad).abs()
print("injected anomalies:", int(entered["true_anomaly"].sum()), "out of", len(entered), "| MAD:", round(mad, 2))
```
<!--output-->
```text
injected anomalies: 85 out of 6000 | MAD: 17.47
```

**Step 2: sweep the threshold of the robust z-score.**

```python
for threshold in (2, 3.5, 5, 10, 20, 50):
    flag = score > threshold
    hits = int((flag & entered["true_anomaly"]).sum())
    print(f"threshold {threshold:>4}: flagged {int(flag.sum()):4d} | precision {hits / flag.sum() * 100:5.1f}% | recall {hits / entered['true_anomaly'].sum() * 100:5.1f}%")
```
<!--output-->
```text
threshold    2: flagged  695 | precision   9.6% | recall  78.8%
threshold  3.5: flagged  324 | precision  17.0% | recall  64.7%
threshold    5: flagged  150 | precision  34.0% | recall  60.0%
threshold   10: flagged   68 | precision  67.6% | recall  54.1%
threshold   20: flagged   33 | precision 100.0% | recall  38.8%
threshold   50: flagged   26 | precision 100.0% | recall  30.6%
```

**Reading the result.** The higher the threshold, the more **precision** increases (only blatant cases are flagged) and the more **recall** falls (discreet anomalies are missed). No threshold gives both a precision and a recall close to 100%, because the distribution of the legitimate amounts itself has a long tail.

**Step 3: the business rule.**

```python
ratio = entered["amount"] / (entered["quantity"] * entered["unit_price"])
suspect = ~ratio.between(0.795, 1.005)
hits = int((suspect & entered["true_anomaly"]).sum())
print("business rule: flagged", int(suspect.sum()), "| precision", round(hits / suspect.sum() * 100, 1), "% | recall", round(hits / entered["true_anomaly"].sum() * 100, 1), "%")
```
<!--output-->
```text
business rule: flagged 85 | precision 100.0 % | recall 100.0 %
```

**Step 4: the effect on the total.**

```python
corrected = np.where(suspect, entered["quantity"] * entered["unit_price"], entered["amount"])
true_total = entered["true_amount"].sum()
print("total entered:", round(entered["amount"].sum()), "| corrected by the rule:", round(corrected.sum()), "| true:", round(true_total), "| gap of the corrected total:", round((corrected.sum() / true_total - 1) * 100, 2), "%")
```
<!--output-->
```text
total entered: 447950 | corrected by the rule: 255711 | true: 255631 | gap of the corrected total: 0.03 %
```

**Your turn.** Add a second rule (strictly positive amount and quantity between 1 and 10) and check what it flags beyond, or short of, the first one.

### Application 1.4 — Removing duplicate website orders, with a log (section 1.3.2)

**Goal.** Build a function that **cleans** the website's export **and** keeps a trace of what it removes.

**Step 1: the three reasons for removing a row.**

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
def clean_site(t):
    log = []
    no_duplicates = t.drop_duplicates("order_ref")
    log.append(("export duplicate", t[t.duplicated("order_ref")]))
    test = no_duplicates["customer_email"].str.strip().str.lower().eq("test@example.com")
    log.append(("test order", no_duplicates[test]))
    rest = no_duplicates[~test]
    canceled = rest["status"].str.lower().eq("cancelled")
    log.append(("canceled order", rest[canceled]))
    return rest[~canceled], log
clean, log = clean_site(site)
print("rows before:", len(site), "| after:", len(clean))
```
<!--output-->
```text
rows before: 6259 | after: 5897
```

**Step 2: the log.**

```python
for reason, rows in log:
    print(f"{reason:18s} {len(rows):4d} rows")
print("sum:", sum(len(l) for _, l in log), "= rows removed:", len(site) - len(clean))
```
<!--output-->
```text
export duplicate    121 rows
test order           60 rows
canceled order      181 rows
sum: 362 = rows removed: 362
```

**Reading the result.** The sum of the rows in the log is **equal** to the number of rows removed: nothing disappeared without an explanation. This is the property to require of any cleaning.

**Step 3: common-sense checks.** Do two rows with the same `order_ref` always have the same content? Are there orders without an email?

```python
duplicates = site[site["order_ref"].duplicated(keep=False)]
print("repeated references whose content differs:", int((duplicates.groupby("order_ref").apply(lambda g: len(g.drop_duplicates()) > 1)).sum()))
print("orders without an email:", int(site["customer_email"].isna().sum()), "| statuses:", sorted(site["status"].str.lower().unique()))
```
<!--output-->
```text
repeated references whose content differs: 0
orders without an email: 0 | statuses: ['cancelled', 'paid']
```

**Your turn.** Add a fourth reason to the function: an order whose total is 0 or negative.

### Application 1.5 — Detecting and correcting the change of unit (section 1.4.2)

**Goal.** Find the date of a change of unit **without inspecting the file by hand**, correct it, and check the result.

**Step 1: convert the amounts and date the orders.**

```python
def number(text):
    return float(text.replace("$", "").replace(" ", "").replace(",", ".").strip())
site["total_n"] = site["total"].map(number)
site["dt"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed")
daily = site.set_index("dt")["total_n"].resample("D").median()
print(daily.describe().round(0).to_string())
```
<!--output-->
```text
count      365.0
mean      2453.0
std       3793.0
min         25.0
25%         75.0
50%         98.0
75%       6314.0
max      12742.0
```

**Step 2: look for the break, as a ratio to the median of the previous fourteen days.**

```python
previous = daily.rolling(14, min_periods=7).median().shift(1)
ratio = daily / previous
break_day = ratio[ratio > 20].index[0]
print("first day when the median amount exceeds 20 times that of the previous 14 days:", break_day.date())
print("ratio on that day:", round(ratio[break_day], 1), "| ratios above 20:", int((ratio > 20).sum()))
```
<!--output-->
```text
first day when the median amount exceeds 20 times that of the previous 14 days: 2025-09-15
ratio on that day: 149.7 | ratios above 20: 7
```

**Reading the result.** The break is detected **by a calculation**, not by eye: on September 15, the median amount is nearly 150 times that of the previous fourteen days (a factor of the order of 100, blurred by the variability of a daily median), which points to the switch from dollars to cents. Seven days exceed the threshold of 20: the first days after the break, as long as the moving median is still dominated by the old amounts in dollars.

**Step 3: correct and check.**

```python
site["corrected_total"] = np.where(site["dt"] >= break_day, site["total_n"] / 100, site["total_n"])
site_truth = pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref")
x = site.merge(site_truth[site_truth["defect"] != "test"], on="order_ref")
print("largest gap with the truth: $", round((x["corrected_total"] - x["true_total"]).abs().max(), 4), "over", len(x), "rows")
```
<!--output-->
```text
largest gap with the truth: $ 0.0 over 6199 rows
```

**Step 4: the website's monthly revenue, before and after.**

```python
site["month"] = site["dt"].dt.strftime("%Y-%m")
clean = site.drop_duplicates("order_ref")
clean = clean[~clean["customer_email"].str.strip().str.lower().eq("test@example.com") & (clean["status"].str.lower() != "cancelled")]
print(clean.groupby("month")[["total_n", "corrected_total"]].sum().round(0).astype(int).to_string())
```
<!--output-->
```text
         total_n  corrected_total
month                            
2025-01    40221            40221
2025-02    32746            32746
2025-03    40821            40821
2025-04    41828            41828
2025-05    47471            47471
2025-06    48555            48555
2025-07    52340            52340
2025-08    36278            36278
2025-09  3012754            54524
2025-10  5499972            55000
2025-11  6288428            62884
2025-12  8749607            87496
```

**Your turn.** What happens if you correct "by eye", dividing by one hundred all the values above \$1,000? (exercise 1.8)

### Application 1.6 — Reading the twelve register files and reconciling them (sections 1.3.3 and 1.4.6)

**Goal.** Read the twelve monthly exports with the function `read_register`, then **explain**, month by month, the gap with the displayed total.

**Step 1: read and check.**

```python
files = sorted(glob.glob(os.path.join(D, "register", "*.csv")))
reg = pd.concat([C.read_register(f)[0].assign(month=os.path.basename(f)[9:16]) for f in files], ignore_index=True)
totals = {os.path.basename(f)[9:16]: C.read_register(f)[1] for f in files}
print("lines read:", len(reg), "| empty amounts:", int(reg["amount"].isna().sum()), "| columns:", list(reg.columns))
```
<!--output-->
```text
lines read: 12678 | empty amounts: 399 | columns: ['ticket', 'date', 'time', 'item', 'category', 'quantity', 'unit_price', 'amount', 'order_id', 'month', 'discount_pct']
```

**Step 2: match each line with a line of the database (with a rank).**

```python
products = pd.read_csv(os.path.join(D, "products.csv"))[["product_id", "product_name"]]
base = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(pd.read_csv(os.path.join(D, "orders.csv"))[["order_id", "channel", "order_date"]], on="order_id").merge(products, on="product_id")
base = base[(base["channel"] == "Shop") & (base["order_date"] >= "2025-01-01")].copy()
base["item"], reg["item"] = base["product_name"].str.lower(), reg["item"].str.lower()
key = ["order_id", "item", "quantity", "unit_price"]
for t in (reg, base):
    t["rank"] = t.groupby(key).cumcount()
r = reg.merge(base[key + ["rank", "amount"]].rename(columns={"amount": "base_amount"}), on=key + ["rank"], how="left", indicator=True)
print(r["_merge"].value_counts().to_string())
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
```

**Step 3: each month's gap, explained.**

```python
r["double"] = r["_merge"] == "left_only"
r["recovered"] = np.where(r["amount"].isna() & ~r["double"], r["base_amount"], 0.0)
g = r.groupby("month").apply(lambda t: pd.Series({"sum_read": t["amount"].sum(), "doubles": t.loc[t["double"], "amount"].sum(), "empty_recovered": t["recovered"].sum()}))
g["rebuilt"] = g["sum_read"] - g["doubles"] + g["empty_recovered"]
g["displayed_total"] = pd.Series(totals)
g["gap_left"] = (g["displayed_total"] - g["rebuilt"]).round(2)
print(g.round(2).to_string())
```
<!--output-->
```text
         sum_read  doubles  empty_recovered   rebuilt  displayed_total  gap_left
month                                                                           
2025-01  37826.31   245.22          1301.32  38882.41         38882.41       0.0
2025-02  32273.46     0.00           805.95  33079.41         33079.41       0.0
2025-03  37863.67   135.26          1310.49  39038.90         39038.90       0.0
2025-04  45426.14   671.69          1078.12  45832.57         45832.57       0.0
2025-05  43381.31   291.72          1816.33  44905.92         44905.92       0.0
2025-06  42277.42   236.32          1077.06  43118.16         43118.16       0.0
2025-07  41035.68   144.25           704.39  41595.82         41595.82       0.0
2025-08  42350.83   451.37           974.04  42873.50         42873.50       0.0
2025-09  45600.67   321.44          1075.02  46354.25         46354.25       0.0
2025-10  49839.95    82.00          1563.53  51321.48         51321.48       0.0
2025-11  59096.64   243.54          1733.52  60586.62         60586.62       0.0
2025-12  70924.34   303.48          2764.01  73384.87         73384.87       0.0
```

**Reading the result.** The remaining gap is **zero for each of the twelve months**: not only the overall total, but each file is rebuilt to the cent. A detailed reconciliation, month by month, locates an error if one occurs (a month whose remaining gap would not be zero).

**Your turn.** Which month has the most duplicated lines? The most empty amounts?

### Application 1.7 — Cleaning the CRM's customer file (sections 1.4.4, 1.4.5, and 1.5)

**Goal.** Put the corrections of section 1.4 and section 1.5 together into a **single process**, which produces a clean table and a **check table**.

**Step 1: read as text, remove the test rows.**

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
test = crm["email"].str.strip().str.lower().eq("test@example.com")
crm = crm[~test].copy()
print("rows:", len(test), "| test rows removed:", int(test.sum()), "| remaining:", len(crm))
```
<!--output-->
```text
rows: 7140 | test rows removed: 140 | remaining: 7000
```

**Step 2: normalize the columns.**

```python
def clean_city(s):
    s = s.strip()
    return "City " + chr(65 + C.AR.index(s.split()[-1])) if s.startswith("المدينة") else C.normalize_city(s)
crm["clean_city"] = crm["city"].map(clean_city)
crm["zip"] = crm["postal_code"].str.zfill(5)
crm["clean_email"] = crm["email"].str.strip().str.lower()
crm["tel"] = crm["phone"].map(lambda s: (lambda ch: ch if re.fullmatch(r"0\d{9}", ch) else None)(("0" + re.sub(r"\D", "", s)[2:]) if s.startswith("+") else re.sub(r"\D", "", s)))
crm["birth"] = crm["birth_date"].map(lambda s: C.mixed_date(s, american=bool(re.fullmatch(r"\d\d/\d\d/\d{4}", s)) and int(s[3:5]) > 12))
crm["consent"] = crm["marketing_consent"].str.strip().str.lower().map({"yes": True, "y": True, "1": True, "true": True, "no": False})
print(crm[["clean_city", "zip", "tel", "birth", "consent"]].isna().sum().to_string())
```
<!--output-->
```text
clean_city       0
zip            424
tel              0
birth           44
consent       2161
```

**Step 3: the check table.**

```python
rules = {"recognized city": crm["clean_city"].str.fullmatch(r"City [A-T]"),
         "5-digit postal code (if filled in)": crm["zip"].isna() | crm["zip"].str.fullmatch(r"\d{5}"),
         "valid email (if filled in)": crm["clean_email"].isna() | crm["clean_email"].str.fullmatch(r"(?!.*\.\.)[\w.+-]+@[\w-]+\.[\w.]+"),
         "readable birth date": crm["birth"].notna(),
         "birth between 1920 and 2010": crm["birth"].isna() | crm["birth"].between("1920-01-01", "2010-12-31")}
checks = pd.DataFrame({"violations": {k: int((~v).sum()) for k, v in rules.items()}})
checks["share_%"] = (checks["violations"] / len(crm) * 100).round(2)
print(checks.to_string())
```
<!--output-->
```text
                                    violations  share_%
recognized city                              0     0.00
5-digit postal code (if filled in)           0     0.00
valid email (if filled in)                  95     1.36
readable birth date                         44     0.63
birth between 1920 and 2010                 24     0.34
```

**Step 4: remove duplicates by email, keeping the most complete row.**

```python
with_email = crm[crm["clean_email"].notna()].copy()
with_email["missing"] = with_email[["tel", "zip", "birth"]].isna().sum(axis=1)
merged = with_email.sort_values(["clean_email", "missing"]).groupby("clean_email", as_index=False).first()
print("rows with an email:", len(with_email), "| after merging:", len(merged), "| rows without an email (kept as they are):", int(crm["clean_email"].isna().sum()))
```
<!--output-->
```text
rows with an email: 6769 | after merging: 6092 | rows without an email (kept as they are): 231
```

**Your turn.** How many customers are there after merging, if you count each row without an email as a separate customer? Compare with the 6,000 customers of the truth: what does the gap teach you?

### Application 1.8 — Comparing imputations with the truth, using your own holes (section 1.6)

**Goal.** To **choose** an imputation method, you test it on holes that you have made **yourself** in complete data, varying the mechanism.

**Step 1: manufacture three missingness mechanisms on income (complete in the truth).**

```python
rng = np.random.default_rng(1)
inc = truth["annual_income"]
p_mar = np.where(truth["age"] < 30, 0.35, 0.12)                        # depends on age, which is known
p_mnar = 0.08 + 0.35 * (inc > inc.quantile(0.75))                      # depends on income itself
masks = {"MCAR": rng.random(len(inc)) < 0.17, "MAR": rng.random(len(inc)) < p_mar, "MNAR": rng.random(len(inc)) < p_mnar}
print({k: round(float(v.mean()) * 100, 1) for k, v in masks.items()}, "% missing")
```
<!--output-->
```text
{'MCAR': 17.3, 'MAR': 15.7, 'MNAR': 17.6} % missing
```

**Step 2: three imputation methods.**

```python
from sklearn.linear_model import LinearRegression
X = pd.get_dummies(truth[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
age_class = pd.cut(truth["age"], [0, 29, 44, 59, 200])
def impute(mask):
    obs = inc.where(~mask)
    return {"mean": pd.Series(obs.mean(), index=inc.index),
            "mean by age": obs.groupby(age_class, observed=True).transform("mean"),
            "regression": pd.Series(LinearRegression().fit(X[~mask], inc[~mask]).predict(X), index=inc.index)}
```

**Step 3: bias of the mean and error, by mechanism and by method.**

```python
rows = []
for mech, mask in masks.items():
    for name, imp in impute(mask).items():
        full = inc.where(~mask, imp)
        rows.append((mech, name, round(full.mean() - inc.mean()), round(np.sqrt(((imp[mask] - inc[mask]) ** 2).mean()))))
print(pd.DataFrame(rows, columns=["mechanism", "method", "bias_of_mean_$", "typical_error_$"]).to_string(index=False))
```
<!--output-->
```text
mechanism      method  bias_of_mean_$  typical_error_$
     MCAR        mean               4            11397
     MCAR mean by age              28            10843
     MCAR  regression              48            10839
      MAR        mean             251            10869
      MAR mean by age             -33             9934
      MAR  regression             -19             9851
     MNAR        mean           -1749            15767
     MNAR mean by age           -1574            14586
     MNAR  regression           -1558            14460
```

**Reading the result.** Under **MCAR**, all three methods recover the mean. Under **MAR**, the simple mean is biased, while the methods that use age correct the bias. Under **MNAR** (high incomes are missing more often), **no** method recovers the mean: they all underestimate income, because the information about what is missing disappeared along with the values.

**Your turn.** Repeat with ten different seeds and look at the variability of the bias: does the conclusion depend on the luck of one seed?

## Exercises

### Exercise 1.1 ⭐ — Two readings of the same file (section 1.1.1)

Read `crm_customers.csv` once **without** any option, then a second time with `dtype=str`. For the column `postal_code`, compare the type obtained and the number of missing values. What becomes of a code that starts with 0?

### Exercise 1.2 ⭐⭐ — Deduce before you impute (section 1.1.2)

In `customer_profiles.csv`, check the rule "spending is zero if and only if there is no order" on the customers whose spending is **known**. How many customers break it? What do you conclude about deducing the 101 missing spending values?

### Exercise 1.3 ⭐⭐ — The mechanism behind missing spending (section 1.1.3)

Among the customers **who placed at least one order**, is spending missing at random? Test its dependence on age class and on acquisition channel with a chi-square test, and compute the share of missing values.

### Exercise 1.4 ⭐ — The thresholds by hand (section 1.2.2)

For the nine amounts 20, 25, 30, 35, 40, 45, 50, 60, and 260: compute by hand the quartiles (with the median of each half, or with pandas' linear interpolation), the interquartile range, and the thresholds of the 1.5 × IQR rule, then the classic z-score of 260 and its robust z-score. What does each method flag?

### Exercise 1.5 ⭐⭐ — Capping at 95%, 99%, 99.9% (section 1.2.4)

On the **true** annual spending (`customer_profiles_truth.csv`), cap the values at the 95th, 99th, and 99.9th percentiles. For each cap, give the mean, the standard deviation, and the share of revenue that is "cut off".

### Exercise 1.6 ⭐ — Duplicates in a small table (section 1.3.1)

Here is a table of six rows. How many exact duplicates are there? How many if you look only at `ticket` and `item`? What does `keep=False` do?

```python
small = pd.DataFrame({"ticket": ["T1", "T1", "T2", "T2", "T3", "T3"], "item": ["Vase", "Vase", "Throw", "Bowl", "Bowl", "Bowl"],
                      "quantity": [1, 1, 2, 1, 1, 2], "amount": [20.0, 20.0, 60.0, 15.0, 15.0, 30.0]})
```

### Exercise 1.7 ⭐⭐ — The most recent or the most complete? (section 1.3.4)

On the CRM (without the test rows), group the rows by normalized email. Compare two merging rules: for each email, keep the row with the most **recent** `signup_date`, or the most **complete** row (the fewest empty columns). In each case, how many postal codes are missing after merging?

### Exercise 1.8 ⭐⭐ — Correcting "by eye" (section 1.4.2)

In the website's export, correct the change of unit by dividing by 100 **all** the values above \$1,000 (and nothing else). Compare the result with the truth: how many orders are badly corrected, and in which direction? Why is a **dated** correction better?

### Exercise 1.9 ⭐⭐⭐ — A thirteenth file (section 1.4.6)

In January 2026, the cash register software sends a file in yet another format: tab separator, dates as `YYYY-MM-DD`. Here is its content (written to a temporary file by the code below). `C.read_register` cannot read it. Write a **more general** version of the function, which detects the separator among `;`, `,`, and tab, as well as the date format, then check the displayed total.

```python
content = "Register export - Shop\t\t\t\t\t\t\t\nPeriod: January 2026\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\nTicket\tDate\tTime\tItem\tCategory\tQty\tUnit price\tAmount\nT90001\t2026-01-02\t10:05\tThrow nordic\tHome\t1\t22.56\t22.56\nT90001\t2026-01-02\t10:05\tVase matte\tDécor\t2\t14.90\t29.80\n\t\t\t\t\t\tTotal\t52.36\n"
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
file13 = os.path.join(folder, "register_2026-01.csv")
open(file13, "w", encoding="utf-8").write(content)
```

### Exercise 1.10 ⭐⭐ — Normalizing phone numbers (section 1.5.3)

Apply a normalization to ten digits starting with 0 to the numbers below (mixed formats, two of them invalid). Which ones do you **reject**, and why?

```python
numbers = ["01 23 45 67 89", "01.23.45.67.89", "0123456789", "(0)1 23456789", "+99 1 23 45 67 89", "12 34 56", "01 23 45 67 8A"]
```

### Exercise 1.11 ⭐⭐ — Group median against group mean (section 1.6.2)

On the missing incomes of `customer_profiles.csv`, impute with the **median** of each group (age class × channel), then with the **mean** of each group. Compare the individual error, the bias of the mean, and the final standard deviation with the truth. Which one should you choose, and why is the difference in individual error small?

### Exercise 1.12 ⭐⭐⭐ — An MNAR mechanism of your own making, and a δ to choose (section 1.6.4)

Starting from the **true** satisfaction, delete the values below 3 with probability 0.5 (and the others with probability 0.05). Compute the observed mean and the bias. With a sweep, look for the shift δ which, subtracted from the values imputed by the mean, recovers the true mean. In real life, how would you choose δ without knowing the truth?

## Solutions

### Solution 1.1

```python
raw = pd.read_csv(os.path.join(D, "crm_customers.csv"))
text = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
zero = text["postal_code"].str.startswith("0", na=False)
print("no option:", raw["postal_code"].dtype, "| missing", int(raw["postal_code"].isna().sum()), "| with dtype=str:", text["postal_code"].dtype, "| missing", int(text["postal_code"].isna().sum()))
print("codes starting with 0, read with no option:", raw.loc[zero, "postal_code"].head(3).tolist(), "| as text:", text.loc[zero, "postal_code"].head(3).tolist())
```
<!--output-->
```text
no option: float64 | missing 424 | with dtype=str: str | missing 424
codes starting with 0, read with no option: [5723.0, 9321.0, 5723.0] | as text: ['05723', '09321', '05723']
```

With no option, pandas reads the column as **decimal numbers** (`float64`, because of the missing values): the code `05723` becomes `5723.0`, and the leading zero is **lost for good** (you would have to reinvent it with `zfill(5)`, assuming that all codes have five digits). With `dtype=str`, the code stays `05723`. The number of missing values is the same, but the column no longer has the same meaning. **Rule**: identifiers are read as text.

### Solution 1.2

```python
known = profile.dropna(subset=["spend_2025"])
print("customers with known spending:", len(known))
print("zero spending AND orders > 0:", int(((known["spend_2025"] == 0) & (known["orders_2025"] > 0)).sum()))
print("spending > 0 AND no order:", int(((known["spend_2025"] > 0) & (known["orders_2025"] == 0)).sum()))
```
<!--output-->
```text
customers with known spending: 5703
zero spending AND orders > 0: 0
spending > 0 AND no order: 0
```

The rule has **no exception** among the customers whose spending is known (both counts of violations are zero). You can therefore apply the deduction to the 101 missing spending values of the customers with no order, with the confidence that comes from a rule checked on more than 5,700 cases. It is safer than any statistical imputation.

### Solution 1.3

```python
buyers = profile[profile["orders_2025"] > 0].copy()
buyers["age_class"] = pd.cut(buyers["age"], [0, 29, 44, 59, 200])
print("customers with orders:", len(buyers), "| spending missing:", int(buyers["spend_2025"].isna().sum()), f"({buyers['spend_2025'].isna().mean() * 100:.1f}%)")
for v in ["age_class", "acquisition_channel"]:
    print(v, "p =", round(chi2_contingency(pd.crosstab(buyers[v], buyers["spend_2025"].isna()))[1], 3))
```
<!--output-->
```text
customers with orders: 3875 | spending missing: 196 (5.1%)
age_class p = 0.974
acquisition_channel p = 0.579
```

Among the 3,875 customers who placed an order, spending is missing for 5.1%, with no visible dependence on age or channel (p-values of 0.97 and 0.58): this is compatible with an **MCAR** mechanism. It agrees with application 1.2: neither age, nor channel, nor the number of orders explains the absence of spending.

### Solution 1.4

```python
v = pd.Series([20, 25, 30, 35, 40, 45, 50, 60, 260])
q1, q3 = v.quantile([0.25, 0.75])
print("Q1 =", q1, "| Q3 =", q3, "| IQR =", q3 - q1, "| thresholds:", q1 - 1.5 * (q3 - q1), "and", q3 + 1.5 * (q3 - q1))
mad = (v - v.median()).abs().median()
print("classic z of 260:", round((260 - v.mean()) / v.std(), 2), "| robust z of 260:", round(0.6745 * (260 - v.median()) / mad, 2), "| MAD =", mad)
```
<!--output-->
```text
Q1 = 30.0 | Q3 = 50.0 | IQR = 20.0 | thresholds: 0.0 and 80.0
classic z of 260: 2.63 | robust z of 260: 14.84 | MAD = 10.0
```

By hand: the sorted values take ranks 0 to 8; with linear interpolation, $Q_1$ is at rank 2 (30) and $Q_3$ at rank 6 (50), so the IQR is 20 and the thresholds are $30-30=0$ and $50+30=80$: **260 is flagged**. (With the median of each half, leaving out the central 40, $Q_1=27.5$ and $Q_3=55$: the thresholds become −13.75 and 96.25, and the conclusion is the same.) The **classic z-score** of 260 is about 2.6 (the mean, 62.8, and the standard deviation, 75, are both pulled up by 260 itself): below the threshold of 3, **260 is not flagged**; this is masking. It could not even have been flagged: with $n$ values, a z-score never exceeds $(n-1)/\sqrt{n}$, or 2.67 for $n=9$, however extreme the value. The **robust z-score** is 14.8 (the MAD is 10): **260 is flagged**. Two methods out of three spot it; on a small sample, the classic z-score is the least reliable.

### Solution 1.5

```python
spend = truth["spend_2025"]
print(f"truth: mean {spend.mean():.1f}, standard deviation {spend.std():.1f}")
for q in (0.95, 0.99, 0.999):
    cap = spend.quantile(q)
    cut = (spend - spend.clip(upper=cap)).sum() / spend.sum()
    print(f"cap at percentile {q * 100:<4g} (${cap:7.1f}): mean {spend.clip(upper=cap).mean():6.1f} | standard deviation {spend.clip(upper=cap).std():6.1f} | share of revenue cut off {cut * 100:4.1f}%")
```
<!--output-->
```text
truth: mean 220.8, standard deviation 318.0
cap at percentile 95   ($  842.9): mean  202.0 | standard deviation  252.1 | share of revenue cut off  8.5%
cap at percentile 99   ($ 1452.0): mean  217.3 | standard deviation  300.0 | share of revenue cut off  1.6%
cap at percentile 99.9 ($ 2230.8): mean  220.3 | standard deviation  314.4 | share of revenue cut off  0.2%
```

The lower the cap, the more the mean and above all the standard deviation decrease, and the larger the share of revenue that is "cut off": capping at the 95th percentile (\$843) removes 8.5% of revenue and brings the standard deviation from \$318 down to \$252, capping at the 99th (\$1,452) removes 1.6%, and capping at the 99.9th only 0.2%. The cap is a **slider** between "a stable mean" and "the truth of the big customers": you choose it according to the question (a mean used for monitoring tolerates the cap, a revenue calculation does not).

### Solution 1.6

```python
print("exact duplicates:", int(small.duplicated().sum()), "| on (ticket, item):", int(small.duplicated(["ticket", "item"]).sum()))
print(small[small.duplicated(["ticket", "item"], keep=False)].index.tolist(), "| keep=False marks all the copies, the first one included")
```
<!--output-->
```text
exact duplicates: 1 | on (ticket, item): 2
[0, 1, 4, 5] | keep=False marks all the copies, the first one included
```

There is **1 exact duplicate** (the line T1, Vase, 1, \$20, repeated). On `(ticket, item)` alone, there are **2**: T1/Vase, but also T3/Bowl (the quantity differs: 1 and 2). The latter is **not** a duplicate, but two lines of the same ticket for the same item (two purchases, or a typing error): the key was too **loose**. `keep=False` marks **all** the copies, the first one included, which is useful for displaying and examining them (whereas `keep="first"` marks only the later ones).

### Solution 1.7

```python
c = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
c = c[c["email"].str.strip().str.lower() != "test@example.com"].dropna(subset=["email"]).copy()
c["email_key"] = c["email"].str.strip().str.lower()
c["signup"] = pd.to_datetime(c["signup_date"], format="%d/%m/%Y")
c["missing"] = c[["phone", "postal_code", "birth_date"]].isna().sum(axis=1)
recent = c.sort_values(["email_key", "signup"], kind="stable").drop_duplicates("email_key", keep="last")
complete = c.sort_values(["email_key", "missing"], kind="stable").drop_duplicates("email_key", keep="first")
merged = c.sort_values(["email_key", "missing"], kind="stable").groupby("email_key").first()
print("rows:", len(c), "| records:", len(complete), "| equal signup dates within the groups of duplicates:", bool((c.groupby("email_key")["signup"].nunique() <= 1).all()))
print("missing postal codes: most recent row", int(recent["postal_code"].isna().sum()), "| most complete row", int(complete["postal_code"].isna().sum()), "| column-by-column merge", int(merged["postal_code"].isna().sum()))
```
<!--output-->
```text
rows: 6769 | records: 6092 | equal signup dates within the groups of duplicates: False
missing postal codes: most recent row 368 | most complete row 328 | column-by-column merge 328
```

Choosing **the most recent row** leaves **368** postal codes missing; choosing **the most complete row** leaves **328**, and so does the **column-by-column merge** (`groupby(...).first()` takes, for each column, the first **non-empty** value): for the postal code, the most complete row already has what the other copies know, so the merge gains nothing more. The "most recent" criterion has almost no power to discriminate: the copies of one customer repeat the **same signup date** (the only groups with different dates are the three emails shared by two distinct customers), and the row kept then depends on the order of the file. Choose the criterion according to what really **distinguishes** the copies.

### Solution 1.8

```python
x = site.merge(pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref").query("defect != 'test'"), on="order_ref")
x["by_eye"] = np.where(x["total_n"] > 1000, x["total_n"] / 100, x["total_n"])
gap = x["by_eye"] - x["true_total"]
bad = gap.abs() > 0.01
print("orders badly corrected:", int(bad.sum()), "out of", len(x), "| too small:", int((gap < -0.01).sum()), "| too large:", int((gap > 0.01).sum()))
print("lowest total in cents among the badly corrected orders:", int(x.loc[bad, "total_n"].min()), "| highest:", int(x.loc[bad, "total_n"].max()), "| earliest date:", x.loc[bad, "dt"].min().date())
print(f"error on the sum of the totals: {gap.sum() / x['true_total'].sum() * 100:+.1f}%")
```
<!--output-->
```text
orders badly corrected: 49 out of 6199 | too small: 0 | too large: 49
lowest total in cents among the badly corrected orders: 239 | highest: 917 | earliest date: 2025-09-17
error on the sum of the totals: +4.4%
```

The correction "by eye" misses 49 orders, **all one hundred times too large**: they are orders placed **after September 15** whose total, **in cents**, is below 1,000 (so less than \$10): the threshold on the value does not divide them. They are few, because small orders are rare, but they are enough to inflate the sum by 4.4%. The threshold confuses **the level of a value** with **its unit**. The **dated** correction relies on the only reliable piece of information: the date when the system changed, which we detected (application 1.5) and checked.

### Solution 1.9

```python
def read_register2(file):
    raw = open(file, "rb").read()
    try:
        lines, enc = raw.decode("utf-8-sig").splitlines(), "utf-8"
    except UnicodeDecodeError:
        lines, enc = raw.decode("cp1252").splitlines(), "cp1252"
    is_header = lambda l: re.match(r'^"?(Ticket no\.|Ticket)', l) is not None
    i0 = next(i for i, l in enumerate(lines) if is_header(l))
    sep = max([";", ",", "\t"], key=lambda s: lines[i0].count(s))
    total = float(lines[-1].split(sep)[-1].strip('"').replace(",", "."))
    t = pd.read_csv(io.StringIO("\n".join([lines[i0]] + [l for l in lines[i0 + 1:-1] if not is_header(l)])), sep=sep, dtype=str)
    t.columns = [c.replace("Ticket no.", "ticket").replace("Ticket", "ticket").replace("Quantity", "Qty") for c in t.columns]
    t = t.rename(columns={"Date": "date", "Time": "time", "Item": "item", "Category": "category", "Qty": "quantity", "Unit price": "unit_price", "Amount": "amount"})
    for c in ("unit_price", "amount"):
        t[c] = pd.to_numeric(t[c].str.replace(",", "."), errors="coerce")
    fmt = "%Y-%m-%d" if re.fullmatch(r"\d{4}-\d\d-\d\d", t["date"].iloc[0]) else ("%d/%m/%y" if len(t["date"].iloc[0]) == 8 else "%d/%m/%Y")
    t["date"] = pd.to_datetime(t["date"], format=fmt)
    t["quantity"] = t["quantity"].astype(int)
    return t, total, f"{enc}, separator {sep!r}"
```

```python
t13, total13, desc13 = read_register2(file13)
print(desc13, "| lines:", len(t13), "| sum read:", round(t13["amount"].sum(), 2), "| displayed total:", total13, "| dates:", t13["date"].dt.strftime("%Y-%m-%d").tolist())
print("the old function on the same file:", end=" ")
try:
    C.read_register(file13)
except Exception as e:
    print(type(e).__name__)
```
<!--output-->
```text
utf-8, separator '\t' | lines: 2 | sum read: 52.36 | displayed total: 52.36 | dates: ['2026-01-02', '2026-01-02']
the old function on the same file: ValueError
```

Two changes are enough: the separator is chosen as **the most frequent character** in the header (among three candidates), and the date format is **deduced from the shape** of the first date. The sum read (\$52.36) matches the displayed total. Generalizing has a cost: each new variant of the format means going back to the function. One more reason to obtain from the team that produces the export a **stable, documented format** (CSV in UTF-8, always the same separator, ISO dates).

### Solution 1.10

```python
def phone(s):
    digits = re.sub(r"\D", "", s)
    if s.startswith("+"):
        digits = "0" + digits[2:]
    return digits if re.fullmatch(r"0\d{9}", digits) else None
for n in numbers:
    print(f"{n:22s} -> {phone(n)}")
```
<!--output-->
```text
01 23 45 67 89         -> 0123456789
01.23.45.67.89         -> 0123456789
0123456789             -> 0123456789
(0)1 23456789          -> 0123456789
+99 1 23 45 67 89      -> 0123456789
12 34 56               -> None
01 23 45 67 8A         -> None
```

The first five numbers come down to `0123456789`. "+99 1 23 45 67 89" is accepted **because** the two-digit country code is replaced with 0: this is an assumption (the country code is not checked) that must be documented. "12 34 56" is **rejected** (six digits: too short), and so is "01 23 45 67 8A" (the `A` disappears with `\D`, leaving only nine digits). It is better to reject an invalid value than to invent one.

### Solution 1.11

```python
m = profile["annual_income"].isna()
profile["age_class2"] = pd.cut(profile["age"], [0, 29, 44, 59, 200])
for name in ("median", "mean"):
    imp = profile.groupby(["age_class2", "acquisition_channel"], observed=True)["annual_income"].transform(name)
    full = profile["annual_income"].where(~m, imp)
    print(f"group {name:6s}: typical error {np.sqrt(((imp[m] - truth.loc[m, 'annual_income']) ** 2).mean()):8.0f} | bias of the mean {full.mean() - truth['annual_income'].mean():6.0f} | standard deviation {full.std():8.0f}")
```
<!--output-->
```text
group median: typical error    10352 | bias of the mean   -320 | standard deviation    10400
group mean  : typical error    10180 | bias of the mean    -24 | standard deviation    10365
```

The group **mean** does slightly better here: an individual error of \$10,180 against \$10,352, and above all a **bias of the mean of −\$24 against −\$320**. The reason is simple: the distribution of incomes is skewed (the median of a group is below its mean), so imputing the median **pulls the mean down**. The difference in individual error is small because **the group explains little of the income**: whatever the central value, individual uncertainty dominates. Choose the median if you want to be robust to extremes, the mean if you want to **preserve the mean**.

### Solution 1.12

```python
rng = np.random.default_rng(3)
sat = truth["avg_satisfaction"]
gone = rng.random(len(sat)) < np.where(sat < 3, 0.5, 0.05)
obs = sat.where(~gone)
print("share missing:", round(gone.mean() * 100, 1), "% | true mean:", round(sat.mean(), 3), "| observed mean:", round(obs.mean(), 3), "| bias:", round(obs.mean() - sat.mean(), 3))
for delta in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
    print(f"delta {delta:.1f}: mean after imputation {obs.where(~gone, obs.mean() - delta).mean():.3f}")
print("real shift between respondents and nonrespondents:", round(obs.mean() - sat[gone].mean(), 3))
```
<!--output-->
```text
share missing: 12.1 % | true mean: 3.729 | observed mean: 3.808 | bias: 0.079
delta 0.0: mean after imputation 3.808
delta 0.1: mean after imputation 3.796
delta 0.2: mean after imputation 3.784
delta 0.3: mean after imputation 3.772
delta 0.4: mean after imputation 3.760
delta 0.5: mean after imputation 3.748
delta 0.6: mean after imputation 3.735
delta 0.7: mean after imputation 3.723
real shift between respondents and nonrespondents: 0.653
```

The absence removes mostly the less satisfied customers: the observed mean (3.81) is higher than the truth (3.73), a positive bias of 0.08 points. The sweep shows that the mean after imputation depends **linearly** on δ, and that it passes through the true mean between δ = 0.6 and δ = 0.7. The exact value is on the last line, the real gap between respondents and nonrespondents (0.65 points): with 12% missing, you have to subtract 0.65 from the imputed values to make up for a bias of 0.08. This gap can be obtained **only with the truth**. In real life, you choose δ **from an external source** (a follow-up survey of a sample of nonrespondents, which measures the real gap), or you present **several values** of δ, saying how the conclusion changes: this is a sensitivity analysis, not a correction.
