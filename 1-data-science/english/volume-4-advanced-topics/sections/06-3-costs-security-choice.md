## 6.3 Costs, security and choice

> **In this section**: purchase options and their break-even points (6.3.1), the discipline of cost control known as FinOps (6.3.2), the trap of egress fees (6.3.3), security (6.3.4), compliance and data residency (6.3.5), the choice between cloud, on premises, hybrid and multicloud (6.3.6), preparing your exit (6.3.7) and the limits of this reasoning (6.3.8).

The first two sections described what the cloud **is**. This one deals with what it **costs** and what it **risks**, the two subjects on which surprises are most frequent. As a reminder, all prices are **invented** and to be checked; only the **form** of the calculations matters.

### 6.3.1 Purchase options and their break-even points

For the same virtual machine, a provider generally offers several ways to pay:

| Option | Principle | Invented price (\$/h) | What you give up |
|---|---|---|---|
| **On demand** | you pay per hour of use, with no commitment | 0.40 | the highest hourly price, the greatest freedom |
| **Reserved** (or "commitment plan") | you commit for a year and pay for **all** the hours of the month, used or not | 0.25 | cheaper if you use it a lot, a dead loss otherwise |
| **Spot** (or "preemptible") | surplus capacity, which the provider can **take back** at short notice | 0.12 | the work gets interrupted: keep it for **restartable** jobs |
| **Serverless** | you pay per request or per millisecond | see below | no cost when idle, but a higher unit price |

**Reserved or on demand?** A reservation is billed for all 730 hours of the month. It becomes a better deal than on demand as soon as the share of the month you use exceeds the ratio of the two prices.

```python hide-code
h_res = P["vm_res"] * P["hours_month"] / P["vm_od"]
h_spot = P["vm_spot"] * 1.15
print(f"break-even point of the reservation: {h_res:.1f} h per month, that is {h_res / P['hours_month']:.1%} of the time")
print(f"effective spot price with 15% of the work redone: ${h_spot:.3f} per useful hour (against {P['vm_od']:.2f} on demand)")
```
<!--output-->
```text
break-even point of the reservation: 456.2 h per month, that is 62.5% of the time
effective spot price with 15% of the work redone: $0.138 per useful hour (against 0.40 on demand)
```

How to read it: a machine used **more than 62.5% of the time** (five eighths) is worth reserving; below that, the reservation loses money. **Spot**, even counting 15% of the work redone after interruptions, remains far cheaper than on demand, provided that the job can stand being interrupted (training with regular checkpoints, batch processing).

In practice, we **combine** the options: a permanent base that is reserved, and peaks on demand or on spot. Here is an example: a load of **10 machines running permanently**, plus **20 extra machines for 146 hours a month** (20% of the time).

```python hide-code
base, extra, h_extra = 10, 20, 146
ih_base, ih_extra = base * P["hours_month"], extra * h_extra
strat = {
    "all on demand": (ih_base + ih_extra) * P["vm_od"],
    "all reserved, sized for the peak": (base + extra) * P["vm_res"] * P["hours_month"],
    "reserved base + peaks on demand": base * P["vm_res"] * P["hours_month"] + ih_extra * P["vm_od"],
    "reserved base + peaks on spot": base * P["vm_res"] * P["hours_month"] + ih_extra * P["vm_spot"] * 1.15,
}
res_options = pd.DataFrame({"strategy": list(strat), "monthly cost ($)": [round(v) for v in strat.values()]})
res_options['gap with "all on demand"'] = [f"{v / strat['all on demand'] - 1:+.0%}" for v in strat.values()]
print(res_options.to_string(index=False))
```
<!--output-->
```text
                        strategy  monthly cost ($) gap with "all on demand"
                   all on demand              4088                      +0%
all reserved, sized for the peak              5475                     +34%
 reserved base + peaks on demand              2993                     -27%
   reserved base + peaks on spot              2228                     -45%
```

The mixed strategy beats both extremes: **reserve the base, rent the peak**. Reserving at the level of the peak costs more than reserving nothing, because twenty machines are paid for all year long and used only a fifth of the time.

**Serverless or a rented machine?** A function billed per request (invented all-inclusive price: \$1.87 per million requests) is unbeatable when traffic is low or irregular; a machine at \$0.10 an hour costs \$73 a month whether there are requests or not.

