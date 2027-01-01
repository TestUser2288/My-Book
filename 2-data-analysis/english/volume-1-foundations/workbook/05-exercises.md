# Chapter 5: Data Types, Data Collection, and Survey Design — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 5 of the book. It contains **eight guided applications** (small studies that you redo on the shop's data) and **twelve exercises** of increasing difficulty (⭐ by hand, ⭐⭐ calculation then code, ⭐⭐⭐ a more open study), all with solutions. Applications 5.7 and 5.8 use the book's **local mini-server** (section 5.5): no outside network access.

```python
import sys, io, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import requests
import tools_ch05 as O

T = O.load()
cust, orders, lines, prod, ret, days, survey = (T[k] for k in ["customers", "orders", "lines", "products", "returns", "days", "survey"])
inv = O.invited(orders, cust)
survey_u, straight = O.clean_survey(survey)
print(len(cust), len(orders), len(lines), len(inv), len(survey), len(survey_u))
```
<!--output-->
```text
6000 36395 83905 3875 958 931
```

## Applications

### Application 5.1 — A table's identity card (sections 5.1 and 5.2)

**Goal.** Write a function that describes any table: rows, columns, type, number of distinct values, share of empty cells. It is the first thing to do with an unknown file.

**Step 1 — the function.** For each column: type, number of distinct values, and share of empty cells.

```python
def profile(d):
    return pd.DataFrame({"type": d.dtypes.astype(str), "distinct": d.nunique(), "empty %": (100 * d.isna().mean()).round(1)})
print(profile(orders).to_string())
```
<!--output-->
```text
                         type  distinct  empty %
order_id                int64     36395      0.0
order_date     datetime64[us]      1096      0.0
order_time                str       840      0.0
customer_id             int64      4806      0.0
channel                   str         3      0.0
delivery_mode             str         3      0.0
promo_code                str         3     84.2
```

**Step 2 — find the grain and the key.** A column whose values are all distinct is a **candidate key**. Check this for each table.

```python
for name, d in [("customers", cust), ("orders", orders), ("lines", lines), ("returns", ret), ("products", prod)]:
    keys = [c for c in d.columns if d[c].is_unique]
    print(f"{name:10s} {len(d):>6d} rows; columns with unique values: {keys}")
```
<!--output-->
```text
customers    6000 rows; columns with unique values: ['customer_id']
orders      36395 rows; columns with unique values: ['order_id']
lines       83905 rows; columns with unique values: ['line_id']
returns      5002 rows; columns with unique values: ['return_id', 'line_id']
products      120 rows; columns with unique values: ['product_id']
```

**Step 3 — candidates for the categorical type.** Text columns with few categories are worth converting: you save memory and avoid typos.

```python
for name, d in [("orders", orders), ("customers", cust), ("survey", survey)]:
    cand = [c for c in d.columns if str(d[c].dtype) in ("str", "object", "string") and d[c].nunique() <= 20]
    print(name, "->", cand)
```
<!--output-->
```text
orders -> ['channel', 'delivery_mode', 'promo_code']
customers -> ['city', 'acquisition_channel']
survey -> ['channel', 'age_band', 'comment']
```

**Reading the result.** Each of the shop's tables has a unique key (`customer_id`, `order_id`, `line_id`, `return_id`, `product_id`); in `returns`, `line_id` is unique too, because a line is returned only once; the `promo_code` column is 84% empty (these are the orders without a code, see 5.1.3) and `advice_satisfaction` is 59% empty (not applicable outside the Shop channel). In step 3, `comment` appears among the candidates only because our simulated texts repeat themselves: genuine free text is not a category. An identity card produced at reading time, and updated after each cleaning, is worth more than a hundred comments.

**Going further.** Add the minimum and maximum of the numeric columns and the dates to the card, and detect unexpected values (a negative quantity, a date in the future).

### Application 5.2 — Reading with the right types (section 5.1.3)

**Goal.** Measure what an automatic reading costs: memory used and wrong statistical types.

**Step 1 — raw reading, then declared reading.**

```python
raw = pd.read_csv("data/orders.csv")
typed = pd.read_csv("data/orders.csv", dtype={"channel": "category", "delivery_mode": "category", "promo_code": "category"}, parse_dates=["order_date"])
print(raw.dtypes.astype(str).to_dict()); print(typed.dtypes.astype(str).to_dict())
```
<!--output-->
```text
{'order_id': 'int64', 'order_date': 'str', 'order_time': 'str', 'customer_id': 'int64', 'channel': 'str', 'delivery_mode': 'str', 'promo_code': 'str'}
{'order_id': 'int64', 'order_date': 'datetime64[us]', 'order_time': 'str', 'customer_id': 'int64', 'channel': 'category', 'delivery_mode': 'category', 'promo_code': 'category'}
```

**Step 2 — memory used.**

```python
for name, d in [("raw", raw), ("declared", typed)]:
    print(name, round(d.memory_usage(deep=True).sum() / 1e6, 2), "MB")
```
<!--output-->
```text
raw 3.27 MB
declared 1.46 MB
```

**Step 3 — what a real date allows.** From a string, you can get the month only by cutting it up by hand; with a date, it is immediate. Count the orders per month in 2025.

```python
print(typed[typed["order_date"].dt.year == 2025].groupby(typed["order_date"].dt.month).size().to_string())
```
<!--output-->
```text
order_date
1      963
2      741
3      890
4      971
5     1021
6     1000
7      963
8      788
9     1097
10    1150
11    1509
12    1853
```

