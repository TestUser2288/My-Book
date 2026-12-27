## 6.1 What the cloud changes

A public cloud provider runs huge data centers and rents out pieces of them by the minute, with or without a commitment, to thousands of customers. The change is less technical than economic and organizational: we move from a world where we **buy** capacity (and size it for the worst day of the year) to a world where we **rent** capacity (and size it, in principle, for each moment). This section lays out the six ideas that structure everything else.

### 6.1.1 From capital to consumption

Before the cloud, starting a service meant buying a server. That is **capital expenditure** (*capex*): you pay everything up front, you depreciate it over several years, and the machine costs the same whether it is used a lot or not at all. The cloud turns this into **operating expenditure** (*opex*): you pay for what you consume, as you go.

Here is an example with **invented** prices (see the introduction). A server costs \$6,000 to buy, is depreciated over 4 years and costs \$1,200 a year in energy and maintenance. Over 4 years, that makes 6,000 + 4 × 1,200 = \$10,800 for 4 × 8,760 = 35,040 available hours, that is

$$c_{\text{site}}=\frac{10{,}800}{35{,}040}\approx 0.308\ \text{dollars per available hour.}$$

An equivalent machine rented in the cloud on demand costs, say, \$0.40 **per hour used**. Which one is cheaper? It depends on a single thing: the **utilization rate** $u$ of the machine (the share of hours when it is really used). On premises, each *useful* hour costs $c_{\text{site}}/u$; in the cloud, it always costs \$0.40. The cloud is cheaper as long as

$$\frac{c_{\text{site}}}{u} > 0.40 \iff u < \frac{c_{\text{site}}}{0.40}\approx 0.77.$$

In other words: **a machine used more than 77% of the time is cheaper to own; below that, it is cheaper to rent**.

```python hide-code
h_site = P["years"] * 8760
c_site = (P["server_price"] + P["years"] * P["running_year"]) / h_site
print(f"hourly cost of the server on premises: ${c_site:.3f} | utilization threshold: {c_site / P['vm_od']:.3f}")
u = np.array([1.0, 0.77, 0.50, 0.25, 0.10])
tab = pd.DataFrame({"utilization rate": u, "cost of a useful hour, on premises ($)": c_site / u, "cost of a useful hour, cloud ($)": P["vm_od"]})
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
hourly cost of the server on premises: $0.308 | utilization threshold: 0.771
 utilization rate  cost of a useful hour, on premises ($)  cost of a useful hour, cloud ($)
             1.00                                   0.308                               0.4
             0.77                                   0.400                               0.4
             0.50                                   0.616                               0.4
             0.25                                   1.233                               0.4
             0.10                                   3.082                               0.4
```

This calculation is deliberately simple, and you need to know its **limits**: it ignores the salary of the person who administers the machine, the discounts you get by reserving, the cost of a failure and the cost of the time lost waiting for a server. It also ignores the opposite: what it costs **not to be able** to rent more when business explodes. The 77% threshold is not a universal rule; it is a **model**, whose point is to show that the question is "what is my utilization rate?" and not "is the cloud cheaper?".

### 6.1.2 Elasticity: paying for what you use

The most powerful argument for the cloud is **elasticity**: capacity adapts to demand, up as well as down, within minutes. To measure it, let us simulate the demand on one of the shop's services over a whole year, hour by hour: a daily cycle (peak in the early afternoon), a little extra on weekends, and a big peak around Christmas.

