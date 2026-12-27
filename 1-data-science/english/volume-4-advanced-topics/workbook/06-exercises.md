# Chapter 6: Cloud Platforms — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book (cloud: economics, services, costs, security, choice). Like the chapter, it is **optional**. The **applications** take up the book's small models in code, so that you can redo them with **your** prices; the **exercises** are solved at the end.

> ⚠️ **All the prices, latencies and availability levels in this workbook are invented**, for illustration, and no account with a provider was used. They are there to practice setting up a calculation, not to budget a real project: prices are to be checked with the provider.

## Setup

All the calculations in this workbook chapter rest on a few parameters, gathered here so that you can change them in one place. Amounts are in dollars.

```python
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pd.set_option("display.width", 200)

P = dict(
    server_price=6000.0, years=4, running_year=1200.0,  # purchased server, depreciation, yearly running costs
    vm_od=0.40, vm_res=0.25, vm_spot=0.12,              # $/h: on demand, reserved (billed for the whole month), spot
    unit_site=0.030, unit_od=0.050,                     # $ per unit of compute and per hour: on premises, cloud
    hours_year=8760, hours_month=730,
)
print("parameters defined")
```
<!--output-->
```text
parameters defined
```

## Applications

### Application 6.1 — Capex or opex? (section 6.1.1)

**Question.** From what utilization rate does a purchased server cost less, per **useful** hour, than a rented machine?

The server costs its purchase price spread over the depreciation period, plus the yearly running costs; this cost is **fixed**, whether the server is used or not. Divided by the hours **used**, it rises when utilization falls.

```python
def site_hour_cost(rate):
    """Cost of the purchased server per useful hour, given the utilization rate (0 < rate <= 1)."""
    per_year = P["server_price"] / P["years"] + P["running_year"]
    return per_year / (P["hours_year"] * rate)

rate = np.array([0.2, 0.4, 0.6, 0.771, 0.9, 1.0])
tab = pd.DataFrame({"utilization rate": rate, "server ($/useful h)": site_hour_cost(rate), "cloud ($/h)": P["vm_od"]})
tab["cheaper"] = np.where(tab["server ($/useful h)"] < P["vm_od"], "server", "cloud")
print(tab.round(3).to_string(index=False))
print("threshold:", round(site_hour_cost(1.0) / P["vm_od"], 3))
```
<!--output-->
```text
 utilization rate  server ($/useful h)  cloud ($/h) cheaper
            0.200                1.541          0.4   cloud
            0.400                0.771          0.4   cloud
            0.600                0.514          0.4   cloud
            0.771                0.400          0.4  server
            0.900                0.342          0.4  server
            1.000                0.308          0.4  server
threshold: 0.771
```

**Your turn.** (1) Redo the calculation with a \$9,000 server depreciated over 5 years. (2) Vary the cloud price between \$0.25 and \$0.60 an hour and plot the threshold against this price. (3) What happens to the threshold if the yearly running costs double? Which assumption **left out** of this model could overturn the conclusion?

### Application 6.2 — Sizing, and what elasticity changes (section 6.1.2)

**Question.** With a demand that varies with the hour, the week and the season, how much do three ways of equipping yourself cost?

We simulate a year hour by hour: a daily cycle, a dip on weekends, an end-of-year peak and multiplicative noise.