**Step 4 — an identifier is not for computing.** Show that a mean of identifiers "works" and means nothing.

```python
print("mean of customer_id:", round(cust["customer_id"].mean(), 1), "| middle of the range:", (cust["customer_id"].min() + cust["customer_id"].max()) / 2)
```
<!--output-->
```text
mean of customer_id: 3000.5 | middle of the range: 3000.5
```

**Reading the result.** Declaring the types reduces memory from 3.3 to 1.5 MB, makes the dates usable (12,946 orders in 2025, from 741 in February to 1,853 in December), and protects you from absurd operations. The gain in memory matters only for large tables; the gain in **meaning** always matters.

### Application 5.3 — The grain trap (section 5.1.4)

**Goal.** Correctly compute the average order value, the number of orders, and the number of customers by channel, from a joined table.

**Step 1 — the naive join.**

```python
j = lines.merge(orders[["order_id", "customer_id", "channel"]], on="order_id")
print(len(j), "rows; distinct orders:", j["order_id"].nunique(), "; distinct customers:", j["customer_id"].nunique())
print("mean amount per line:", round(j["amount"].mean(), 2))
```
<!--output-->
```text
83905 rows; distinct orders: 36395 ; distinct customers: 4806
mean amount per line: 43.54
```

**Step 2 — go back up to the right grain before computing.** Aggregate by order first, then compute the mean.

```python
order_values = j.groupby(["order_id", "channel"], as_index=False)["amount"].sum()
print(order_values.groupby("channel")["amount"].agg(orders="count", average_order="mean").round(1).to_string())
```
<!--output-->
```text
         orders  average_order
channel                       
Shop      16975          100.9
Social     3957          100.5
Website   15463           99.8
```

**Step 3 — the customer is another grain.** The mean revenue **per customer** is neither the order value nor the amount of a line: aggregate by customer.

```python
per_customer = j.groupby("customer_id")["amount"].sum()
print(f"${per_customer.mean():.1f} per customer (over 3 years); median: ${per_customer.median():.1f}")
```
<!--output-->
```text
$760.1 per customer (over 3 years); median: $474.0
```

**Reading the result.** The same file gives a "mean amount" of \$43.54 (per line), an average order value of \$100.38 (per order), and a mean revenue of \$760 per customer over three years: three correct answers to three different questions. The mean is higher than the median (\$474): a few big customers pull the mean up, as chapter 1 explains.

### Application 5.4 — Cleaning the survey and computing an NPS (sections 5.3.5 and 5.3.6)

**Goal.** Apply cleaning rules written in advance, then compute the NPS by channel with its confidence interval. Check that the conclusion holds up when the speed threshold changes.

**Step 1 — the three filters.**

```python
sl = (survey["overall_satisfaction"] == 5) & (survey["delivery_satisfaction"] == 5) & (survey["price_satisfaction"] == 5)
doubles = survey.duplicated(subset=[c for c in survey.columns if c != "response_id"])
print("duplicates:", int(doubles.sum()), "| three ratings of 5:", int(sl.sum()), "| of which in less than 25 s:", int((sl & (survey["response_time_s"] < 25)).sum()))
```
<!--output-->
```text
duplicates: 27 | three ratings of 5: 105 | of which in less than 25 s: 35
```

**Step 2 — NPS by channel, with its interval.**

```python
clean = survey_u[~straight]
rows_ = []
for c in ["Shop", "Website", "Social"]:
    d = clean[clean["channel"] == c]
    v, m = O.nps(d["recommend_0_10"])
    rows_.append((c, len(d), round(v, 1), f"[{v - m:.1f}, {v + m:.1f}]"))
print(pd.DataFrame(rows_, columns=["channel", "n", "NPS", "95% CI"]).to_string(index=False))
```
<!--output-->
```text
channel   n   NPS         95% CI
   Shop 369  -0.5    [-9.0, 7.9]
Website 416 -38.7 [-46.2, -31.2]
 Social 112 -23.2  [-38.1, -8.4]
```

**Step 3 — sensitivity to the speed threshold.** Vary the threshold (15, 25, 40 seconds) and look at the number of responses removed and the overall NPS.

```python
for threshold in (15, 25, 40):
    u, s = O.clean_survey(survey, fast_threshold=threshold)
    print(f"threshold {threshold:>2d} s: {int(s.sum()):>3d} removed; NPS {O.nps(u[~s]['recommend_0_10'])[0]:.1f}; satisfaction {u[~s]['overall_satisfaction'].mean():.3f}")
```
<!--output-->
```text
threshold 15 s:  19 removed; NPS -21.6; satisfaction 3.607
threshold 25 s:  34 removed; NPS -21.1; satisfaction 3.584
threshold 40 s:  43 removed; NPS -22.2; satisfaction 3.570
```

**Reading the result.** The three thresholds remove 19, 34, and 43 responses; the overall NPS varies from −22.2 to −21.1, without changing the conclusion. The Shop channel stands apart from the Website channel by its NPS, whereas the interval for Social, based on few responses, is wide. When a result does not depend on the threshold you choose, you can report it with a clear conscience; when it does, you must say so.

### Application 5.5 — Respondents against people invited: weighting (sections 5.3.3 and 5.3.4)

**Goal.** Compare the respondents with the invited population on several variables, then test the effect of **several** weightings on the mean satisfaction.

**Step 1 — comparison on what we know about the people invited.** We use the identified respondents.