```python hide-code
price_req_m, vm_month = 1.87, 0.10 * P["hours_month"]
threshold_req = vm_month / price_req_m
print(f"rented machine: ${vm_month:.0f} per month; function: ${price_req_m} per million requests")
print(f"threshold: {threshold_req:.1f} million requests per month, or about {threshold_req * 1e6 / (P['hours_month'] * 3600):.0f} requests per second on average")
```
<!--output-->
```text
rented machine: $73 per month; function: $1.87 per million requests
threshold: 39.0 million requests per month, or about 15 requests per second on average
```

```python hide
fig, ax = plt.subplots(1, 2, figsize=(11, 4.0))
hh = np.linspace(0, P["hours_month"], 200)
ax[0].plot(hh, P["vm_od"] * hh, color=BLUE, lw=2, label="on demand")
ax[0].plot(hh, np.full_like(hh, P["vm_res"] * P["hours_month"]), color=ORANGE, lw=2, label="reserved (paid in full)")
ax[0].plot(hh, P["vm_spot"] * 1.15 * hh, color=AQUA, lw=2, label="spot (+15% of work redone)")
ax[0].axvline(h_res, color=MUTED, ls="--", lw=1)
ax[0].text(h_res + 8, 20, f"threshold: {h_res:.0f} h", color=INK2, fontsize=9)
ax[0].set_xlabel("hours of use in the month"); ax[0].set_ylabel("monthly cost ($, invented prices)"); ax[0].set_title("One machine: three purchase options"); ax[0].legend(frameon=False, fontsize=8.5, loc="upper left")
mm = np.linspace(0, 80, 200)
ax[1].plot(mm, price_req_m * mm, color=VIOLET, lw=2, label="function (per request)")
ax[1].plot(mm, np.full_like(mm, vm_month), color=BLUE, lw=2, label="rented machine (flat rate)")
ax[1].axvline(threshold_req, color=MUTED, ls="--", lw=1)
ax[1].text(threshold_req + 1.5, 10, f"threshold: {threshold_req:.0f}M req.", color=INK2, fontsize=9)
ax[1].set_xlabel("millions of requests per month"); ax[1].set_ylabel("monthly cost ($, invented prices)"); ax[1].set_title("Function or machine?"); ax[1].legend(frameon=False, fontsize=8.5, loc="upper left")
plt.tight_layout(); style.save(fig, "ch06-purchase-options.png")
```
<!--output-->
```text
figure: ch06-purchase-options.png
```

![Left: monthly cost of a machine by hours of use for three purchase options; the reservation (horizontal line) crosses the "on demand" line at about 456 hours. Right: monthly cost of a function billed per request (rising line) and of a machine rented at a flat rate (horizontal line); they cross at around 39 million requests.](figures/ch06-purchase-options.png)

> 💡 **Two thresholds, one method.** In both cases, we compare a cost **proportional to usage** (on demand, per request) with a **fixed** cost (reservation, rented machine): the fixed cost wins beyond a certain threshold. The threshold is the ratio of the two prices, and it has to be set against **your** usage profile, not the catalog's.

### 6.3.2 FinOps: keeping the bill under control

A cloud bill grows quietly: a forgotten test machine, a disk that was never detached, a development environment left on overnight. The discipline of **measuring, allocating and optimizing** this spending is called **FinOps** (finance + operations). Its basic practices are:

- **Tagging** every resource: project, team, environment, owner. Without a tag, a cost belongs to no one, so no one reduces it.
- **Budgets and alerts**: a monthly cap per project, with an alert at 50%, 80% and 100%; the alert is a signal, not a brake, unless you explicitly program a shutdown.
- **Idle resources**: find and stop whatever is no longer used (machines with utilization close to zero, unattached disks, old backups).
- **Rightsizing**: move whatever is oversized to a smaller size.
- **Scheduling**: switch off development environments outside working hours.
- **Reviewing** every month: the bill is read like a dashboard.

Here is an (invented) numerical model to get a feel for the scale: a fleet of **40 machines**, 40% of them development environments.