```python
rng = np.random.default_rng(6201)
h = np.arange(P["hours_year"])
daily = (1 + 0.4 * np.sin(2 * np.pi * (h % 24 - 14) / 24)) * np.where((h // 24) % 7 >= 5, 0.8, 1.0)
season = np.where(h >= P["hours_year"] * 11 / 12, 2.0, 1.0)         # December
dem = 40 * daily * season * rng.lognormal(0, 0.10, h.size)          # units of compute requested

cap_peak, cap_p95 = dem.max(), np.percentile(dem, 95)
costs = {
    "on premises, capacity at the peak": cap_peak * P["unit_site"] * P["hours_year"],
    "on premises, 95th percentile": cap_p95 * P["unit_site"] * P["hours_year"],
    "elastic cloud": dem.sum() * P["unit_od"],
}
print(f"demand: mean {dem.mean():.1f}, 95th percentile {cap_p95:.1f}, peak {cap_peak:.1f}")
for k, v in costs.items():
    print(f"{k:36s} {f'${v:,.0f}':>10s}")
print(f"hours underserved with the 95th percentile: {np.mean(dem > cap_p95):.1%}")
```
<!--output-->
```text
demand: mean 41.1, 95th percentile 68.0, peak 139.4
on premises, capacity at the peak       $36,642
on premises, 95th percentile            $17,881
elastic cloud                           $17,991
hours underserved with the 95th percentile: 5.0%
```

**Your turn.** (1) Compute the peak-to-mean ratio; from what ratio does the elastic cloud become cheaper than on premises sized for the peak? (2) Remove the December peak: what happens to the gap? (3) How much **lost revenue** does an underserved hour cost, and from what price does this change the choice of the 95th percentile?

### Application 6.3 — Availability of an architecture (section 6.1.4)

**Question.** What yearly downtime should we expect from a service whose components are in series, with or without redundancy?

There are three rules. Components **in series** (all of them needed): **multiply** the availabilities. Components **in parallel** (one is enough): $1-(1-a)^n$. With an **imperfect** failover that succeeds with probability $f$: $a^2 + 2a(1-a)f$ for two copies.

```python
MIN_YEAR = 365 * 24 * 60

def series(*a):
    return float(np.prod(a))

def pair(a, f=1.0):
    return a * a + 2 * a * (1 - a) * f

def minutes(avail):
    return (1 - avail) * MIN_YEAR

designs = {
    "A: one of each": series(0.999, 0.9995, 0.995),
    "B: database doubled, perfect failover": series(0.999, 0.9995, pair(0.995)),
    "C: database doubled, failover at 90%": series(0.999, 0.9995, pair(0.995, 0.9)),
    "D: everything doubled, perfect failover": series(pair(0.999), pair(0.9995), pair(0.995)),
}
print(pd.DataFrame({"architecture": list(designs), "availability": [f"{v:.4%}" for v in designs.values()], "minutes down per year": [round(minutes(v)) for v in designs.values()]}).to_string(index=False))
```
<!--output-->
```text
                           architecture availability  minutes down per year
                         A: one of each     99.3508%                   3412
  B: database doubled, perfect failover     99.8476%                    801
   C: database doubled, failover at 90%     99.7482%                   1323
D: everything doubled, perfect failover     99.9974%                     14
```

**Your turn.** (1) Which architecture meets a target of 99.9% (about 526 minutes of downtime a year)? (2) Is there a failover probability $f$ that would let architecture C reach 99.9%? (Search by scanning values, then explain the ceiling.) (3) Why does section 6.1.4 insist on "the weakest link"?

### Application 6.4 — Autoscaling simulator (section 6.2.1)

**Question.** How much do we have to pay, and how many requests wait, depending on the **startup delay** of an instance?

Take a day of 1,440 minutes with a spike around 7 p.m. Every minute, the policy orders enough instances to absorb 1.2 times the arrivals of the previous minute; they are available only after the startup delay. Each instance handles 25 requests per minute; whatever is not handled waits.