```python
resp = survey_u.dropna(subset=["customer_id"]).astype({"customer_id": int}).merge(inv[["customer_id", "loyalty_card", "days_since", "city"]], on="customer_id")
print(f"loyalty card: invited {100 * inv['loyalty_card'].mean():.1f}% | respondents {100 * resp['loyalty_card'].mean():.1f}%")
print(f"recent (≤ 60 d): invited {100 * (inv['days_since'] <= 60).mean():.1f}% | respondents {100 * (resp['days_since'] <= 60).mean():.1f}%")
```
<!--output-->
```text
loyalty card: invited 35.6% | respondents 39.8%
recent (≤ 60 d): invited 54.0% | respondents 59.0%
```

**Step 2 — weighting by channel and age, then by loyalty and recency.** For the second one, we restrict ourselves to the identified respondents.

```python
def weighted_mean(d, pop, columns, y="overall_satisfaction"):
    p = pop.groupby(columns).size() / len(pop)
    q = d.groupby(columns).size() / len(d)
    w = d.join((p / q).rename("w"), on=columns)["w"]
    return np.average(d[y], weights=w)
inv["recent"] = (inv["days_since"] <= 60).astype(int); resp["recent"] = (resp["days_since"] <= 60).astype(int)
print("raw mean: all", round(survey_u["overall_satisfaction"].mean(), 3), "| identified", round(resp["overall_satisfaction"].mean(), 3))
print("weighted channel × age (all):", round(weighted_mean(survey_u, inv, ["channel", "age_band"]), 3), "| loyalty × recency (identified):", round(weighted_mean(resp, inv, ["loyalty_card", "recent"]), 3))
```
<!--output-->
```text
raw mean: all 3.636 | identified 3.622
weighted channel × age (all): 3.633 | loyalty × recency (identified): 3.611
```

**Step 3 — the built-in truth.**

```python
v = O.satisfaction_truth(inv, repetitions=200)
print({k: round(x, 3) for k, x in v.items() if k.startswith("sat")})
```
<!--output-->
```text
{'sat_population': 3.607, 'sat_respondents': 3.615}
```

**Reading the result.** Both weightings move the mean very little: from 3.636 to 3.633 for channel × age, from 3.622 to 3.611 for loyalty × recency; both stay close to the truth (3.607). The point of the recipe is not to produce spectacular gaps: it serves to **check that the conclusion does not depend on it**.

### Application 5.6 — Sampling designs and sample size (section 5.4)

**Goal.** Measure how the precision of an estimate varies with the sample size, and compare the designs.

**Step 1 — the reference population.**

```python
pop = O.spending_2025(orders, lines, cust)
print(f"{len(pop)} active customers; mean 2025 spending: ${pop['spend_2025'].mean():.1f}")
```
<!--output-->
```text
3875 active customers; mean 2025 spending: $341.9
```

**Step 2 — precision by sample size.** We compare simple random sampling for three sample sizes, with 300 repetitions each.

```python
res = {n: O.simulate_designs(pop, n=n, repetitions=300, seed=2)["simple_random"].std() for n in (100, 300, 900)}
print({n: round(float(s), 1) for n, s in res.items()}, "| ratio 100 → 900:", round(res[100] / res[900], 2))
```
<!--output-->
```text
{100: 33.4, 300: 18.6, 900: 10.6} | ratio 100 → 900: 3.14
```

**Step 3 — the four designs at equal size.**

```python
sim = O.simulate_designs(pop, n=300, repetitions=300, seed=2)
print(pd.DataFrame({"mean": sim.mean(), "standard deviation": sim.std()}).round(1).to_string())
```
<!--output-->
```text
                mean  standard deviation
simple_random  340.2                18.6
stratified     342.0                16.9
cluster        344.1                21.7
convenience    487.4                18.4
```

**Reading the result.** Multiplying the sample by nine divides the standard deviation by 3.14, close to $\sqrt 9=3$ (a little more than 3 is normal: 900 customers out of 3,875 is a sizable part of the population, and the finite population correction comes into play): precision grows as the **square root** of the size, so the **cost** of precision grows as its square. Stratified sampling is the most precise, and the convenience sample is biased by \$145: a larger sample would not correct it.

### Application 5.7 — A paginated, rate-limited API (section 5.5.2)

**Goal.** Write a client that retrieves the whole catalog despite the pagination and the rate limit, and checks it.

**Step 1 — start the local server.**

```python
server = O.MiniServer(prod, O.open_cities()).start()
url, key = server.url, {"X-API-Key": O.API_KEY}
print(requests.get(url + "/api/v1/products").status_code, requests.get(url + "/api/v1/products?page=1", headers=key).status_code)
```
<!--output-->
```text
401 200
```

**Step 2 — the client that resumes after a 429.** Wait for the delay indicated, then retry the same page, with a limit on the number of attempts so as not to loop forever.

```python
def read_api(per_page=20, max_tries=5):
    out, page, refusals = [], 1, 0
    while page:
        for attempt in range(max_tries):
            r = requests.get(url + "/api/v1/products", headers=key, params={"page": page, "per_page": per_page})
            if r.status_code != 429:
                break
            refusals += 1; time.sleep(int(r.headers["Retry-After"]))
        r.raise_for_status()
        body = r.json(); out += body["data"]; page = page + 1 if body["next"] else None
    return pd.DataFrame(out), refusals
api, refusals = read_api()
print(len(api), "products; at least one 429 refusal met:", refusals > 0)
```
<!--output-->
```text
120 products; at least one 429 refusal met: True
```

**Step 3 — use and check.** Compute the mean price by category from the API and compare it with the file.

