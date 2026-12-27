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