```python
rng = np.random.default_rng(6204)
t = np.arange(1440)
lam = 40 + 700 * np.exp(-((t - 1140) / 25) ** 2)                 # expected requests per minute
arr = rng.poisson(lam)

def simulate(delay, margin=1.2, cap=25, floor=2):
    target = np.maximum(floor, np.ceil(margin * np.r_[arr[0], arr[:-1]] / cap)).astype(int)
    active = np.r_[np.full(delay, floor), target[:len(t) - delay]]   # same delay when scaling up and down
    queue, waiting = 0.0, []
    for k in range(len(t)):
        queue = max(0.0, queue + arr[k] - cap * active[k])
        waiting.append(queue)
    return active, np.array(waiting)

rows = []
for delay in [0, 1, 5, 10]:
    act, wai = simulate(delay)
    rows.append({"delay (min)": delay, "instance-hours": act.sum() / 60, "cost ($)": act.sum() / 60 * P["vm_od"],
                 "minutes with a queue": int((wai > 0).sum()), "longest queue (requests)": int(wai.max())})
print(pd.DataFrame(rows).round(1).to_string(index=False))
```
<!--output-->
```text
 delay (min)  instance-hours  cost ($)  minutes with a queue  longest queue (requests)
           0            82.8      33.1                    42                        15
           1            82.8      33.1                    38                        15
           5            82.7      33.1                    89                      1236
          10            82.7      33.1                    90                      4558
```

**Your turn.** (1) What is the cost of a **static** policy at the peak (the number of instances needed in the busiest minute)? (2) Vary the margin (1.0, 1.2, 1.5): how do you trade off cost against the queue? (3) Replace the scale-up delay with a longer **scale-down** delay (cooldown): what is the effect on cost?

### Application 6.5 — Which storage tier? (section 6.2.2)

**Question.** Depending on the share of the data read back each month, which tier (hot, cold, archive) is the cheapest, and where are the thresholds?

```python
GB = 10_000
rates = {"hot": (0.023, 0.0), "cold": (0.012, 0.010), "archive": (0.002, 0.030)}   # ($/GB-month stored, $/GB retrieved)

def cost(tier, share):
    storage, retrieval = rates[tier]
    return GB * storage + GB * share * retrieval

shares = np.linspace(0, 1, 101)
best = [min(rates, key=lambda k: cost(k, p)) for p in shares]
changes = [(round(float(shares[i]), 2), best[i]) for i in range(len(shares)) if i == 0 or best[i] != best[i - 1]]
print("cheapest tier by share read:", changes)
for p in [0.01, 0.10, 0.50, 1.0]:
    print(p, {k: round(cost(k, p)) for k in rates})
```
<!--output-->
```text
cheapest tier by share read: [(0.0, 'archive'), (0.5, 'cold')]
0.01 {'hot': 230, 'cold': 121, 'archive': 23}
0.1 {'hot': 230, 'cold': 130, 'archive': 50}
0.5 {'hot': 230, 'cold': 170, 'archive': 170}
1.0 {'hot': 230, 'cold': 220, 'archive': 320}
```

**Your turn.** (1) Find the two thresholds by hand (archive versus cold, cold versus hot). (2) Add a **minimum storage duration** of 90 days for the archive, billed as 3 months of storage if you delete earlier: for data kept 30 days, what happens to the ranking? (3) Suggest an automatic transition rule ("after N days without a read…") for a set of logs that are read less and less as they age.

### Application 6.6 — Auditing an access policy (section 6.3.4)

**Question.** Can we automatically score the **severity** of an access policy, in the book's generic format?

We give points for each flaw: principal open to everyone (3), wildcard action (2), resource "all" (2), no condition (1), right to write or delete granted to a group that is not an administrator (1).