```python hide
rng = np.random.default_rng(6001)
t = np.arange(8760); hour = t % 24; day = (t // 24) % 7; doy = t // 24
base = 40 + 25 * np.exp(-0.5 * ((hour - 14) / 4.0) ** 2) + 10 * (day >= 5)
christmas = 1 + 1.6 * np.exp(-0.5 * ((doy - 350) / 8.0) ** 2)
dem = base * christmas * rng.lognormal(0, 0.08, 8760)        # units of compute requested, per hour
peak, p95, avg = dem.max(), np.percentile(dem, 95), dem.mean()
cap_peak, cap_p95 = np.ceil(peak), np.ceil(p95)
cost_site_peak = cap_peak * P["unit_site"] * 8760            # capacity bought for the peak, paid for all year long
cost_site_p95 = cap_p95 * P["unit_site"] * 8760
cost_elastic = (dem * 1.15).sum() * P["unit_od"]             # cloud: we pay for demand + 15% safety margin
under_capacity = (dem > cap_p95).mean()
print(f"demand: mean {avg:.1f}, 95th percentile {p95:.1f}, peak {peak:.1f} (peak / mean = {peak / avg:.2f}); mean load / peak = {avg / peak:.1%}")
print(f"on premises, sized for the peak ({cap_peak:.0f} units): ${cost_site_peak:,.0f} per year")
print(f"on premises, sized for the 95th percentile ({cap_p95:.0f} units): ${cost_site_p95:,.0f} per year, but {under_capacity:.2%} of the hours are underserved")
print(f"elastic cloud (demand + 15%): ${cost_elastic:,.0f} per year ({cost_elastic / cost_site_peak:.0%} of the cost at the peak); on-premises cost per unit really used: ${cost_site_peak / dem.sum():.3f}")
print(f"among the hours underserved at the 95th percentile, {np.mean(doy[dem > cap_p95] >= 334):.0%} fall between December 1 and December 31")
```
<!--output-->
```text
demand: mean 57.9, 95th percentile 95.2, peak 213.4 (peak / mean = 3.68); mean load / peak = 27.1%
on premises, sized for the peak (214 units): $56,239 per year
on premises, sized for the 95th percentile (96 units): $25,229 per year, but 4.95% of the hours are underserved
elastic cloud (demand + 15%): $29,168 per year (52% of the cost at the peak); on-premises cost per unit really used: $0.111
among the hours underserved at the 95th percentile, 100% fall between December 1 and December 31
```

What do we read? Per unit of compute, on premises is **cheaper** (\$0.030 against \$0.050), and yet the elastic service costs only **about half** (52%) as much as the service sized for the peak. The reason is the shape of the demand: the peak is 3.7 times the mean. Capacity bought for the peak sits, on average, three quarters unused (the mean load is only 27% of the peak), which pushes the real cost of each unit *used* above \$0.11 on premises. Sizing for the 95th percentile costs a little less than the elastic option (\$25,229 against \$29,168), but **5% of the hours are underserved**, and the last line of the result above shows where they fall: **all of them** in December, the period that matters most to a shop.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.6, 1]})
win = slice(345 * 24, 352 * 24)
x = (t[win] - 345 * 24) / 24
ax[0].plot(x, dem[win], color=BLUE, lw=1.2)
ax[0].axhline(cap_peak, color=ORANGE, lw=1.4, ls="--"); ax[0].axhline(cap_p95, color=RED, lw=1.4, ls=":")
ax[0].text(0.05, cap_peak + 4, f"capacity bought for the peak ({cap_peak:.0f})", color=ORANGE, fontsize=8.5)
ax[0].text(6.95, cap_p95 - 14, f"capacity at the 95th percentile ({cap_p95:.0f})", color=RED, fontsize=8.5, ha="right", va="top", bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))
ax[0].set_ylim(76, 232); ax[0].set_xlabel("days since December 12"); ax[0].set_ylabel("units of compute requested"); ax[0].set_title("A week in December: demand and two fixed capacities")
names = ["on premises\n(peak)", "on premises\n(95th percentile)", "elastic\ncloud"]
vals = [cost_site_peak, cost_site_p95, cost_elastic]
b = ax[1].bar(names, vals, color=[ORANGE, RED, BLUE], width=0.6)
for r, v in zip(b, vals):
    ax[1].text(r.get_x() + r.get_width() / 2, v + 800, f"${v:,.0f}", ha="center", fontsize=8.5)
