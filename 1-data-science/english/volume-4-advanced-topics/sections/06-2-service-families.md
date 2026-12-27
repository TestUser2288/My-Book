## 6.2 The main families of services

A public cloud catalog lists hundreds of services, but they fall into **six families**. Knowing these is enough to read any offer: the names change from one provider to another, the functions do not. For each family, we look at what it does, what it costs its user in **thinking** (and not only in dollars), and how it relates to what we have studied in this volume.

### 6.2.1 Compute: virtual machines, containers, functions

There are three ways to run code, from the closest to the hardware to the most abstract:

- **Virtual machine**: a complete computer (operating system included), rented by the hour or by the second. You configure it as you like; you are responsible for it (updates, system security). Starting a new machine takes on the order of **minutes**.
- **Container**: the code and its dependencies, packaged in a standard image (chapter 4, section 4.6) that runs on a shared machine. A managed container service places, restarts and scales the containers. Startup is counted in **seconds**.
- **On-demand function** (*serverless*): you supply a function, the provider runs it **when a request arrives** and bills you per execution. There is no server to manage, and no bill when there is no traffic. The downside: the **cold start** (the first request after an idle period waits for the function to load), limits on duration and memory, and a strong dependence on the provider.

These orders of magnitude are **to be checked** with each provider. What matters for design is their **consequence**: *the faster the unit of compute starts, the more closely it can follow demand, and so the less unused capacity you pay for*. Let us measure this with a simulation.

**The experiment.** A queue of requests to one of the shop's services, minute by minute over a day. Demand follows a gentle cycle with a peak at noon, then a **sudden spike** at 7 p.m. (a flash sale announced on social media: in about a quarter of an hour, traffic is multiplied by more than 13). Each instance handles 60 requests per minute. We compare four capacity policies:

1. **static at the peak**: we provision the number of instances needed for the spike, all day long;
2. **static at the mean** (+ 30% margin);
3. **autoscaling of virtual machines**: the orchestrator adds instances when the load exceeds 60% of capacity two minutes in a row, and they take **5 minutes** to start;
4. **autoscaling of containers**: same rule, but with a **1-minute** startup and an immediate decision.

We measure the number of instance-hours consumed (hence the cost) and the **wait**: a request that arrives when the queue is long waits, in minutes, for the size of the queue divided by the capacity.

```python hide
rng = np.random.default_rng(6002)
T = 1440; minutes = np.arange(T); mu = 60                      # minutes in a day; requests handled per instance and per minute
lam = 120 + 380 * np.exp(-0.5 * ((minutes - 12 * 60) / 90) ** 2) + 1500 * np.exp(-0.5 * ((minutes - 19 * 60) / 5) ** 2)
arr = rng.poisson(lam)                                         # arrivals per minute

def simulate(mini, startup, delay, target=0.6, maxi=25):
    inst, pend, backlog, cons, ih = mini, [], 0, 0, 0.0
    insts, waits = [], []
    for k in range(T):
        pend = [(d - 1, n) for d, n in pend]
        inst += sum(n for d, n in pend if d <= 0)
        pend = [(d, n) for d, n in pend if d > 0]
        cap = inst * mu
        backlog = max(0, backlog + arr[k] - cap)
        waits.append(backlog / max(cap, 1)); insts.append(inst); ih += inst / 60
        u = arr[k] / max(cap, 1)
        cons = cons + 1 if (u > target or backlog > 0) else 0
        if cons >= delay:
            need = min(maxi, int(np.ceil((arr[k] + backlog / 2) / (mu * target))))
            extra = max(0, need - inst - sum(n for d, n in pend))
            if extra > 0:
                pend.append((startup, extra)); cons = 0
        elif u < target * 0.5 and inst > mini and backlog == 0:
            inst -= 1
    return np.array(insts), np.array(waits), ih

peak_inst = int(np.ceil(arr.max() / mu)) + 1
policies = {
    "static at the peak": dict(mini=peak_inst, startup=99, delay=99999, maxi=peak_inst),
    "static at the mean + 30%": dict(mini=int(np.ceil(arr.mean() / mu * 1.3)), startup=99, delay=99999, maxi=25),
    "VM autoscaling (5 min startup)": dict(mini=3, startup=5, delay=2, maxi=25),
    "container autoscaling (1 min)": dict(mini=3, startup=1, delay=1, maxi=25),
}
sim = {name: simulate(**args) for name, args in policies.items()}
rows = []
for name, (insts, waits, ih) in sim.items():
    rows.append({"policy": name, "instance-hours": ih, "cost of the day ($)": ih * P["vm_od"], "minutes with a wait > 1 min (%)": 100 * (waits > 1).mean(), "longest wait (min)": waits.max()})
res_scal = pd.DataFrame(rows)
print(f"arrivals per minute: mean {arr.mean():.0f}, maximum {arr.max()}; instances needed at the peak: {peak_inst}")
```
<!--output-->
```text
arrivals per minute: mean 192, maximum 1663; instances needed at the peak: 29
```