```python
a = api.groupby("category")["selling_price"].mean().round(2); f = prod.groupby("category")["selling_price"].mean().round(2)
print(pd.DataFrame({"api": a, "file": f}).to_string()); print("identical:", bool((a == f).all()))
server.stop()
```
<!--output-->
```text
              api   file
category                
Bath        27.50  27.50
Cookware    34.75  34.75
Décor       38.05  38.05
Garden      51.75  51.75
Home        51.85  51.85
Stationery  11.35  11.35
identical: True
```

**Reading the result.** The client retrieves 120 products and meets at least one 429 refusal (the exact number depends on when the call is made, because the limit is measured in seconds); the mean prices by category are identical to those of the file. Without the retry loop, the program would have stopped at the first refusal; without `raise_for_status`, it would have failed further on with an obscure message, or taken an error message for data.

### Application 5.8 — Scraping a catalog politely (section 5.5.3)

**Goal.** Read the catalog pages while respecting `robots.txt`, extract the products, and build a reader that **withstands** a change of structure.

**Step 1 — the rules.**

```python
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
server = O.MiniServer(prod, O.open_cities()).start(); url = server.url
rp = RobotFileParser(url + "/robots.txt"); rp.read()
print("catalog:", rp.can_fetch("*", url + "/catalog"), "| stock:", rp.can_fetch("*", url + "/private/stock"), "| delay:", rp.crawl_delay("*"))
```
<!--output-->
```text
catalog: True | stock: False | delay: 1
```

**Step 2 — a reader that knows two structures.** Version 1 uses `div.product`; version 2 uses `article.item`.

```python
def price(txt):
    return float(txt.replace("USD", "").replace("$", "").replace(",", "").strip())
def read(html):
    s = BeautifulSoup(html, "html.parser")
    v1 = [{"product_id": int(c["data-id"]), "selling_price": price(c.select_one(".price").text)} for c in s.select("div.product")]
    v2 = [{"product_id": int(c["id"][1:]), "selling_price": price(c.select_one(".rate").text)} for c in s.select("article.item")]
    return v1 or v2
print(len(read(requests.get(url + "/catalog?page=1").text)), len(read(requests.get(url + "/catalog-v2?page=1").text)))
```
<!--output-->
```text
10 10
```

**Step 3 — three pages of each version, with the requested delay, then a comparison.**

```python
def pages(path, n=3):
    out = []
    for p in range(1, n + 1):
        out += read(requests.get(url + path, params={"page": p}).text); time.sleep(rp.crawl_delay("*"))
    return pd.DataFrame(out).sort_values("product_id").reset_index(drop=True)
p1, p2 = pages("/catalog"), pages("/catalog-v2")
print(len(p1), len(p2), "| same products and prices in both versions:", bool(p1.equals(p2)))
server.stop()
```
<!--output-->
```text
30 30 | same products and prices in both versions: True
```

**Reading the result.** The tolerant reader handles both structures and finds the same 30 products and the same prices. It is still fragile: a third structure would return zero rows. The right protection is a **count check** (compare with the expected number) that stops the collection instead of letting an empty table through.

## Exercises

### Exercise 5.1 ⭐ — Classifying variables (section 5.1.1)

For each of the following variables, give the **family** (nominal, ordinal, discrete quantitative, continuous quantitative, binary, date/time, text, identifier) and the **level of measurement**: (a) the order number; (b) the day's average temperature; (c) the satisfaction rating from 1 to 5; (d) a customer's city; (e) the amount of a line; (f) the time of the order; (g) whether the customer has a loyalty card; (h) the number of lines in an order; (i) the age band; (j) the free-text comment.

### Exercise 5.2 ⭐ — Which summary for which variable? (section 5.1.2)

(1) In group A, all ten answers on a 1 to 5 scale are 3; in group B, there are five 1s and five 5s. Compute the mean and the median of each group and say what each summary hides. (2) On `survey.overall_satisfaction`, compute the mean, the median, and the share of "4 or 5" **by channel**, and explain which summary you would show the owner.

### Exercise 5.3 ⭐ — Reading without losing anything (section 5.1.3)

The text `"ref;price;date;ok\nA007;1 299,90;04/11/2025;Y\nB012;45,00;05/11/2025;N\n"` is read with no options. Predict the resulting types by hand, then write the reading that keeps `ref` as text, reads the price as a decimal number, the date as a day/month/year date, and `ok` as a boolean.

### Exercise 5.4 ⭐⭐ — How many orders per customer? (section 5.1.4)

(1) From the joined table `order_lines` × `orders`, compute in two ways the mean number of orders per customer who ordered: by counting the lines (wrong) and by counting the distinct orders (right). (2) Compute the average order value by channel with the right method and explain the gap with the mean per line.

### Exercise 5.5 ⭐ — Cross-checking two sources (section 5.2.2)

The `daily_activity` table gives the number of orders and the revenue for each day. Check that it is **consistent** with the `orders` and `order_lines` tables: same total number of orders, same revenue per day, one row per day of the period with no gap and no duplicate.

### Exercise 5.6 ⭐⭐ — Making a file more anonymous (section 5.2.3)

In the customers table, the share of customers who are **unique** on (`city`, `birth_year`, `acquisition_channel`, `loyalty_card`) is high. Group the birth year by **decade**, recompute the share of unique customers and the size of the smallest group, then propose a further grouping that brings the minimum size to at least 5 (**5-anonymity**). What precision is lost?

### Exercise 5.7 ⭐ — Weighting by hand, then with code (section 5.3.4)

