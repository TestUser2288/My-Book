# Chapter 6: ➕ Cloud Platforms

> "The cloud is not someone else's computer. It is a contract: you buy flexibility, and you pay for it in dependence, vigilance and invoices."

> 🧭 **Optional chapter.** This chapter is entirely optional. Chapters 1 to 5 can be read and understood without it. It is for those who will have to **choose, size or pay for** infrastructure: it answers the question "where do we run all this?".

So far, this volume has dealt with **what we build**: neural networks, language models, distributed jobs, prediction services, data pipelines. It remains to be seen **on which machine, with whom, at what price and with what risks** all of this runs. For most teams today, the answer is: in the **cloud**, that is, on computing resources rented from a provider, on demand, over the internet.

## What this chapter does, and does not do

> ⚠️ **Honesty first.** The author had access to **no account** with any cloud provider while writing this chapter. There are therefore **no screenshots, no console walkthroughs and no real prices** in these pages. The prices, latencies and availability levels used here are **invented, for illustration**: they serve to understand **mechanisms** (why a reservation can cost less, why getting data out is expensive, why redundancy is not enough), not to budget a project. Prices and service names change often: everything given here as an example is **to be checked** with the provider before any decision.

What the chapter does bring is the **method**: knowing how to set up the calculation, seeing which assumptions weigh the most, spotting the classic pitfalls. All the figures in this chapter come from **small models written in Python** (the code is hidden in the book, but it is run at every check; part of it is taken up again, step by step, in the workbook). You will be able to redo them with **your** prices.

## The path through this chapter

- **6.1 What the cloud changes**: from capital to consumption, elasticity, the service levels (IaaS, PaaS, FaaS, SaaS), regions and availability zones (with the arithmetic of availability), shared responsibility, lock-in and data "gravity".
- **6.2 The main families of services**: compute (machines, containers, serverless), storage, databases, analytics, machine learning platforms, identity and networking; a table of equivalents between three major providers, and the match with the tools of this volume.
- **6.3 Costs, security and choice**: purchase options and break-even points, good practices for keeping costs under control (FinOps), the trap of egress fees, security (least privilege, encryption, secrets), compliance, choosing between cloud, on premises, hybrid and multicloud, and preparing your exit.
- **Chapter summary.**

> 📒 **Practice.** Workbook, chapter 6: eight applications (cost calculators, availability, autoscaling, storage, purchase options, audit of an access policy, decision grid) and twelve exercises with solutions.

## How to read this chapter

The pages that follow contain little visible code: a numerical model is presented through its **assumptions** and its **result**, as a table or a figure. The question to ask in front of every table is always the same: *which assumption, if I change it, overturns the conclusion?* It is the most useful skill to have when facing a cloud quote.

Amounts are in dollars, for the fictional shop that runs through the book, and they are **all invented**. The parameters of the model are gathered below (they are defined once, in a hidden block, and reused throughout the chapter).


## 6.1 What the cloud changes

A public cloud provider runs huge data centers and rents out pieces of them by the minute, with or without a commitment, to thousands of customers. The change is less technical than economic and organizational: we move from a world where we **buy** capacity (and size it for the worst day of the year) to a world where we **rent** capacity (and size it, in principle, for each moment). This section lays out the six ideas that structure everything else.

### 6.1.1 From capital to consumption

Before the cloud, starting a service meant buying a server. That is **capital expenditure** (*capex*): you pay everything up front, you depreciate it over several years, and the machine costs the same whether it is used a lot or not at all. The cloud turns this into **operating expenditure** (*opex*): you pay for what you consume, as you go.

Here is an example with **invented** prices (see the introduction). A server costs \$6,000 to buy, is depreciated over 4 years and costs \$1,200 a year in energy and maintenance. Over 4 years, that makes 6,000 + 4 × 1,200 = \$10,800 for 4 × 8,760 = 35,040 available hours, that is

$$c_{\text{site}}=\frac{10{,}800}{35{,}040}\approx 0.308\ \text{dollars per available hour.}$$

An equivalent machine rented in the cloud on demand costs, say, \$0.40 **per hour used**. Which one is cheaper? It depends on a single thing: the **utilization rate** $u$ of the machine (the share of hours when it is really used). On premises, each *useful* hour costs $c_{\text{site}}/u$; in the cloud, it always costs \$0.40. The cloud is cheaper as long as

$$\frac{c_{\text{site}}}{u} > 0.40 \iff u < \frac{c_{\text{site}}}{0.40}\approx 0.77.$$