```python hide
rng = np.random.default_rng(6003)
n = 40
fleet = pd.DataFrame({
    "price_h": rng.choice([0.10, 0.20, 0.40, 0.80], size=n, p=[0.3, 0.3, 0.25, 0.15]),
    "cpu": np.clip(rng.beta(1.2, 5, size=n), 0.06, 0.95),
    "env": rng.choice(["prod", "dev"], size=n, p=[0.6, 0.4]),
    "tagged": rng.random(n) < 0.55,
})
fleet.loc[rng.choice(n, 6, replace=False), "cpu"] = rng.uniform(0.005, 0.04, 6)
fleet["cost"] = fleet["price_h"] * P["hours_month"]
bill = fleet["cost"].sum()
idle = fleet["cpu"] < 0.05
underused = (fleet["cpu"] >= 0.05) & (fleet["cpu"] < 0.20)
dev_active = (fleet["env"] == "dev") & ~idle
sav_idle = fleet.loc[idle, "cost"].sum()
sav_schedule = 0.64 * fleet.loc[dev_active, "cost"].sum()
sav_size = 0.50 * fleet.loc[underused & ~dev_active, "cost"].sum()
print(f"monthly bill of the fleet: ${bill:,.0f}; untagged share: {fleet.loc[~fleet['tagged'], 'cost'].sum() / bill:.0%}")
```
<!--output-->
```text
monthly bill of the fleet: $7,592; untagged share: 54%
```

```python hide-code
actions = pd.DataFrame({
    "action": ["stop the idle machines (< 5% CPU)", "switch off development outside working hours", "move underused machines (5-20%) down one size"],
    "machines": [int(idle.sum()), int(dev_active.sum()), int((underused & ~dev_active).sum())],
    "savings ($/month)": [round(sav_idle), round(sav_schedule), round(sav_size)],
})
actions["share of the bill"] = [f"{v / bill:.0%}" for v in actions["savings ($/month)"]]
print(actions.to_string(index=False))
total = sav_idle + sav_schedule + sav_size
print(f"total: ${total:,.0f} per month, or {total / bill:.0%} of the bill")
```
<!--output-->
```text
                                       action  machines  savings ($/month) share of the bill
            stop the idle machines (< 5% CPU)         6               1241               16%
 switch off development outside working hours        15               1775               23%
move underused machines (5-20%) down one size        11               1095               14%
total: $4,111 per month, or 54% of the bill
```

Assumptions of the calculation: a development environment switched off from 8 p.m. to 8 a.m. and on weekends runs only 36% of the time (hence savings of 64%); one size down halves the price; the savings are counted in order, with no double counting. Here, these three moves add up to **more than half** of the bill, and more than half of the spending is not attached to anyone (54%). These proportions are in no way general, but the **message** is robust: in an unmonitored fleet, **a substantial share of the bill** can be saved with a few simple moves, and the first step is to **know what you have**, hence the importance of tags.

> ⚠️ **Optimizing does not always mean saving.** An "idle" machine is sometimes a backup server; a development environment switched off at night rules out a long training run; moving down a size can degrade latency. Every action must be checked with the owners of the resource: tags again.

### 6.3.3 The trap of egress fees

Many providers charge little or nothing for data coming **in**, but charge for data going **out** (*egress*) to the internet or to another provider, by the gigabyte. It is an item that is forgotten when the quote is drawn up, and it can exceed the cost of compute.

Here is an example (invented prices: egress at \$0.08 per gigabyte): a data export service that sends **20 terabytes a month** to its customers, with \$160 of compute.

```python hide-code
egress_price, compute = 0.08, 160.0
volumes = [1, 5, 20, 50]                                         # TB sent out per month
tab_egress = pd.DataFrame({"egress (TB/month)": volumes, "compute ($)": compute, "egress ($)": [v * 1000 * egress_price for v in volumes]})
tab_egress["egress share of the bill"] = [f"{s / (s + compute):.0%}" for s in tab_egress["egress ($)"]]
print(tab_egress.to_string(index=False))
```
<!--output-->
```text
 egress (TB/month)  compute ($)  egress ($) egress share of the bill
                 1        160.0        80.0                      33%
                 5        160.0       400.0                      71%
                20        160.0      1600.0                      91%
                50        160.0      4000.0                      96%
```

At 20 TB a month, the egress bill is **ten times** the compute bill. It also comes in at a critical moment: to **leave** the provider, you have to take **all** the data out once, which is priced with the same formula: with 200 TB stored, the one-time egress cost is 200,000 GB × \$0.08 = **\$16,000**, on top of the days of transfer (section 6.1.4) and the migration work.