Among the people invited, 70% are customers with a card and 30% without; among respondents, 80% have a card and 20% do not. Customers with a card answer 3.9 on average, and the others 3.2. (1) Compute the weights, the raw mean, and the weighted mean. (2) Redo the calculation with code on the `loyalty_card` variable of the shop's identified respondents, restoring the composition of the invited population.

### Exercise 5.8 ⭐⭐ — Assumption-free bounds, by channel (section 5.3.4)

For each channel, compute the response rate (distinct responses over people invited in the channel), the mean satisfaction of the respondents, and the **bounds** on the satisfaction of the population obtained with no assumption about the nonrespondents. Which channel has the narrowest bounds, and why?

### Exercise 5.9 ⭐⭐ — An NPS by hand, then on the file (section 5.3.6)

(1) Out of 80 responses, there are 28 promoters, 20 detractors, and 32 passives: compute the NPS, its standard error, and its 95% interval. (2) How many responses would it take, with these same proportions, for the half-width of the interval to be less than 5 points? (3) On the cleaned file, compute the NPS of customers aged 55 to 64 and say whether it can be told apart from that of customers under 25.

### Exercise 5.10 ⭐⭐ — How many respondents to detect a wording effect? (section 5.4.1)

Simulate a split-ballot in which wording B raises the mean rating by 0.2 point (ratings rounded from 1 to 5, standard deviation of 1). For sample sizes of 100, 200, 400, and 800 per version, estimate the **power** with 500 repetitions: the share of experiments in which the confidence interval of the difference excludes zero.

### Exercise 5.11 ⭐ — Sizing a survey (section 5.4.3)

(1) How many responses do you need to estimate a proportion to within ±4 points (conservative case $p=0.5$)? (2) And if you expect $p\approx0.2$? (3) Correct for a population of 3,875 customers. (4) With a response rate of 24%, how many invitations?

### Exercise 5.12 ⭐⭐⭐ — A robust client for a weekly collection (section 5.5)

Write a function `collect()` that reads the catalog through the API, **checks** the result (number of products, unique identifiers, strictly positive prices, agreement with the file `products.csv`), and raises an explicit error if there is a problem. Test it on the normal server, then on a **degraded** version of the server (which you build by giving it a catalog cut down to 100 products): the function must then report the gap.

## Solutions

### Solution 5.1

| Variable | Family | Level |
|---|---|---|
| (a) order number | identifier | nominal |
| (b) the day's average temperature | continuous quantitative | interval |
| (c) rating from 1 to 5 | ordinal qualitative | ordinal |
| (d) city | nominal qualitative | nominal |
| (e) amount of a line | continuous quantitative | ratio |
| (f) time of the order | time | interval |
| (g) loyalty card | binary | nominal |
| (h) number of lines in an order | discrete quantitative | ratio |
| (i) age band | ordinal qualitative | ordinal |
| (j) free-text comment | text | — |

The three common mistakes: classifying (a) as "quantitative" because it is made of digits; classifying (c) as "continuous quantitative"; believing that (b) is a ratio variable (the Celsius zero is a convention).

### Solution 5.2

(1) Group A: mean 3, median 3. Group B: mean $(5\times1+5\times5)/10=3$, median 3 (the median of ten values, five 1s then five 5s, is the mean of the 5th and 6th values, which is 3). The two summaries are identical and **hide everything**: A is an indifferent group, B a polarized one. Only the **distribution** tells the groups apart.

(2) By channel:

```python
g = survey_u.groupby("channel")["overall_satisfaction"]
print(pd.DataFrame({"mean": g.mean(), "median": g.median(), "share 4-5": g.apply(lambda s: (s >= 4).mean())}).round(3).to_string())
```
<!--output-->
```text
          mean  median  share 4-5
channel                          
Shop     3.951     4.0      0.681
Social   3.517     4.0      0.509
Website  3.386     3.0      0.447
```

The Shop ranks first on the mean (3.95) and on the share of favorable answers (68%); the median, which is too coarse, does not separate it from Social. The **share of 4 or 5** is the summary that speaks most clearly to the owner ("68% of the Shop channel's respondents say they are satisfied"), and it assumes nothing about the distance between categories. Add the full distribution in an appendix.

### Solution 5.3

Read with no options, the table gives: `ref` as text ("A007", "B012": no trap here, but a code `007` would have become 7), `price` as **text** (because of the space and the comma), `date` as text, `ok` as text.

```python
t = "ref;price;date;ok\nA007;1 299,90;04/11/2025;Y\nB012;45,00;05/11/2025;N\n"
d = pd.read_csv(io.StringIO(t), sep=";", dtype={"ref": "string"}, decimal=",", thousands=" ", parse_dates=["date"], date_format="%d/%m/%Y", true_values=["Y"], false_values=["N"])
print(d.dtypes.astype(str).to_dict()); print([str(x) for x in d.iloc[0]])
```
<!--output-->
```text
{'ref': 'string', 'price': 'float64', 'date': 'datetime64[us]', 'ok': 'bool'}
['A007', '1299.9', '2025-11-04 00:00:00', 'True']
```

### Solution 5.4

```python
mm = lines.merge(orders[["order_id", "customer_id", "channel"]], on="order_id")
wrong = len(mm) / mm["customer_id"].nunique()
right = mm["order_id"].nunique() / mm["customer_id"].nunique()
per_line = mm["amount"].mean()
avg_order = mm.groupby(["order_id", "channel"])["amount"].sum().groupby("channel").mean()
print(round(wrong, 2), round(right, 2), round(per_line, 1)); print(avg_order.round(1).to_dict())
```
<!--output-->
```text
17.46 7.57 43.5
{'Shop': 100.9, 'Social': 100.5, 'Website': 99.8}
```