```python hide-code
print(res_scal.round(1).to_string(index=False))
```
<!--output-->
```text
                        policy  instance-hours  cost of the day ($)  minutes with a wait > 1 min (%)  longest wait (min)
            static at the peak           696.0                278.4                              0.0                 0.0
      static at the mean + 30%           120.0                 48.0                             35.3                91.5
VM autoscaling (5 min startup)           161.9                 64.8                              1.0                 3.5
 container autoscaling (1 min)           168.4                 67.3                              0.0                 0.3
```

The reading is clear:

- **Static at the peak**: no wait at all, but the highest cost, because we pay all day long for capacity that is useful for only a few minutes.
- **Static at the mean**: the lowest cost… and the most catastrophic wait: more than a third of the day with waits of over a minute, and a longest wait of more than an hour. This is the ordinary failure of anyone who undersizes.
- **VM autoscaling**: the cost is about a quarter of that of the static policy at the peak, but the spike is poorly absorbed during the 5 minutes of startup: about 1% of the minutes of the day see a wait of more than a minute, with a maximum of a little over three minutes. For a service where every second counts, this is a critical moment.
- **Container autoscaling**: at a comparable cost, the spike is absorbed with no noticeable wait. This is the direct effect of the fast startup.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.5, 1]})
win = slice(18 * 60 + 30, 19 * 60 + 45); x = minutes[win] - 19 * 60
ax[0].fill_between(x, 0, arr[win] / mu, color="#cde2fb", label="instances needed to meet demand")
ax[0].step(x, sim["VM autoscaling (5 min startup)"][0][win], color=ORANGE, lw=1.8, where="post", label="VM autoscaling (5 min startup)")
ax[0].step(x, sim["container autoscaling (1 min)"][0][win], color=AQUA, lw=1.8, where="post", label="container autoscaling (1 min startup)")
ax[0].set_xlabel("minutes since 7 p.m."); ax[0].set_ylabel("instances"); ax[0].set_title("The 7 p.m. spike: who keeps up with demand?"); ax[0].legend(frameon=False, fontsize=8, loc="upper right"); ax[0].set_ylim(0, 38)
names = ["static\npeak", "static\nmean", "autoscaling\nVMs", "autoscaling\ncontainers"]
vals = [res_scal["cost of the day ($)"].iloc[i] for i in range(4)]
b = ax[1].bar(names, vals, color=[ORANGE, RED, VIOLET, AQUA], width=0.6)
for r, v in zip(b, vals):
    ax[1].text(r.get_x() + r.get_width() / 2, v + 5, f"${v:.0f}", ha="center", fontsize=8.5)