Four levers reduce the bill, and they can be combined. Here are the first two:

```python hide-code
base_egress = 20 * 1000 * egress_price
levers = {
    "starting point": base_egress,
    "compression (÷ 3, for example Parquet instead of CSV)": base_egress / 3,
    "edge cache (70% of requests served without egress)": base_egress * 0.3,
    "both together": base_egress / 3 * 0.3,
}
print(pd.DataFrame({"lever": list(levers), "egress ($/month)": [round(v) for v in levers.values()]}).to_string(index=False))
```
<!--output-->
```text
                                                lever  egress ($/month)
                                       starting point              1600
compression (÷ 3, for example Parquet instead of CSV)               533
   edge cache (70% of requests served without egress)               480
                                        both together               160
```

The other two levers cannot be simulated in one line but are just as effective: **keep the compute in the same region as the data** (internal traffic is free, or nearly so), and **negotiate** or choose a provider with reduced egress rates (some offer them), an option to be checked.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(11, 4.0))
x = np.arange(len(volumes)); w = 0.38
ax[0].bar(x - w / 2, [compute] * len(volumes), w, color=BLUE, label="compute")
ax[0].bar(x + w / 2, tab_egress["egress ($)"], w, color=ORANGE, label="data egress")
ax[0].yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
ax[0].set_xticks(x); ax[0].set_xticklabels([f"{v} TB" for v in volumes]); ax[0].set_ylabel("$ per month (invented prices)"); ax[0].set_title("Egress soon overtakes compute"); ax[0].legend(frameon=False); ax[0].grid(axis="x", visible=False)
bars = ax[1].barh(list(levers)[::-1], list(levers.values())[::-1], color=[VIOLET, AQUA, AQUA, RED])
for b_, v in zip(bars, list(levers.values())[::-1]): ax[1].text(v + 25, b_.get_y() + b_.get_height() / 2, f"${v:,.0f}", va="center", fontsize=8.5)
ax[1].xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
ax[1].set_xlim(0, base_egress * 1.2); ax[1].set_xlabel("egress ($ per month)"); ax[1].set_title("Two levers, alone and then combined"); ax[1].grid(axis="y", visible=False)
ax[1].set_yticks(range(len(levers))); ax[1].set_yticklabels([t.split(" (")[0] for t in list(levers)[::-1]], fontsize=8.5)
plt.tight_layout(); style.save(fig, "ch06-egress.png")
```
<!--output-->
```text
figure: ch06-egress.png
```

![Left: for volumes of 1, 5, 20 and 50 terabytes sent out per month, the cost of compute (constant, in blue) and of data egress (in orange, rising). Right: monthly egress cost for 20 terabytes in four situations: starting point, compression, cache, compression and cache together.](figures/ch06-egress.png)

> 💡 **A reflex when reading a quote**: besides the price of compute and storage, ask "**how much data will go out, and where to?**". A quote that does not put a figure on this item is incomplete.

### 6.3.4 Security: least privilege, encryption, secrets, logs

The shared responsibility model (section 6.1.5) has a corollary: the security of **your** configuration is up to you. Five principles cover the essentials.

1. **Least privilege.** Each person and each program receives **only** the rights they need, on **only** the resources concerned. Avoid wildcards ("all actions", "all resources").
2. **Encryption.** *At rest* (stored data is encrypted, with a key managed by the provider or by you) and *in transit* (encrypted connections, for example HTTPS). It is usually a box to tick: there is no reason to do without it.
3. **Secrets out of the code.** Passwords, access keys and tokens are written **neither in the code, nor in a repository, nor in a container image**; they are kept in a **secrets manager** (6.2.7) or, at the very least, in environment variables, and anything that may have leaked is **renewed** regularly.
4. **Audit logs.** Turn on the recording of **who did what, and when** (6.2.7); without it, an incident cannot be understood.
5. **Defense in depth and strong authentication.** A second factor on every human account, private networks for the databases, and the certainty that no sensitive resource is exposed to the whole internet by default.

Here is a **deliberately dangerous** access policy, in a generic format inspired by the JSON policies of the major providers (it is a teaching example, neither run nor usable as is):

```json noexec
{
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "storage:*",
      "Resource": "*"
    }
  ]
}
```

It says: "**anyone** (`*`) can perform **any storage action** (`*`) on **all** resources (`*`)". Three wildcards, three flaws: such a storage space can be read, modified and erased by everyone. The corrected version restricts each of the three dimensions:

```json noexec
{
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {"Group": "analysts"},
      "Action": ["storage:Read", "storage:List"],
      "Resource": "bucket/sales-2026/*",
      "Condition": {"EncryptedConnection": true}
    }
  ]
}
```

The "analysts" group can **read and list** (not write, not delete) **a single folder**, and only over an **encrypted connection**. These checks can be made by hand… or **programmed**: here is a small auditor that tracks down wildcards and rules without conditions.

```python hide
dangerous = {"Statement": [{"Effect": "Allow", "Principal": "*", "Action": "storage:*", "Resource": "*"}]}
corrected = {"Statement": [{"Effect": "Allow", "Principal": {"Group": "analysts"}, "Action": ["storage:Read", "storage:List"],
                            "Resource": "bucket/sales-2026/*", "Condition": {"EncryptedConnection": True}}]}