Counting the lines gives 17.5 "orders" per customer instead of 7.6. The average order value by channel is \$100.90 (Shop), \$99.77 (Website), and \$100.52 (Social); the mean per line (\$43.54) is that of an item sold, not of a purchase: an order has 2.31 lines on average.

### Solution 5.5

```python
m5 = lines.merge(orders[["order_id", "order_date"]], on="order_id")
revenue = m5.groupby("order_date")["amount"].sum().reindex(days["date"], fill_value=0).round(2)
count = orders.groupby("order_date").size().reindex(days["date"], fill_value=0)
all_days = pd.date_range(days["date"].min(), days["date"].max())
print("total number of orders:", days["order_count"].sum() == len(orders), "| same revenue per day:", bool(np.allclose(revenue.values, days["revenue"].values)))
print("same count per day:", bool((count.values == days["order_count"].values).all()), "| one row per day:", days["date"].is_unique and len(days) == len(all_days))
```
<!--output-->
```text
total number of orders: True | same revenue per day: True
same count per day: True | one row per day: True
```

All four checks are true: the summary table is **consistent** with the detail. In practice, a summary table maintained by hand drifts away from the detail; the cross-check is the fastest way to see it.

### Solution 5.6

```python
cust["decade"] = cust["birth_year"] // 10 * 10
cust["band"] = np.where(cust["birth_year"] < 1960, 1950, cust["decade"])      # everyone born before 1960 together
for name, cols in (("exact year, with the city", ["city", "birth_year", "acquisition_channel", "loyalty_card"]), ("decade, with the city", ["city", "decade", "acquisition_channel", "loyalty_card"]),
                   ("decade, without the city", ["decade", "acquisition_channel", "loyalty_card"]), ("wider bands, without the city", ["band", "acquisition_channel", "loyalty_card"])):
    t = cust.groupby(cols)["customer_id"].transform("size")
    print(f"{name:30s}: {100 * (t == 1).mean():4.1f}% unique; smallest group: {int(t.min())}")
```
<!--output-->
```text
exact year, with the city     : 26.4% unique; smallest group: 1
decade, with the city         :  2.1% unique; smallest group: 1
decade, without the city      :  0.0% unique; smallest group: 3
wider bands, without the city :  0.0% unique; smallest group: 16
```

With the exact year, 26.4% of the customers are unique; with the **decade**, 2.1%; if we also remove the city, nobody is unique any longer, but the smallest group still has only 3 people (customers born before 1950 are rare). By **grouping everyone born before 1960**, the smallest group grows to 16 people: the threshold of 5 is met. We solved anonymity by **losing the city** and coarsening the age: a geographic analysis is no longer possible on the shared file. The trade-off between usefulness and protection is a choice to document.

### Solution 5.7

(1) Weights: with a card $0.70/0.80=0.875$; without a card $0.30/0.20=1.5$. Raw mean: $0.8\times3.9+0.2\times3.2=3.76$; weighted: $0.7\times3.9+0.3\times3.2=3.69$. Weighting removes the 0.07 point due to the overrepresentation of customers with a card.

(2) On the data:

```python
resp7 = survey_u.dropna(subset=["customer_id"]).astype({"customer_id": int}).merge(inv[["customer_id", "loyalty_card"]], on="customer_id")
pi = inv["loyalty_card"].value_counts(normalize=True); pr = resp7["loyalty_card"].value_counts(normalize=True)
w = resp7["loyalty_card"].map(pi / pr)
print("share with a card: invited", round(pi[1], 3), "| respondents", round(pr[1], 3))
print("raw mean", round(resp7["overall_satisfaction"].mean(), 3), "| weighted", round(np.average(resp7["overall_satisfaction"], weights=w), 3))
```
<!--output-->
```text
share with a card: invited 0.356 | respondents 0.398
raw mean 3.622 | weighted 3.616
```

Weighting moves the mean from 3.622 to 3.616: loyalty does not set the respondents apart enough to change the conclusion.

### Solution 5.8

```python
inv_c = inv.groupby("channel").size(); resp_c = survey_u.groupby("channel")["overall_satisfaction"].agg(["size", "mean"])
tab = pd.DataFrame({"invited": inv_c, "responses": resp_c["size"], "rate": resp_c["size"] / inv_c, "mean": resp_c["mean"]})
tab["lower bound"] = tab["rate"] * tab["mean"] + (1 - tab["rate"]) * 1
tab["upper bound"] = tab["rate"] * tab["mean"] + (1 - tab["rate"]) * 5
print(tab.round(3).to_string())
```
<!--output-->
```text
         invited  responses   rate   mean  lower bound  upper bound
channel                                                            
Shop        1591        385  0.242  3.951        1.714        4.746
Social       453        116  0.256  3.517        1.645        4.620
Website     1831        430  0.235  3.386        1.560        4.621
```

The Social channel has the highest response rate (25.6%) and therefore the narrowest bounds, but they still cover 3.0 points on a scale that spans 4: no conclusion without an assumption. The lower the response rate, the greater the uncertainty: the width of the bounds is $4(1-r)$.

### Solution 5.9

(1) $p=28/80=0.35$, $d=20/80=0.25$; NPS $=+10$ points. Variance of one response: $0.35+0.25-0.10^2=0.59$; standard error $\sqrt{0.59/80}\approx0.0859$, or 8.6 points; 95% interval: $10\pm16.8$, so from −6.8 to +26.8 points: we do not know whether the NPS is positive.