ax[1].yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
ax[1].set_ylabel("yearly cost ($)"); ax[1].set_ylim(0, max(vals) * 1.15); ax[1].set_title("Yearly cost (invented prices)"); ax[1].grid(axis="x", visible=False)
plt.tight_layout(); style.save(fig, "ch06-elasticity.png")
```
<!--output-->
```text
figure: ch06-elasticity.png
```

![Left: a week in December, with demand (blue) and two fixed capacities (the yearly peak in orange, the 95th percentile in red); the second one is exceeded almost all the time, except in the quiet hours of the night. Right: yearly cost of three strategies, with invented prices.](figures/ch06-elasticity.png)

> 💡 **What counts is the shape of the demand.** Elasticity is only worth something if demand **varies**: the higher the peak-to-mean ratio, the better the deal of renting on demand. For a perfectly flat load, the cloud brings nothing in elasticity (and you pay the provider's margin).

> ⚠️ **Elasticity is not free.** The model assumes that we can react in time (section 6.2.1 shows what happens when the reaction is slow) and that the code **can** run on several machines (chapter 3). A program that only runs on a single machine does not benefit from horizontal elasticity.

### 6.1.3 Service levels: from the machine to the finished software

The cloud does not only rent out machines. We distinguish several service **levels**, according to how much of the work the provider takes on:

| Level | What the provider manages | What you manage | Cooking analogy |
|---|---|---|---|
| **IaaS** (*infrastructure*) | hardware, physical network, virtualization | operating system, software, data | you rent an equipped kitchen |
| **PaaS** (*platform*) | all of the above + system and runtime | your application and your data | you bring the recipe, the kitchen is ready |
| **FaaS** (*function*, "serverless") | everything, up to execution on demand | a function of a few dozen lines | you order one specific dish, paid for by the portion |
| **SaaS** (*software*) | everything, including the software | your usage, your data, your access rights | you dine at the restaurant |

The higher you go, the simpler the management, and the more you **depend** on what the provider offers. Alongside these levels, **managed services** are specialized building blocks (a database, a data warehouse, a message queue service, and so on) which the provider installs, backs up and updates. They save time, and they deepen the lock-in (6.1.6).

### 6.1.4 Regions, availability zones and the arithmetic of availability

A provider divides its network into **regions** (geographic areas, often the size of a country or a large metropolitan area) and, inside each region, into **availability zones** (several independent data centers, powered and cooled separately, connected by fast links). There are two practical consequences: **latency** (the travel time of the data) and **availability** (the share of time when the service responds).

**Latency.** A signal in an optical fiber travels at about 200,000 km/s (two thirds of the speed of light in a vacuum). A round trip over a distance of $d$ kilometers can therefore **never** take less than $2d/200{,}000$ seconds. On top of this come the detours of the cables and the processing time of the equipment; we model them, very roughly, with a factor of 1.5 and a fixed 1 ms.

```python hide-code
d = np.array([0, 100, 1000, 5000, 10000])
rtt_min = 2 * d / 200000 * 1000
rtt_real = rtt_min * 1.5 + 1
print(pd.DataFrame({"distance (km)": d, "minimum round trip (ms)": rtt_min, "realistic order of magnitude (ms)": rtt_real}).round(1).to_string(index=False))
```
<!--output-->
```text
 distance (km)  minimum round trip (ms)  realistic order of magnitude (ms)
             0                      0.0                                1.0
           100                      1.0                                2.5
          1000                     10.0                               16.0
          5000                     50.0                               76.0
         10000                    100.0                              151.0
```

The message is qualitative: **physics sets a floor**. An application that exchanges dozens of small sequential requests with a server 5,000 km away pays this floor on every request. Hence the rule: put the data and the compute **close to the users** and **close to each other**.

**Availability.** A service is "99.95% available" if it is down on average 0.05% of the time, that is, 262.8 minutes a year. Here are a few reference points, computed with $(1-a)\times 525{,}600$ minutes:

```python hide-code
def minutes_per_year(a): return (1 - a) * 365 * 24 * 60
levels = [0.99, 0.999, 0.9995, 0.9999, 0.99999]
print(pd.DataFrame({"availability": [f"{100 * a:.3f}%" for a in levels], "downtime per year (minutes)": [minutes_per_year(a) for a in levels]}).round(1).to_string(index=False))
```
<!--output-->
```text
availability  downtime per year (minutes)
     99.000%                       5256.0
     99.900%                        525.6
     99.950%                        262.8
     99.990%                         52.6
     99.999%                          5.3