```python
WRITE = ("Write", "Delete", "*")

def severity(policy):
    points = []
    for r in policy["Statement"]:
        actions = [r["Action"]] if isinstance(r["Action"], str) else r["Action"]
        if r.get("Principal") == "*":
            points.append(("principal open to everyone", 3))
        if any(a.endswith("*") for a in actions):
            points.append(("wildcard action", 2))
        if r["Resource"] == "*":
            points.append(("resource: all", 2))
        if not r.get("Condition"):
            points.append(("no condition", 1))
        if r.get("Principal") != {"Group": "admin"} and any(a.endswith(WRITE) for a in actions):
            points.append(("write access outside administration", 1))
    return points

policies = {
    "P1 public read": {"Statement": [{"Principal": "*", "Action": "storage:Read", "Resource": "bucket/public/*"}]},
    "P2 everything for developers": {"Statement": [{"Principal": {"Group": "dev"}, "Action": "storage:*", "Resource": "*"}]},
    "P3 targeted, encrypted write": {"Statement": [{"Principal": {"Group": "dev"}, "Action": ["storage:Write"], "Resource": "bucket/dev/*", "Condition": {"EncryptedConnection": True}}]},
    "P4 analysts read": {"Statement": [{"Principal": {"Group": "analysts"}, "Action": ["storage:Read"], "Resource": "bucket/sales/*", "Condition": {"EncryptedConnection": True}}]},
}
for name, p in policies.items():
    pts = severity(p)
    print(f"{name:32s} score {sum(v for _, v in pts)}  {[d for d, _ in pts]}")
```
<!--output-->
```text
P1 public read                   score 4  ['principal open to everyone', 'no condition']
P2 everything for developers     score 6  ['wildcard action', 'resource: all', 'no condition', 'write access outside administration']
P3 targeted, encrypted write     score 1  ['write access outside administration']
P4 analysts read                 score 0  []
```

**Your turn.** (1) Rank the four policies from most to least dangerous, and check that the output agrees with your judgment. (2) Is policy P1 necessarily a flaw? In which case is it legitimate? (3) Fix P2 so that its score drops to 0 or 1 while still leaving the developers a way to work.

### Application 6.7 — Comparing purchase options (section 6.3.1)

**Question.** For a load made of a permanent base and a peak, which strategy is the cheapest, and how does this depend on the **duration of the peak**?

```python
def strategies(base, extra, h_extra, vm_res=None):
    res = P["vm_res"] if vm_res is None else vm_res
    base_cost = base * res * P["hours_month"]
    peak = extra * h_extra
    return {
        "all on demand": (base * P["hours_month"] + peak) * P["vm_od"],
        "all reserved at the peak": (base + extra) * res * P["hours_month"],
        "reserved base + peak on demand": base_cost + peak * P["vm_od"],
        "reserved base + peak on spot": base_cost + peak * P["vm_spot"] * 1.15,
    }

rows = []
for he in [0, 50, 146, 300, 500, 730]:
    c = strategies(10, 20, he)
    rows.append({"peak hours": he, **{k: round(v) for k, v in c.items()}, "cheapest": min(c, key=c.get)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 peak hours  all on demand  all reserved at the peak  reserved base + peak on demand  reserved base + peak on spot                       cheapest
          0           2920                      5475                            1825                          1825 reserved base + peak on demand
         50           3320                      5475                            2225                          1963   reserved base + peak on spot
        146           4088                      5475                            2993                          2228   reserved base + peak on spot
        300           5320                      5475                            4225                          2653   reserved base + peak on spot
        500           6920                      5475                            5825                          3205   reserved base + peak on spot
        730           8760                      5475                            7665                          3840   reserved base + peak on spot
```

**Your turn.** (1) For what peak duration does "all reserved at the peak" become a better deal than "reserved base + peak on demand"? Find the value by hand. (2) Vary the reservation price (0.20 to 0.35): how does the ranking change? (3) What is the limit of the "peak on spot" strategy? (Hint: does the peak fall just when the provider is short of capacity?)

### Application 6.8 — A decision grid, and its sensitivity (section 6.3.6)

**Question.** How can we turn the checklist of section 6.3.6 into a **score** per option, and how much does the result depend on the **weights** we give the criteria?

For a small team with no operations skills, an irregular load and few regulatory constraints, here are scores from 1 (poor) to 5 (excellent) for each option and each criterion, a **teaching invention** open to discussion.