(2) Half-width of 5 points: $1.96\sqrt{0.59/n}\le0.05$, so $n\ge 0.59\times(1.96/0.05)^2\approx 907$ responses.

(3) On the file:

```python
cleaned = survey_u[~straight]; nps_age = {}
for t in ["55-64", "under 25"]:
    d = cleaned[cleaned["age_band"] == t]["recommend_0_10"]; v_, m_ = O.nps(d)
    nps_age[t] = (v_, m_)
    print(f"{t:10s} n = {len(d):>3d}  NPS {v_:6.1f}  CI95 [{v_ - m_:.1f}, {v_ + m_:.1f}]")
(v1, m1), (v2, m2) = nps_age.values()
d_age, m_age = v2 - v1, np.sqrt(m1 ** 2 + m2 ** 2)
print(f"difference: {d_age:.1f} ± {m_age:.1f} points")
```
<!--output-->
```text
55-64      n = 119  NPS  -31.9  CI95 [-46.5, -17.4]
under 25   n =  87  NPS  -11.5  CI95 [-28.8, 5.8]
difference: 20.4 ± 22.6 points
```

Both intervals are very wide (few responses per band). It is the interval of the **difference** that decides (5.3.6): 20.4 ± 22.6 points; it contains zero, so **we cannot tell** the two bands apart. This is the price of cutting the data too finely.

### Solution 5.10

```python
rng = np.random.default_rng(10)
def power(n, effect=0.2, rep=500):
    ok = 0
    for _ in range(rep):
        a = np.clip(np.round(rng.normal(3.5, 1, n)), 1, 5); b = np.clip(np.round(rng.normal(3.5 + effect, 1, n)), 1, 5)
        ok += abs(b.mean() - a.mean()) > 1.96 * np.sqrt(a.var(ddof=1) / n + b.var(ddof=1) / n)
    return float(ok / rep)
pw = {n: power(n) for n in (100, 200, 400, 800)}
print(pw)
```
<!--output-->
```text
{100: 0.268, 200: 0.514, 400: 0.748, 800: 0.964}
```

Power goes from 27% (100 per version) to 96% (800 per version): to detect an effect of 0.2 point with a one-in-two chance, you need about 200 respondents per version; to be almost sure of detecting it, about 800. A small pilot cannot settle the question of a slightly leading wording.

### Solution 5.11

(1) $n_0=1.96^2\times0.25/0.04^2=600.25$, so **601** responses. (2) $n_0=1.96^2\times0.2\times0.8/0.04^2=384.16$, so **385**: a proportion far from 0.5 takes fewer responses. (3) Finite population correction: $600.25/(1+599.25/3{,}875)=519.9$, so **520**, and $384.16/(1+383.16/3{,}875)=349.6$, so **350** (round at the end, upward). (4) With a response rate of 24%: $520/0.24\approx 2{,}167$ invitations for the conservative case.

```python
for p in (0.5, 0.2):
    n0, n1 = np.ceil(O.n_corr(0.04, p=p)), np.ceil(O.n_corr(0.04, N=3875, p=p))      # always rounded up
    print(f"p = {p}: {n0:.0f} responses; finite population: {n1:.0f}; invitations at 24%: {np.ceil(n1 / 0.24):.0f}")
```
<!--output-->
```text
p = 0.5: 601 responses; finite population: 520; invitations at 24%: 2167
p = 0.2: 385 responses; finite population: 350; invitations at 24%: 1459
```

### Solution 5.12

```python
def collect(url, key, expected=120):
    out, page = [], 1
    while page:
        r = requests.get(url + "/api/v1/products", headers=key, params={"page": page, "per_page": 50})
        if r.status_code == 429:
            time.sleep(int(r.headers["Retry-After"])); continue
        r.raise_for_status(); c = r.json(); out += c["data"]; page = page + 1 if c["next"] else None
    d = pd.DataFrame(out)
    if len(d) != expected or not d["product_id"].is_unique or not (d["selling_price"] > 0).all():
        raise ValueError(f"doubtful collection: {len(d)} products (expected {expected})")
    gap = d.merge(prod[["product_id", "selling_price"]], on="product_id", suffixes=("", "_ref"))
    if not (gap["selling_price"] == gap["selling_price_ref"]).all():
        raise ValueError("prices differ from the reference file")
    return d
key = {"X-API-Key": O.API_KEY}
s1 = O.MiniServer(prod, O.open_cities()).start()
print("normal server:", len(collect(s1.url, key)), "products"); s1.stop()
s2 = O.MiniServer(prod.head(100), O.open_cities()).start()
try:
    collect(s2.url, key)
except ValueError as e:
    print("degraded server:", e)
s2.stop()
```
<!--output-->
```text
normal server: 120 products
degraded server: doubtful collection: 100 products (expected 120)
```

The function reports the gap instead of delivering an incomplete table. Remember the structure: **collect, check, and hand over only after the checks**. The same function, run every week, becomes a **test of the source**: if one day the catalog changes shape, this is what sounds the alarm before the analyses do.