ax[1].set_ylabel("cost of the day ($, invented prices)"); ax[1].set_ylim(0, max(vals) * 1.15); ax[1].set_title("Cost of the day"); ax[1].grid(axis="x", visible=False)
plt.tight_layout(); style.save(fig, "ch06-autoscaling.png")
```
<!--output-->
```text
figure: ch06-autoscaling.png
```

![Left: during the 7 p.m. spike, the number of instances needed (blue area) and the number provided by the two autoscaling policies (slow-starting virtual machines in orange, fast-starting containers in green). Right: cost of the day for the four policies, with invented prices.](figures/ch06-autoscaling.png)

> 💡 **Serverless pushes the logic to the extreme**: starting in a fraction of a second (cold starts aside) and billing per request make it possible to **pay nothing when nothing happens**. Section 6.3.1 works out the number of requests above which a rented machine becomes cheaper than a function.

> ⚠️ **Limits of this model.** A real request queue has latency requirements for each request (and not only an average wait), autoscaling reacts to noisy, delayed measurements, and multiplying instances assumes that the service is **stateless** (it keeps nothing in memory from one request to the next: see 4.2). The model shows a **direction**, not values.

### 6.2.2 Storage: object, block, file, and its tiers

There are three forms of storage, for three uses:

| Form | Principle | Typical use | Remark |
|---|---|---|---|
| **Object** | files ("objects") kept in flat containers ("buckets"), accessible through a web address | raw data, Parquet files, backups, images, models | very cheap, can grow almost without limit, accessed over the network |
| **Block** | a virtual disk attached to a machine | operating system, databases | fast, but tied to one machine |
| **File** | a folder shared between several machines | file sharing, legacy code | convenient, more expensive for the same volume |

**Object** storage is the centerpiece of data architectures: it is where raw data is dropped, where Spark reads its Parquet files (chapter 3) and where trained models are kept (chapter 4). It generally offers several **tiers**: *hot* (frequent access, higher storage cost), *cold* (infrequent access) and *archive* (very infrequent access, very cheap to keep, but slow and expensive to retrieve). The trap is to believe that the tier with the cheapest gigabyte is simply the cheapest: you have to add the **retrieval cost**.

Here is a model with invented prices: 10 TB of data, with these rates (per GB and per month): hot \$0.023; cold \$0.012 plus \$0.010 per GB retrieved; archive \$0.002 plus \$0.030 per GB retrieved. Depending on the **share of the data read back each month**:

```python hide-code
GB = 10_000
rates = {"hot": (0.023, 0.0), "cold": (0.012, 0.010), "archive": (0.002, 0.030)}   # (storage $/GB-month, retrieval $/GB)
shares = [1.0, 0.5, 0.1, 0.01, 0.0]
rows = [{"share read per month": p, **{k: GB * s + GB * p * r for k, (s, r) in rates.items()}} for p in shares]
tab_storage = pd.DataFrame(rows)
for k in rates: tab_storage[k] = tab_storage[k].round(0)
print(tab_storage.to_string(index=False))
sh, rh = rates["hot"]; sa, ra = rates["archive"]; sc, rc = rates["cold"]
print(f"archive cheaper than hot as long as the share read is below {(sh - sa) / ra:.2f}; archive cheaper than cold below {(sc - sa) / (ra - rc):.2f}")
print(f"cold cheaper than hot as long as the share read is below {(sh - sc) / rc:.2f} (so even if everything is read every month)")
```
<!--output-->
```text
 share read per month   hot  cold  archive
                 1.00 230.0 220.0    320.0
                 0.50 230.0 170.0    170.0
                 0.10 230.0 130.0     50.0
                 0.01 230.0 121.0     23.0
                 0.00 230.0 120.0     20.0