```python
criteria = ["quick start", "load flexibility", "stable cost at high load", "control over data", "skills required", "ease of exit"]
scores = pd.DataFrame(
    [[5, 5, 2, 2, 4, 2],     # public cloud
     [1, 1, 4, 5, 1, 4],     # on premises
     [3, 4, 3, 4, 2, 3],     # hybrid
     [3, 4, 3, 3, 1, 4]],    # multicloud
    index=["public cloud", "on premises", "hybrid", "multicloud"], columns=criteria)

weights0 = np.array([3, 3, 1, 1, 3, 1]) / 12
print("weighted score:", (scores.values @ weights0).round(2), scores.index.tolist())

rng = np.random.default_rng(6208)
W = rng.dirichlet(np.ones(len(criteria)), size=10_000)             # 10,000 random sets of weights
winner = scores.index[(W @ scores.values.T).argmax(axis=1)]
print(pd.Series(winner).value_counts(normalize=True).round(3).to_string())
```
<!--output-->
```text
weighted score: [4.   1.83 3.08 2.83] ['public cloud', 'on premises', 'hybrid', 'multicloud']
public cloud    0.578
on premises     0.183
hybrid          0.137
multicloud      0.101
```

**Your turn.** (1) Which option wins with the starting weights? (2) With random weights, in what proportion of cases does it win? What do you conclude about the robustness of the ranking? (3) Change the scores for a company that already has servers, a stable load and a strict residency constraint: is the ranking reversed?

## Exercises

### Exercise 6.1 ⭐ — The threshold by hand (section 6.1.1)

A server costs \$6,000 and is depreciated over 4 years; running it costs \$1,000 a year. An equivalent machine rents for \$0.40 an hour. There are 8,760 hours in a year. (a) What is the fixed yearly cost of the server? (b) What is its hourly cost if it is used around the clock? (c) From what utilization rate is it cheaper than renting?

### Exercise 6.2 ⭐ — Peak and mean (section 6.1.2)

A demand of 40 units of compute on average reaches a peak of 120. On premises, we buy the capacity of the peak at \$0.030 per unit-hour; in the elastic cloud, we pay for real demand at \$0.050. (a) Compute the yearly cost of both options. (b) From what peak-to-mean ratio does the cloud become cheaper? (c) Is the ratio in this exercise above or below it?

### Exercise 6.3 ⭐⭐ — Minimum latency (section 6.1.4)

Light travels through fiber at about 200,000 km per second. (a) What is the minimum round-trip time between two sites 6,000 km apart? (b) In practice, we observe about 1.5 times this minimum plus 1 ms: what latency should we expect? (c) A page triggers 8 **successive** calls to this faraway region: what is the total delay, and what do you recommend?

### Exercise 6.4 ⭐⭐ — The links of a chain (section 6.1.4)

A service depends on three components in series, with availabilities of 99.9%, 99.95% and 99.5%. (a) What is the availability of the whole, and the number of minutes of downtime per year (one year = 525,600 minutes)? (b) The 99.5% component is doubled with a perfect failover: what is the new availability? (c) Same question if the failover succeeds only 9 times out of 10 (availability of a pair: $a^2+2a(1-a)f$).

### Exercise 6.5 ⭐⭐ — Who is responsible? (section 6.1.5)

For each incident, say who is responsible in an **IaaS** service (a rented virtual machine), then in a **SaaS** service (a turnkey application): (a) a physical disk fails in the data center; (b) a vulnerability in the operating system is patched too late; (c) an employee shares an access with too many rights; (d) a database is exported by mistake to a public storage space; (e) an update of the application breaks a feature.

### Exercise 6.6 ⭐ — Which tier? (section 6.2.2)

You store 5 TB (5,000 GB). Hot tier: \$0.023 per GB per month. Archive tier: \$0.002 per GB per month, plus \$0.030 per GB retrieved. Each month, 4% of the data is read back. (a) Monthly cost in each tier. (b) Share read below which the archive is cheaper than the hot tier.

### Exercise 6.7 ⭐⭐ — Autoscaling by hand (section 6.2.1)

A service receives 600 requests per minute at the peak, two hours a day, and 100 the rest of the time. An instance handles 25 requests per minute and costs \$0.40 an hour. (a) How many instances are needed at the peak and outside it? (b) Cost of a day with fixed capacity at the peak, then with perfect autoscaling. (c) What are the savings, in percent? (d) If instances take 5 minutes to start and the peak builds up in 3 minutes, what happens?

