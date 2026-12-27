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

```python hide
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2

style.setup()
pd.set_option("display.width", 200)

# --- INVENTED prices and parameters, for illustration (never real prices) ---------------------
P = dict(
    server_price=6000.0, years=4, running_year=1200.0,   # purchase of a server, depreciation period, yearly running costs (energy, maintenance)
    vm_od=0.40, vm_res=0.25, vm_spot=0.12,               # $ per hour: on demand, reserved for 1 year (billed for the whole month), spot
    unit_site=0.030, unit_od=0.050,                      # $ per "unit of compute" and per hour: on premises, cloud on demand
    hours_month=730,
)
print("parameters defined")
```
<!--output-->
```text
parameters defined
```