In other words: **a machine used more than 77% of the time is cheaper to own; below that, it is cheaper to rent**.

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


What do we read? Per unit of compute, on premises is **cheaper** (\$0.030 against \$0.050), and yet the elastic service costs only **about half** (52%) as much as the service sized for the peak. The reason is the shape of the demand: the peak is 3.7 times the mean. Capacity bought for the peak sits, on average, three quarters unused (the mean load is only 27% of the peak), which pushes the real cost of each unit *used* above \$0.11 on premises. Sizing for the 95th percentile costs a little less than the elastic option (\$25,229 against \$29,168), but **5% of the hours are underserved**, and the last line of the result above shows where they fall: **all of them** in December, the period that matters most to a shop.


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

```text
                                                        availability  downtime (min/year)
A. one instance of each                                     99.8900%                578.0
B. app and database doubled (2 zones), perfect failover     99.9900%                 52.8
C. same, failover succeeds 99% of the time                  99.9880%                 63.3
D. like B, balancer doubled too                             99.9999%                  0.3
E. like C, balancer doubled too                             99.9980%                 10.8
```

There are three lessons, all in this table. (1) **Redundancy pays off enormously** when it is put in the right place: going from A to D divides downtime by more than 2,000. (2) **A chain is only as strong as its weakest link**: in B, doubling the application and the database only brings downtime down to about 53 minutes a year, because the balancer, still a single copy, accounts for almost all of it. (3) **Imperfect failover eats into the gains**: in C, the mere fact that failover fails 1 time in 100 pushes downtime from 53 back up to 63 minutes; and in E, compared with D, it goes from less than a minute to about 11 minutes.


![Yearly downtime (in minutes, log scale) of five architectures for the same service. Doubling the application and the database (B) leaves a single balancer that dominates; doubling the balancer too (D, E) makes the downtime plunge.](figures/ch06-availability.png)

> ⚠️ **Pitfall: independence.** These formulas assume that failures are **independent**. Two availability zones in the same region largely are (separate power, cooling and network), but not completely: a configuration error, a faulty update or an outage of the provider's management service hits both. This is why very high levels of availability also require different **regions**, and regular failover drills.

> 💡 **An advertised availability is not a guarantee of service.** Providers' "service level agreements" (*SLAs*) generally specify what is **refunded** in case of an outage (a credit equal to a fraction of the bill), not what the outage costs your business. Read the conditions, which vary from one service to another and are **to be checked**.

### 6.1.5 The shared responsibility model

"My provider is responsible for security" is one of the most dangerous sentences in the vocabulary of the cloud. The provider secures **the cloud** (the buildings, the hardware, the virtualization). **You** secure **what you put in the cloud**: your data, your identities, your configurations. The boundary moves with the service level:


![How responsibilities are shared at each service level: data and identities always remain the customer's job; the closer you get to finished software, the more of the lower layers the provider takes on.](figures/ch06-responsibility.png)

Two rows never change: **data**, and **identities and access**. This is why the most frequent security incidents in the cloud do not come from a flaw on the provider's side, but from a customer's configuration (a storage space left open to everyone, an access key published by mistake: section 6.3.4).

### 6.1.6 Lock-in and data gravity

Two forces make it hard to leave. The first is **lock-in**: the more you use services specific to one provider (a proprietary database, an orchestration format, features that exist nowhere else), the more it costs to migrate, because you have to rewrite. Using standard building blocks (containers, SQL, open formats such as Parquet) reduces this cost without eliminating it.

The second is **data gravity**: data attracts compute. Moving a large volume is slow, and it is billed. How long does it take to transfer data? Just divide the volume by the effective throughput, which we take as 70% of the nominal throughput.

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

```text
break-even point of the reservation: 456.2 h per month, that is 62.5% of the time
effective spot price with 15% of the work redone: $0.138 per useful hour (against 0.40 on demand)
```

How to read it: a machine used **more than 62.5% of the time** (five eighths) is worth reserving; below that, the reservation loses money. **Spot**, even counting 15% of the work redone after interruptions, remains far cheaper than on demand, provided that the job can stand being interrupted (training with regular checkpoints, batch processing).

In practice, we **combine** the options: a permanent base that is reserved, and peaks on demand or on spot. Here is an example: a load of **10 machines running permanently**, plus **20 extra machines for 146 hours a month** (20% of the time).

```text
                        strategy  monthly cost ($) gap with "all on demand"
                   all on demand              4088                      +0%
all reserved, sized for the peak              5475                     +34%
 reserved base + peaks on demand              2993                     -27%
   reserved base + peaks on spot              2228                     -45%
```

The mixed strategy beats both extremes: **reserve the base, rent the peak**. Reserving at the level of the peak costs more than reserving nothing, because twenty machines are paid for all year long and used only a fifth of the time.

**Serverless or a rented machine?** A function billed per request (invented all-inclusive price: \$1.87 per million requests) is unbeatable when traffic is low or irregular; a machine at \$0.10 an hour costs \$73 a month whether there are requests or not.

```text
rented machine: $73 per month; function: $1.87 per million requests
threshold: 39.0 million requests per month, or about 15 requests per second on average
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

```text
 egress (TB/month)  compute ($)  egress ($) egress share of the bill
                 1        160.0        80.0                      33%
                 5        160.0       400.0                      71%
                20        160.0      1600.0                      91%
                50        160.0      4000.0                      96%
```

At 20 TB a month, the egress bill is **ten times** the compute bill. It also comes in at a critical moment: to **leave** the provider, you have to take **all** the data out once, which is priced with the same formula: with 200 TB stored, the one-time egress cost is 200,000 GB × \$0.08 = **\$16,000**, on top of the days of transfer (section 6.1.4) and the migration work.

Four levers reduce the bill, and they can be combined. Here are the first two:

```text
                                                lever  egress ($/month)
                                       starting point              1600
compression (÷ 3, for example Parquet instead of CSV)               533
   edge cache (70% of requests served without egress)               480
                                        both together               160
```

The other two levers cannot be simulated in one line but are just as effective: **keep the compute in the same region as the data** (internal traffic is free, or nearly so), and **negotiate** or choose a provider with reduced egress rates (some offer them), an option to be checked.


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

```json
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

```json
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

```python
ACCESS_KEY = "FAKE-KEY-ABC123"            # DANGER: will be published with the repository
```

The fix takes one line (reading from the environment, which is filled by the secrets manager):

```python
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


## Chapter 6 summary

You can now:

- **explain** what the cloud changes: a shift from **capital** to **consumption**, an **elasticity** that makes you pay for real demand rather than for the peak (with the invented prices of this chapter, the elastic service costs about half as much as the service sized for the peak), and a **break-even point** (77% utilization) beyond which the purchased server becomes cheaper again;
- **place** a service on the **IaaS, PaaS, FaaS, SaaS** scale and say, for each level, what remains **your job** (always the data and the access rights);
- **reason** about regions and availability zones, and **compute** the availability of an architecture: a single link caps the whole, and redundancy only helps if the failover works;
- **survey** the six families of services (compute, storage, databases, analytics, machine learning, identity and networking), **find** the equivalents at three major providers and **connect** each tool of the volume to its managed counterpart;
- **choose** a purchase option by means of a **threshold** (reservation from 62.5% usage, function or machine around 39 million requests a month), and combine: **reserve the base, rent the peak**;
- **keep a bill under control** (tags, budgets, idle resources, rightsizing, scheduling) and **not forget egress fees**, which can amount to ten times the compute;
- **secure** a configuration through least privilege, encryption, secrets kept out of the code and audit logs, and **ask the right questions** about compliance and data residency;
- **decide** between cloud, on premises, hybrid and multicloud with a list of criteria, and **prepare your exit** from the start.

The thread of the chapter fits in one sentence: **the cloud trades investment for dependence and vigilance**, and the right decision is read in the **assumptions** of a calculation more than in its result. Every threshold in the chapter moves as soon as the usage profile, the price or the volume of data changes: the skill to keep is to **redo the calculation with your own figures**.

> ⚠️ **A reminder, in all honesty.** The prices, latencies and service names in this chapter are **invented or to be checked**, and nothing was done on a real account. Take the mechanisms as established, and the figures as examples.

This chapter was **optional**: the rest of the volume does not assume it. It does, however, shed light on the volume's **final project** (deploying a model with a pipeline and monitoring), where you will have to decide **where** the service runs, **how much** it costs and **how** to protect it. Chapter 7, for its part, offers **demo applications** that let other people try out a model for themselves.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.8 (capex or opex, sizing and elasticity, availability of an architecture, autoscaling simulator, storage tiers, audit of an access policy, comparison of purchase options, decision grid) and exercises 6.1 to 6.12, all with solutions.