```

When a service depends on several components, their availabilities **combine**:

- **in series** (all of them must work): $A=a_1\times a_2\times\cdots\times a_k$. The failure rates nearly add up;
- **in parallel** (one working component is enough): $A=1-(1-a)^n$ for $n$ identical, independent replicas. The failure rates multiply;
- **with imperfect failover**: if switching to the replica succeeds with probability $f$, the availability of a duplicated component is $A=a^2+2a(1-a)f$ (both replicas work, or only one works and the failover succeeds).

Let us apply this to one of the shop's services, made of a load balancer (99.99%), an application (99.95%) and a database (99.95%), in series.

```python hide-code
a_lb, a_app, a_db = 0.9999, 0.9995, 0.9995
def double(a, f=1.0): return a * a + 2 * a * (1 - a) * f          # two replicas, failover succeeds with probability f
def double_lb(a): return 1 - (1 - a) ** 2                          # replicated balancer, with no delicate failover
designs = {
    "A. one instance of each": a_lb * a_app * a_db,
    "B. app and database doubled (2 zones), perfect failover": a_lb * double(a_app) * double(a_db),
    "C. same, failover succeeds 99% of the time": a_lb * double(a_app, 0.99) * double(a_db, 0.99),
    "D. like B, balancer doubled too": double_lb(a_lb) * double(a_app) * double(a_db),
    "E. like C, balancer doubled too": double_lb(a_lb) * double(a_app, 0.99) * double(a_db, 0.99),
}
res_avail = pd.DataFrame({"availability": list(designs.values()), "downtime (min/year)": [minutes_per_year(v) for v in designs.values()]}, index=list(designs.keys()))
shown = res_avail.copy(); shown["availability"] = [f"{100 * v:.4f}%" for v in shown["availability"]]
print(shown.round(1).to_string())
```
<!--output-->
```text
                                                        availability  downtime (min/year)
A. one instance of each                                     99.8900%                578.0
B. app and database doubled (2 zones), perfect failover     99.9900%                 52.8
C. same, failover succeeds 99% of the time                  99.9880%                 63.3
D. like B, balancer doubled too                             99.9999%                  0.3
E. like C, balancer doubled too                             99.9980%                 10.8
```

There are three lessons, all in this table. (1) **Redundancy pays off enormously** when it is put in the right place: going from A to D divides downtime by more than 2,000. (2) **A chain is only as strong as its weakest link**: in B, doubling the application and the database only brings downtime down to about 53 minutes a year, because the balancer, still a single copy, accounts for almost all of it. (3) **Imperfect failover eats into the gains**: in C, the mere fact that failover fails 1 time in 100 pushes downtime from 53 back up to 63 minutes; and in E, compared with D, it goes from less than a minute to about 11 minutes.

```python hide
fig, ax = plt.subplots(figsize=(9, 3.9))
names = ["A", "B", "C", "D", "E"]
vals = res_avail["downtime (min/year)"].to_numpy()
cols = [RED, ORANGE, ORANGE, AQUA, AQUA]
b = ax.bar(names, vals, color=cols, width=0.6)
ax.set_yscale("log"); ax.set_ylim(0.1, 2000)
for r, v in zip(b, vals):
    ax.text(r.get_x() + r.get_width() / 2, v * 1.15, f"{v:.1f}", ha="center", fontsize=9)
ax.set_ylabel("downtime (minutes per year, log scale)")
ax.set_title("Five architectures for the same service: the weak link dominates")
ax.grid(axis="x", visible=False)
plt.tight_layout(); style.save(fig, "ch06-availability.png")
```
<!--output-->
```text
figure: ch06-availability.png
```

![Yearly downtime (in minutes, log scale) of five architectures for the same service. Doubling the application and the database (B) leaves a single balancer that dominates; doubling the balancer too (D, E) makes the downtime plunge.](figures/ch06-availability.png)

> ⚠️ **Pitfall: independence.** These formulas assume that failures are **independent**. Two availability zones in the same region largely are (separate power, cooling and network), but not completely: a configuration error, a faulty update or an outage of the provider's management service hits both. This is why very high levels of availability also require different **regions**, and regular failover drills.

> 💡 **An advertised availability is not a guarantee of service.** Providers' "service level agreements" (*SLAs*) generally specify what is **refunded** in case of an outage (a credit equal to a fraction of the bill), not what the outage costs your business. Read the conditions, which vary from one service to another and are **to be checked**.

### 6.1.5 The shared responsibility model

"My provider is responsible for security" is one of the most dangerous sentences in the vocabulary of the cloud. The provider secures **the cloud** (the buildings, the hardware, the virtualization). **You** secure **what you put in the cloud**: your data, your identities, your configurations. The boundary moves with the service level:

```python hide
layers = ["Data and usage", "Identities and access", "Applications", "Execution (runtime, middleware)", "Operating system", "Virtualization", "Hardware and physical network", "Buildings and power"]
models = ["On premises", "IaaS", "PaaS", "FaaS", "SaaS"]
# 1 = you, 0 = the provider
resp = np.array([
    [1, 1, 1, 1, 1],   # data: always you
    [1, 1, 1, 1, 1],   # identities and access: always you
    [1, 1, 1, 1, 0],   # applications
    [1, 1, 0, 0, 0],   # execution
    [1, 1, 0, 0, 0],   # operating system
    [1, 0, 0, 0, 0],   # virtualization
    [1, 0, 0, 0, 0],   # hardware
    [1, 0, 0, 0, 0],   # buildings
])
fig, ax = plt.subplots(figsize=(8.6, 4.2))
for i in range(len(layers)):
    for j in range(len(models)):
        ax.add_patch(plt.Rectangle((j, len(layers) - 1 - i), 0.94, 0.9, color=ORANGE if resp[i, j] else BLUE, alpha=0.85))
        ax.text(j + 0.47, len(layers) - 1 - i + 0.45, "you" if resp[i, j] else "provider", ha="center", va="center", color="white", fontsize=8.5)