### Exercise 6.8 ⭐⭐ — Which database? (section 6.2.3)

For each need, choose between a managed relational database, a NoSQL database and a data warehouse, and justify your choice in one sentence: (a) the orders of an online shop, with transactions; (b) a dashboard that aggregates billions of rows of sales; (c) the session profile of millions of users, read and written by key; (d) a product catalog whose attributes vary widely from one category to another.

### Exercise 6.9 ⭐⭐ — Combining purchase options (section 6.3.1)

A load consists of 6 machines running permanently, plus 12 extra machines for 100 hours a month. Prices: on demand \$0.40/h; reserved \$0.25/h, billed for 730 h a month; spot \$0.12/h with 15% of the work redone. Compute the monthly cost of four strategies: all on demand, all reserved at the peak, reserved base + peak on demand, reserved base + peak on spot. Which one should you choose, and under what condition on the peak?

### Exercise 6.10 ⭐⭐ — Function or machine? (section 6.3.1)

A function costs \$2.40 per million requests; an equivalent machine costs \$0.12 an hour, for the 730 hours of the month. (a) From how many million requests a month is the machine cheaper? (b) For 10 million requests a month, which option should you choose? (c) Give two non-financial reasons to prefer the other option all the same.

### Exercise 6.11 ⭐⭐ — The egress bill (section 6.3.3)

A service sends out 8 TB a month; egress costs \$0.09 per gigabyte (1 TB = 1,000 GB); compute costs \$120 a month. (a) Monthly egress bill and total bill. (b) With compression by a factor of 4 and a cache that avoids 60% of the remaining egress, what is the new bill? (c) Leaving the provider with 80 TB stored: what is the egress cost, and how long does the transfer take over a 1 Gbit/s link used at 70%?

### Exercise 6.12 ⭐⭐⭐ — The decision brief (section 6.3.6)