archive cheaper than hot as long as the share read is below 0.70; archive cheaper than cold below 0.50
cold cheaper than hot as long as the share read is below 1.10 (so even if everything is read every month)
```

How to read it: for data that is **rarely** read (1% a month), the archive costs twenty-three dollars a month against two hundred and thirty in the hot tier, ten times less. But for data that is read **often** (all of it, every month), the archive becomes the most expensive. The best tier is therefore decided by the **access profile**, which is poorly known at the start: the good practice is to **measure** accesses, then to define automatic transition rules ("after 90 days without a read, move to cold"). Providers also often bill **minimum storage durations** per tier and early deletion fees, which you need to add to the calculation and which are **to be checked**.

### 6.2.3 Databases: relational, NoSQL, warehouse

There are three main families of managed databases, which Volume I introduced (Volume I, section 5.1 for the relational model, 5.5 for NoSQL):

- **Managed relational database** (PostgreSQL, MySQL or proprietary equivalents): the provider installs, backs up, updates and replicates. It is ideal for transactional applications (OLTP: many small reads and writes, transactions, integrity; Volume I, 5.4.4 and 5.4.6).
- **NoSQL database** (key-value, document, wide-column): a more flexible model, horizontal scalability, sometimes relaxed consistency. Choose it when the schema varies or the throughput is huge.
- **Data warehouse**: column storage, very good for analytical queries over billions of rows (OLAP: aggregates, joins, window functions; Volume I, chapter 5, section 5.3). It is often billed by the **amount of data read** per query, which makes the shape of the schema and the partitioning directly visible on the bill.

The classic advice is **not to use one to do the job of another**: a transactional database queried by heavy analyses slows the application down; a warehouse used as an application database responds too slowly to small writes.

### 6.2.4 Data and analytics: batches and streams

To process large volumes, providers offer services for **batch processing** (a job reads a lot of data, computes, writes; typically Spark, chapter 3, section 3.2) and for **stream processing** (events arrive continuously and are processed as they come; chapter 3, section 3.3). You will find **managed** versions of the open-source tools (Spark, Kafka, Airflow) and equivalent proprietary services. The tradeoff is the same as elsewhere: less administration, more dependence.

### 6.2.5 Machine learning platforms and notebooks

The large platforms offer hosted **notebook** environments, **training** services (which start powerful machines, possibly with graphics cards, for the duration of a training run), **experiment tracking**, a **model registry** and model **serving** (chapter 4, sections 4.2 and 4.5). They bring together in a single product what you would otherwise assemble yourself with the tools of chapter 4. Their appeal: the integration work is done, and resources (especially GPUs, which are scarce and expensive) are allocated on demand. Their risk: **lock-in** (the platform's own formats and interfaces) and the **hidden cost** of a notebook or an endpoint left running (6.3.2).

### 6.2.6 Identity and networking

Two areas cut across all the others, and the security of everything else depends on them:

- **Identity and access management** (*IAM*): who (a person, a program) has the right to do what on which resource. Every action in the cloud goes through this layer, and most incidents come from an access policy that is too broad (6.3.4).
- **Networking**: virtual private networks, subnets, firewall rules, load balancers, gateways. It decides what can be reached from the internet and what stays internal.

### 6.2.7 Equivalents between three major providers

The three main providers (Amazon Web Services, Microsoft Azure, Google Cloud) offer equivalent services under different names. The table below gives **examples of names**, with no ranking and no judgment: the content of a service, its price, its limits and even its name may change, and they differ in the details. **All the names are to be checked** in the current documentation.

| Family | AWS | Azure | Google Cloud |
|---|---|---|---|
| Virtual machine | EC2 | Virtual Machines | Compute Engine |
| Managed containers (Kubernetes) | EKS | AKS | GKE |
| Serverless containers | Fargate | Container Apps | Cloud Run |
| Functions | Lambda | Functions | Cloud Run functions |
| Object storage | S3 | Blob Storage | Cloud Storage |
| Disk (block) | EBS | Managed Disks | Persistent Disk |
| Managed relational database | RDS, Aurora | SQL Database, managed PostgreSQL/MySQL | Cloud SQL, AlloyDB |
| NoSQL database | DynamoDB | Cosmos DB | Firestore, Bigtable |
| Data warehouse | Redshift | Synapse / Fabric | BigQuery |
| Managed Spark | EMR | Databricks, Synapse | Dataproc |
| Event streaming | Kinesis, MSK | Event Hubs | Pub/Sub |
| Machine learning platform | SageMaker | Azure Machine Learning | Vertex AI |
| Identity and access | IAM | Entra ID, RBAC | Cloud IAM |
| Secrets management | Secrets Manager | Key Vault | Secret Manager |
| Audit log | CloudTrail | Activity Log | Cloud Audit Logs |

### 6.2.8 The tools of this volume, in their managed version

Each tool studied in this volume has a "managed" counterpart at the major providers. The match helps answer the question: *"do I install it myself, or do I rent the service?"*

| Tool of the volume | Installed yourself | Managed service (examples, **to be checked**) | What to weigh |
|---|---|---|---|
| **Spark** (3.2) | a cluster you administer | EMR, Dataproc, Databricks, Synapse | administration cost against price per cluster-hour |
| **Kafka** (3.3) | brokers you administer | MSK, Event Hubs (Kafka interface), managed Kafka services | operations that are hard to outsource, strong dependence |
| **Airflow / Prefect** (4.4) | server and workers | MWAA, Cloud Composer, managed orchestration services | no server to maintain against imposed versions |
| **MLflow** (4.5) | tracking server + database | built into the ML platforms (SageMaker, Azure ML, Databricks, Vertex AI) | open formats, but an interface specific to the platform |
| **FastAPI in a container** (4.2, 4.6) | virtual machine + Docker | Fargate, Container Apps, Cloud Run, managed application services | simplicity against fine control |
| **A SQL database** (Volume I, ch. 5) | PostgreSQL on a machine | RDS, SQL Database, Cloud SQL | backups and disaster recovery included |
| **Storage of Parquet files** (3.2) | disk or file server | S3, Blob Storage, Cloud Storage | egress costs, durability |

The rule of thumb, which comes back throughout this chapter: **rent what is hard to operate and does not set you apart** (databases, backups, networking); **keep what is standard and portable** (containers, SQL, Parquet) to limit dependence.

> ✅ **Key takeaways.**
> - Six families cover the catalog: **compute**, **storage**, **databases**, **analytics** (batches and streams), **machine learning platforms**, **identity and networking**.
> - The **faster** a unit of compute **starts**, the more closely it follows demand: this is what the comparison between autoscaling of virtual machines and of containers illustrates.
> - The best **storage tier** depends on the **access profile**, which must be measured; the tier with the cheapest gigabyte is not always the cheapest.
> - The three providers offer **equivalent** services under different names: the names are to be checked.
> - Rent what is hard to operate; keep portable what is standard.

> 📒 **Practice.** Workbook, chapter 6: applications 6.4 and 6.5 (autoscaling simulator, storage tiers), exercises 6.6 to 6.8.