ax.set_xlim(0, len(models)); ax.set_ylim(0, len(layers))
ax.set_xticks(np.arange(len(models)) + 0.47); ax.set_xticklabels(models)
ax.set_yticks(np.arange(len(layers)) + 0.45); ax.set_yticklabels(layers[::-1])
ax.xaxis.tick_top(); ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.set_title("Who is responsible for what? (simplified diagram)", pad=26, fontsize=10.5)
plt.tight_layout(); style.save(fig, "ch06-responsibility.png")
```
<!--output-->
```text
figure: ch06-responsibility.png
```

![How responsibilities are shared at each service level: data and identities always remain the customer's job; the closer you get to finished software, the more of the lower layers the provider takes on.](figures/ch06-responsibility.png)

Two rows never change: **data**, and **identities and access**. This is why the most frequent security incidents in the cloud do not come from a flaw on the provider's side, but from a customer's configuration (a storage space left open to everyone, an access key published by mistake: section 6.3.4).

### 6.1.6 Lock-in and data gravity

Two forces make it hard to leave. The first is **lock-in**: the more you use services specific to one provider (a proprietary database, an orchestration format, features that exist nowhere else), the more it costs to migrate, because you have to rewrite. Using standard building blocks (containers, SQL, open formats such as Parquet) reduces this cost without eliminating it.

The second is **data gravity**: data attracts compute. Moving a large volume is slow, and it is billed. How long does it take to transfer data? Just divide the volume by the effective throughput, which we take as 70% of the nominal throughput.

```python hide-code
cases = [(1, 1), (50, 1), (50, 10), (500, 10)]
rows = []
for tb, gbps in cases:
    seconds = tb * 1e12 * 8 / (gbps * 1e9 * 0.7)
    rows.append({"volume (TB)": tb, "throughput (Gbit/s)": gbps, "duration (days)": seconds / 86400})
print(pd.DataFrame(rows).round(2).to_string(index=False))
```
<!--output-->
```text
 volume (TB)  throughput (Gbit/s)  duration (days)
           1                    1             0.13
          50                    1             6.61
          50                   10             0.66
         500                   10             6.61
```

Fifty terabytes over a 1 Gbit/s link take more than six days, **not counting the egress bill** (section 6.3.3). Hence the design rule: *compute goes to the data, not the other way around*. It is also why, for very large volumes, some providers offer to ship disks by courier, which is faster than a network.

> ✅ **Key takeaways.**
> - The cloud turns **capital** spending into **consumption** spending: it is a good deal when the **utilization rate** is low or demand is **highly variable**; a machine used more than ~77% of the time (in our invented example) is cheaper to own.
> - **Elasticity** is worth whatever the peak-to-mean ratio of your demand is worth.
> - Choosing a service level (IaaS, PaaS, FaaS, SaaS) means trading simplicity against dependence.
> - **Physics** sets a floor on latency; **availability** combines in series (multiply the availabilities) and in parallel (multiply the failure rates), and **the weak link dominates**.
> - **Data** and **identities** always remain **your** responsibility.
> - Lock-in and data gravity make leaving expensive: plan for it from the design stage.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.3 (capex or opex, sizing and elasticity, availability of an architecture), exercises 6.1 to 6.5.