```

```python
def audit(policy):
    flaws = []
    for r in policy["Statement"]:
        actions = [r["Action"]] if isinstance(r["Action"], str) else r["Action"]
        if r.get("Principal") == "*":
            flaws.append("principal: anyone")
        if any(a.endswith("*") for a in actions):
            flaws.append("action: wildcard")
        if r["Resource"] == "*":
            flaws.append("resource: all")
        if not r.get("Condition"):
            flaws.append("no condition (encryption, origin)")
    return flaws
print("dangerous:", audit(dangerous))
print("corrected:", audit(corrected))
```
<!--output-->
```text
dangerous: ['principal: anyone', 'action: wildcard', 'resource: all', 'no condition (encryption, origin)']
corrected: []
```

This auditor is **minimal**: it does not replace the providers' analysis tools (which understand the complete policy language and its interactions), but it shows that the security of a configuration is, like the rest of this volume, **something you can test automatically**. Application 6.6 of the workbook extends it with a severity score, on other policies.

Another textbook case is **a secret in the code** (example not run, the key is fictional):

```python noexec
ACCESS_KEY = "FAKE-KEY-ABC123"            # DANGER: will be published with the repository
```

The fix takes one line (reading from the environment, which is filled by the secrets manager):

```python noexec
import os
ACCESS_KEY = os.environ["ACCESS_KEY"]     # the key is never in the repository
```

> ⚠️ **A key published by mistake is a compromised key.** Even if it is removed from the repository in the next commit, it stays in the **history** and may have been copied by bots within minutes. The only correct response is to **revoke it and create a new one**, not to hide it.

### 6.3.5 Compliance and data residency

When data is **personal** (customers, employees), the law governs how it is processed: declared purpose, minimization, limited retention, rights of access and erasure, security. This has very concrete consequences in the cloud. Volume IV does not cover the legal side, but you should know the **questions to ask**:

- **Where** (in which country) is the data stored and processed? This is called data **residency**; providers let you choose the **region** (6.1.4), and some regulations require a specific geographic area.
- **Who** can access it, including the provider's staff, and under which jurisdiction? A provider subject to the law of another country may be forced to hand over data stored elsewhere: this is the subject of **sovereignty**.
- **Which contracts** bind the customer and the provider (data processing agreement, retention period, incident notification)?
- **Which certifications** does the provider display, and do they really cover the service you use?
- **How** do you really delete a piece of data (including from backups and logs)?

> ⚠️ **This chapter does not give legal advice.** The rules depend on the country, the industry and the type of data, and they change. For any real project that handles personal data, involve a lawyer or a data protection officer **from the design stage**: changing regions or providers after the fact is expensive (6.3.3).

### 6.3.6 Choosing: cloud, on premises, hybrid or multicloud

There are four options, and none is "the right one":

| Option | Principle | Strengths | Weaknesses |
|---|---|---|---|
| **Public cloud** | everything with one provider | quick start, elasticity, managed services | dependence, variable costs, expensive egress |
| **On premises** | your own servers | full control, stable cost at high utilization, data at home | investment, skills, no elasticity |
| **Hybrid** | part at home, part in the cloud | sensitive data at home, peaks in the cloud | complexity of the link and of running both |
| **Multicloud** | several providers | limits dependence, choice of the best service | complexity, multiple skill sets, loss of each provider's own services |

Section 6.1.1 gave a numerical criterion for comparing cloud and on premises: above a certain **utilization rate** (77% with the invented prices), the purchased server is cheaper per useful hour. That is not enough to decide: you also have to weigh criteria that are not easy to put into numbers.

**Decision checklist.** For each project, answer honestly:

1. **Load profile**: is demand stable (reserved or on premises) or highly variable (elastic cloud)?
2. **Full cost**: have you counted egress, staff, licenses, backup, redundancy, security?
3. **Skills**: does the team know how to run servers? Does it know how to monitor a cloud bill?
4. **Regulatory constraints**: residency, sovereignty, certification.
5. **Target availability**: what outage is tolerable, and for how long (6.1.4)?
6. **Acceptable dependence**: how much of the architecture relies on proprietary services (6.1.6)?
7. **Time horizon**: how long will the project live? A three-month prototype does not have the same needs as a ten-year system.
8. **Exit plan**: do you know how you would leave, and at what cost (6.3.7)?

> 💡 **Rule of thumb**: start in the cloud to **learn fast** (immediate start, no investment), then **measure**; come back to the list above when the load stabilizes, because that is when a reservation, or even on premises, can become a better deal. Multicloud, for its part, is rarely a starting point: it is justified by a specific constraint (regulation, resilience, a one-of-a-kind service), not by principle.

### 6.3.7 Preparing your exit

Nobody chooses a provider while thinking about leaving, and yet that is what limits lock-in (6.1.6). Here are a few actions that cost little **as long as they are taken from the start**:

- **Open formats**: Parquet, CSV, JSON, models exported to the ONNX format (chapter 1) rather than proprietary formats.
- **Containers** and **standard orchestration**: a containerized service moves more easily than a function written for a proprietary API.
- **Infrastructure described as code**: a file describing the infrastructure can be replayed elsewhere more easily than a click in a console (the principle of reproducibility, chapter 4).
- **Backups** outside the main provider, at least for critical data.
- **Isolating proprietary services**: if you use any, put them behind an **interface** of your own, so that you have only one piece to replace.
- **Putting a figure on the exit cost** (6.3.3) **before** committing, then reassessing it every year.
- **Testing**: an exit plan that has never been tried is a hypothesis. A partial restore at another provider, once a year, says more than a document.

### 6.3.8 The limits of this reasoning

> ⚠️ **Keep in mind.**
> - All the prices in this chapter are **invented** and simplified. Real price lists have dozens of dimensions (regions, sizes, systems, volume tiers, discounts); the official calculators and a **small-scale trial** are better than a model.
> - The thresholds (reservation, serverless, storage) depend on assumptions about usage: a **sensitivity analysis** (what happens if usage doubles, or if the egress price is halved?) must always accompany the figure.
> - **Human costs** (time spent operating, learning, migrating) often weigh more than resource costs, and are hard to estimate.
> - **Non-financial risks** (a long outage at a provider, a change in terms, new regulations) cannot all be put into numbers; treat them with scenarios, not with averages.
> - The security configuration examples are **illustrations**: any real deployment deserves a review by someone competent in security.

> ✅ **Key takeaways.**
> - A purchase option is chosen by means of a **threshold**: a fixed cost (reservation) beats a proportional cost (on demand) beyond a certain usage; **reserve the base** and **rent the peak**, on spot for restartable jobs.
> - **FinOps** rests on three verbs: **measure**, **allocate** (tags), **optimize** (stop, rightsize, schedule).
> - **Egress fees** are the forgotten item: put a figure on them in every quote, because they weigh both on day-to-day operations and on leaving the provider.
> - Security: **least privilege**, **encryption**, **secrets out of the code**, **audit logs**; an access policy with wildcards is the most frequent cause of incidents.
> - Compliance: **where**, **who**, **which contracts**; to be handled with a lawyer, from the design stage.
> - The choice between cloud, on premises, hybrid and multicloud is made with a **list of criteria** and **reassessed** when the load stabilizes; **prepare your exit** from the start.

> 📒 **Practice.** Workbook, chapter 6: applications 6.6 (audit of an access policy), 6.7 (comparison of purchase options) and 6.8 (decision grid and sensitivity), exercises 6.9 to 6.12.