```python hide
print("NUM c_pc_promo", round(float(orders["promo_code"].isna().mean()), 4)); print("NUM c_pc_advice", round(float(survey["advice_satisfaction"].isna().mean()), 4))
print("NUM c_mem_raw", round(float(raw.memory_usage(deep=True).sum() / 1e6), 3)); print("NUM c_mem_typed", round(float(typed.memory_usage(deep=True).sum() / 1e6), 3))
m25 = typed[typed["order_date"].dt.year == 2025].groupby(typed["order_date"].dt.month).size()
print("NUM c_n_2025", int(m25.sum())); print("NUM c_min_month", int(m25.min())); print("NUM c_max_month", int(m25.max()))
print("NUM c_line", round(float(j["amount"].mean()), 3)); print("NUM c_order_value", round(float(order_values["amount"].mean()), 3)); print("NUM c_customer", round(float(per_customer.mean()), 2)); print("NUM c_med_customer", round(float(per_customer.median()), 2))
for s_ in (15, 25, 40):
    u_, sl_ = O.clean_survey(survey, fast_threshold=s_); print(f"NUM c_sl{s_}", int(sl_.sum()))
nps_s = [O.nps(O.clean_survey(survey, fast_threshold=s_)[0][~O.clean_survey(survey, fast_threshold=s_)[1]]["recommend_0_10"])[0] for s_ in (15, 25, 40)]
print("NUM c_nps_min", round(float(min(nps_s)), 2)); print("NUM c_nps_max", round(float(max(nps_s)), 2))
print("NUM c_weight1", round(float(weighted_mean(survey_u, inv, ["channel", "age_band"])), 4)); print("NUM c_weight2", round(float(weighted_mean(resp, inv, ["loyalty_card", "recent"])), 4))
print("NUM c_raw_id", round(float(resp["overall_satisfaction"].mean()), 4)); print("NUM c_raw_all", round(float(survey_u["overall_satisfaction"].mean()), 4)); print("NUM c_v_pop", round(v["sat_population"], 4))
print("NUM c_ratio", round(float(res[100] / res[900]), 3)); print("NUM c_bias_conv", round(float(sim["convenience"].mean() - pop["spend_2025"].mean()), 2))
print("NUM c_n_api", len(api)); print("NUM c_n_p1", len(p1))
print("NUM c_g_shop", round(float(g.mean()["Shop"]), 3)); print("NUM c_g_shop_top", round(float(g.apply(lambda s: (s >= 4).mean())["Shop"]), 4))
print("NUM c_wrong", round(float(wrong), 3)); print("NUM c_right", round(float(right), 3)); print("NUM c_per_line", round(float(per_line), 3)); print("NUM c_lines_order", round(float(len(lines) / len(orders)), 3))
for k_, c_ in (("p_shop", "Shop"), ("p_web", "Website"), ("p_soc", "Social")):
    print(f"NUM c_{k_}", round(float(avg_order[c_]), 3))
for k_, cols_ in (("u4", ["city", "birth_year", "acquisition_channel", "loyalty_card"]), ("u4d", ["city", "decade", "acquisition_channel", "loyalty_card"]), ("u3", ["decade", "acquisition_channel", "loyalty_card"])):
    print(f"NUM c_{k_}", round(float((cust.groupby(cols_)["customer_id"].transform("size") == 1).mean()), 4))
print("NUM c_kmin3", int(cust.groupby(["decade", "acquisition_channel", "loyalty_card"])["customer_id"].transform("size").min())); print("NUM c_kmin4", int(cust.groupby(["band", "acquisition_channel", "loyalty_card"])["customer_id"].transform("size").min()))
print("NUM c_ex7_raw", round(float(resp7["overall_satisfaction"].mean()), 4)); print("NUM c_ex7_weighted", round(float(np.average(resp7["overall_satisfaction"], weights=w)), 4))
assert tab["rate"].idxmax() == "Social"; print("NUM c_rate_soc", round(float(tab.loc["Social", "rate"]), 4)); print("NUM c_width_soc", round(float(tab.loc["Social", "upper bound"] - tab.loc["Social", "lower bound"]), 3))
print("NUM c_d_age", round(float(d_age), 2)); print("NUM c_m_age", round(float(m_age), 2))
print("NUM c_pw100", pw[100]); print("NUM c_pw800", pw[800]); print("NUM c_pw_half", min(pw, key=lambda n: abs(pw[n] - 0.5)))
```
<!--output-->
```text
NUM c_pc_promo 0.8422
NUM c_pc_advice 0.5866
NUM c_mem_raw 3.267
NUM c_mem_typed 1.456
NUM c_n_2025 12946
NUM c_min_month 741
NUM c_max_month 1853
NUM c_line 43.539
NUM c_order_value 100.375
NUM c_customer 760.12
NUM c_med_customer 473.98
NUM c_sl15 19
NUM c_sl25 34
NUM c_sl40 43
NUM c_nps_min -22.18
NUM c_nps_max -21.07
NUM c_weight1 3.6331
NUM c_weight2 3.6112
NUM c_raw_id 3.6221
NUM c_raw_all 3.6359
NUM c_v_pop 3.6072
NUM c_ratio 3.144
NUM c_bias_conv 145.49
NUM c_n_api 120
NUM c_n_p1 30
NUM c_g_shop 3.951
NUM c_g_shop_top 0.6805
NUM c_wrong 17.458
NUM c_right 7.573
NUM c_per_line 43.539
NUM c_lines_order 2.305
NUM c_p_shop 100.897
NUM c_p_web 99.766
NUM c_p_soc 100.516
NUM c_u4 0.2635
NUM c_u4d 0.0208
NUM c_u3 0.0
NUM c_kmin3 3
NUM c_kmin4 16
NUM c_ex7_raw 3.6221
NUM c_ex7_weighted 3.6161
NUM c_rate_soc 0.2561
NUM c_width_soc 2.976
NUM c_d_age 20.44
NUM c_m_age 22.58
NUM c_pw100 0.268
NUM c_pw800 0.964
NUM c_pw_half 200
```