A nonprofit of 12 people wants to publish a monthly dashboard about its donations (a few GB of data, including donors' personal data), with a spike in visits during its campaigns. It has no system administrator. Write a one-page decision brief: (a) the recommended choice between public cloud, on premises, hybrid and multicloud; (b) the three criteria from the list (section 6.3.6) that weigh the most; (c) three security and compliance measures to take from the start; (d) an exit plan in three actions; (e) the **limit** of your recommendation.

## Solutions

### Solution 6.1

(a) Depreciation: $6{,}000/4=1{,}500$ dollars a year, plus \$1,000 of running costs: **\$2,500 a year**. (b) Used around the clock: $2{,}500/8{,}760\approx0.285$ dollars an hour. (c) The server is cheaper as soon as $0.285/\tau<0.40$, that is, for $\tau>0.285/0.40\approx$ **71%**.

```python
per_year = 6000 / 4 + 1000
cost_h = per_year / 8760
print(per_year, round(cost_h, 3), round(cost_h / 0.40, 3))
```
<!--output-->
```text
2500.0 0.285 0.713
```

### Solution 6.2

(a) On premises: $120\times0.030\times8{,}760=31{,}536$ dollars; cloud: $40\times0.050\times8{,}760=17{,}520$ dollars. (b) On premises, we pay $\text{peak}\times0.030$; in the cloud, $\text{mean}\times0.050$. The cloud wins if $\text{peak}/\text{mean}>0.050/0.030\approx$ **1.67**. (c) Here the ratio is $120/40=3$: **above**, so the cloud wins, by 44% (17,520 against 31,536).

```python
print(round(120 * 0.030 * 8760), round(40 * 0.050 * 8760), round(0.050 / 0.030, 3), round(1 - 17520 / 31536, 3))
```
<!--output-->
```text
31536 17520 1.667 0.444
```

### Solution 6.3

(a) $2\times6{,}000/200{,}000=0.06$ s, that is **60 ms**, a physical minimum that nothing can reduce. (b) $1.5\times60+1=$ **91 ms**. (c) Eight successive calls: $8\times91=$ **728 ms** before computing anything at all. Recommendation: bring the service closer to the users (a nearer region, a cache), or **group** the calls into one so as to pay the latency only once.

```python
round_trip = 2 * 6000 / 200_000 * 1000
print(round_trip, 1.5 * round_trip + 1, 8 * (1.5 * round_trip + 1))
```
<!--output-->
```text
60.0 91.0 728.0
```

### Solution 6.4

(a) In series, we multiply: $0.999\times0.9995\times0.995\approx0.9935$, or about **3,412 minutes** of downtime a year (more than two days). (b) The perfect pair gives $1-0.005^2=0.999975$; the whole rises to about **99.85%**, or about 801 minutes. (c) The pair with failover at 90% gives $0.995^2+2\times0.995\times0.005\times0.9\approx0.99898$; the whole falls to about **99.75%**, or about 1,323 minutes: redundancy with poor failover loses a good part of its benefit, and the weakest link still dominates.

```python
a = [0.999, 0.9995, 0.995]
series = np.prod(a)
pair = lambda a, f: a * a + 2 * a * (1 - a) * f
for name, avail in [("series", series), ("perfect pair", 0.999 * 0.9995 * pair(0.995, 1.0)), ("pair at 90%", 0.999 * 0.9995 * pair(0.995, 0.9))]:
    print(f"{name:15s} {avail:.5f}  {(1 - avail) * 525_600:7.0f} min")
```
<!--output-->
```text
series          0.99351     3412 min
perfect pair    0.99848      801 min
pair at 90%     0.99748     1323 min
```

### Solution 6.5

| Incident | IaaS | SaaS |
|---|---|---|
| (a) physical disk failure | provider | provider |
| (b) operating system vulnerability patched too late | **you** (you administer the system) | provider |
| (c) access shared with too many rights | **you** | **you** (identities always remain your job) |
| (d) database exported to a public storage space | **you** | **you** (data always remains your job) |
| (e) application update that breaks a feature | **you** (your application) | provider (but you suffer the outage) |

The two rows that **never change** and always fall to you are (c) and (d): identities and data. The service level moves the boundary for the rest.

### Solution 6.6

(a) Hot: $5{,}000\times0.023=$ **\$115**. Archive: $5{,}000\times0.002+5{,}000\times0.04\times0.030=10+6=$ **\$16**. (b) The archive is cheaper as long as $5{,}000\times0.002+5{,}000\,x\times0.030<5{,}000\times0.023$, that is $x<(0.023-0.002)/0.030=$ **0.70**: up to 70% of the data read back each month.

```python
GB = 5000
print(GB * 0.023, GB * 0.002 + GB * 0.04 * 0.030, round((0.023 - 0.002) / 0.030, 2))
```
<!--output-->
```text
115.0 16.0 0.7
```

### Solution 6.7

(a) Peak: $600/25=$ **24 instances**; off-peak: $100/25=$ **4 instances**. (b) Fixed capacity: $24\times24=576$ instance-hours, or **\$230.40**. Perfect autoscaling: $22\times4+2\times24=136$ instance-hours, or **\$54.40**. (c) Savings: $1-136/576\approx$ **76%**. (d) The instances arrive 2 minutes **after** the top of the climb: during this delay, capacity is short and the queue grows, which is what application 6.4 measures. Remedies: start earlier (margin, scheduling ahead of the known time of the peak), keep a minimum number of instances, or choose a unit of compute that starts faster (containers, functions).

```python
ih_fixed, ih_auto = 24 * 24, 22 * 4 + 2 * 24
print(ih_fixed, ih_auto, round(ih_fixed * 0.4, 2), round(ih_auto * 0.4, 2), round(1 - ih_auto / ih_fixed, 3))
```
<!--output-->
```text
576 136 230.4 54.4 0.764
```

### Solution 6.8

(a) **Managed relational**: transactions and integrity (orders). (b) **Data warehouse**: analytical queries over very large volumes, billed by the data read. (c) **Key-value NoSQL**: access by key, high throughput, horizontal scalability. (d) **Document NoSQL**: a flexible schema suited to varying attributes; a relational database with a JSON column is a defensible alternative if the volume stays modest.

### Solution 6.9

Reserved base: $6\times0.25\times730=1{,}095$ dollars; peak: $12\times100=1{,}200$ instance-hours.

| Strategy | Calculation | Monthly cost |
|---|---|---|
| all on demand | $(4{,}380+1{,}200)\times0.40$ | **\$2,232** |
| all reserved at the peak | $18\times0.25\times730$ | **\$3,285** |
| reserved base + peak on demand | $1{,}095+1{,}200\times0.40$ | **\$1,575** |
| reserved base + peak on spot | $1{,}095+1{,}200\times0.12\times1.15$ | **\$1,261** |

The cheapest is **reserved base + peak on spot**, **provided that the work done during the peak can stand interruptions**; otherwise, reserved base + peak on demand. Compared with the latter, "all reserved at the peak" only becomes a better deal if the peak lasts more than $0.25\times730/0.40\approx456$ hours a month, that is, more than 62% of the time.

```python
base, extra, he = 6, 12, 100
base_cost = base * 0.25 * 730
print(round((base * 730 + extra * he) * 0.4), round((base + extra) * 0.25 * 730), round(base_cost + extra * he * 0.4), round(base_cost + extra * he * 0.12 * 1.15))
```
<!--output-->
```text
2232 3285 1575 1261
```

### Solution 6.10

(a) The machine costs $0.12\times730=87.60$ dollars a month; it is cheaper when $2.40\times n>87.60$, that is $n>$ **36.5 million requests a month**. (b) For 10 million: the function costs \$24, against \$87.60: **the function**. (c) Two reasons to prefer the machine all the same: **latency** (no cold start) and **portability** (a container on a machine moves more easily than a function written for a proprietary API). Conversely, in favor of the function: no administration, and no cost when idle.

```python
vm = 0.12 * 730
print(round(vm, 2), round(vm / 2.40, 1), 2.40 * 10)
```
<!--output-->
```text
87.6 36.5 24.0
```

### Solution 6.11

(a) $8{,}000\times0.09=$ **\$720** of egress, or **\$840** in total (egress weighs six times as much as compute). (b) Compression by 4: \$180; a cache avoiding 60% of what remains: $180\times0.4=72$ dollars; plus \$120 of compute: **\$192**, a bill 4.4 times lower. (c) Taking out 80 TB costs $80{,}000\times0.09=$ **\$7,200**. At 1 Gbit/s used at 70%, the throughput is 0.7 Gbit/s: $80\times10^{12}\times8/(0.7\times10^{9})\approx914{,}000$ s, or **about 10.6 days** of continuous transfer.

```python
egress = 8000 * 0.09
print(egress, egress + 120, egress / 4 * 0.4 + 120, 80_000 * 0.09, round(80e12 * 8 / 0.7e9 / 86400, 1))
```
<!--output-->
```text
720.0 840.0 192.0 7200.0 10.6
```

### Solution 6.12

There is no single right answer; here is a defensible one, open to discussion.

(a) **Public cloud**: the nonprofit has neither an administrator nor an investment budget, the load is highly variable (spikes during campaigns), and the volume is a few GB. A **managed service** (analytics application or static site, object storage, managed database) limits the operations work. (b) Criteria that weigh the most: **skills** (none in operations), **load profile** (spikes), **regulatory constraints** (donors' personal data). (c) Measures: **least privilege** with strong authentication for the few accounts; **encryption** and a **region** chosen in a suitable legal area, with a clear data processing agreement; **publishing only aggregated data** on the dashboard, with personal data kept out of the public space; budgets and cost alerts. (d) Exit plan: **open formats** (CSV, Parquet), a monthly **backup** at a second host, and a **description** of the setup in a short document or configuration file. (e) Limit: the prices and retention periods have not been checked; if the volumes or the legal constraints change (health data, for example), the recommendation must be **redone**, with a lawyer.
