## 10.3 Reading a web analytics tool without being fooled

In a real company, we almost never analyze a "raw" session file like the one in this chapter: we read **reports** produced by a web analytics tool, the most widespread of which is **Google Analytics**. This section does not run that tool and reproduces none of its screens. It explains **how to read its reports**, what makes them incomplete, and how to **reconcile** them with the order database, which remains the reference.

> ⚠️ **Not run here, and to be checked.** The names of reports, metrics, and menus in a commercial tool **change from one version to another** and with the language. The terms below are general **concepts**; for any precise name, exact definition, or metric calculation, **consult the documentation of the version you use**.

### 10.3.1 A tool's vocabulary, and what is really computed

A tool's report is only a **calculation on events**. The table matches the common concepts with what we have computed in this chapter, with the pitfall of each.

| Concept in a tool (not run here) | What it is | Equivalent in this chapter | Pitfall |
|-------------|-----------------|---------------|-----------------|
| **User** | a browser or device recognized by an identifier | not in the file (one session per row) | a user is not a person (two devices = two users) |
| **Session** | a group of events by one user, ended by inactivity | one row of `web_sessions.csv` | the exact definition (length of inactivity, midnight) differs from one tool to another; in Google Analytics 4, 30 minutes of inactivity by default, adjustable |
| **Event** | a measured action (page view, click, add to cart, purchase) | the columns `add_to_cart`, `checkout_started`, `ordered` | a badly placed event fires twice or never (10.3.5) |
| **Conversion** (key event) | an event we declare important | `ordered` | we count events, not necessarily actual orders |
| **Channel group** | default grouping of sources | the `source` column | the grouping rules are the tool's, not yours |
| **Source / medium / campaign** | the precise origin of a session | `source` (a single value) | without campaign parameters in the links, a good part falls into "direct" |
| **Conversion rate** | conversions ÷ (sessions or users) | `ordered / sessions` | the denominator changes the number (10.1.1) |
| **Bounce / engagement rate** | share of sessions "without interaction" or "engaged" | `page_views == 1` here | the definition has changed: in Google Analytics 4, a bounce is a session that is not "engaged" (no more than 10 seconds, no key event, fewer than two pages) |
| **Funnel** | steps of a path | section 10.1.3 | an open funnel and a closed one do not count the same way |
| **Attribution model** | rule for sharing the credit | section 10.2.5 | the models available and the window depend on the tool (10.2.5) |

The principle for reading a report: **never accept a number whose definition you do not know**. Before comparing two reports, two periods, or two tools, check that they count the same thing.

### 10.3.2 Incomplete data: consent and blockers

A web analytics tool sees only the visitors whose **browser runs its tracking code**. People who **refuse** tracking (consent requested by a banner, according to the rules of your country) and those who use a tracking **blocker** are **invisible**, or replaced by an **estimate**: some tools model the behavior of those who refuse from that of the visitors who accept (with Google Analytics, this depends on how the website has set up its consent banner: in the "basic" setup, nothing at all is sent for a visitor who refuses). This is not a detail: on some websites, it is a quarter of the traffic or more, and the proportion varies with the source, the device, and the audience.

To measure the effect, we **make up** a "tool view": we assume that the proportion of visitors measured depends on the source (from 55% for social media to 95% for email, whose audience is already made up of customers). **These rates are invented**; in real life, they are known only by comparing with the order database.

```python
view = O.tool_view(s)
cmp_src = pd.DataFrame({"actual_sessions": s.groupby("source").size(),
                        "seen_sessions": view.groupby("source").size(),
                        "actual_orders": s.groupby("source")["ordered"].sum(),
                        "seen_orders": view.groupby("source")["ordered"].sum()})
cmp_src["actual_share_%"] = (cmp_src["actual_orders"] / cmp_src["actual_orders"].sum() * 100).round(1)
cmp_src["seen_share_%"] = (cmp_src["seen_orders"] / cmp_src["seen_orders"].sum() * 100).round(1)
n_seen = int(view["ordered"].sum())
print(f"sessions seen: {len(view):,} ({len(view) / len(s) * 100:.1f}%) "
      f"| orders seen: {n_seen:,} ({n_seen / s['ordered'].sum() * 100:.1f}%)")
print(cmp_src[["actual_orders", "seen_orders", "actual_share_%", "seen_share_%"]].to_string())
```
<!--output-->
```text
sessions seen: 95,496 (75.2%) | orders seen: 4,821 (79.3%)
          actual_orders  seen_orders  actual_share_%  seen_share_%
source                                                            
direct             2467         2084            40.6          43.2
email               772          736            12.7          15.3
organic            1736         1321            28.6          27.4
paid                535          330             8.8           6.8
referral            239          158             3.9           3.3
social              329          192             5.4           4.0
```

The made-up tool sees **75.2%** of sessions and **79.3%** of orders: a quarter of the sessions and a fifth of the orders are missing, and above all they are missing **unevenly**. Email's share of orders goes from 12.7% to **15.3%**, that of paid advertising from 8.8% to **6.8%**, that of social media from 5.4% to **4.0%**. This imbalance distorts decisions: let us compute the ROAS of each source with the orders **seen** instead of the actual orders.

```python
spend_s = camp.groupby("source")["spend"].sum()
wv = view[view["order_id"].notna()].merge(m, on="order_id")
roas = pd.DataFrame({"actual_roas": w.groupby("source")["revenue"].sum() / spend_s,
                     "tool_roas": wv.groupby("source")["revenue"].sum() / spend_s}).dropna().round(2)
print(roas.loc[["email", "social", "paid"]].to_string())
```
<!--output-->
```text
        actual_roas  tool_roas
source                        
email          7.51       7.14
social         1.28       0.74
paid           1.04       0.65
```

The ROAS of paid advertising goes from **1.04** to **0.65** and that of social media from **1.28** to **0.74**, while that of email hardly moves (from 7.51 to 7.14). A tool that undercounts the "cold" sources more makes them look **even less profitable** than they are. Without reconciliation with the database, we would be wrong by more than **a third** on the paid channel.

> 💡 **Missing data are not missing at random.** Refusing to be tracked depends on the audience and the source: it is the same problem as the "not at random" missing values of Volume II (section 1.1.3). It cannot be fixed by multiplying by a single coefficient.

```python hide
assert len(view) == 95496 and round(len(view) / len(s) * 100, 1) == 75.2 and int(view["ordered"].sum()) == 4821 and round(view["ordered"].sum() / s["ordered"].sum() * 100, 1) == 79.3
assert [cmp_src.loc[k, "actual_share_%"] for k in ["email", "paid", "social"]] == [12.7, 8.8, 5.4] and [cmp_src.loc[k, "seen_share_%"] for k in ["email", "paid", "social"]] == [15.3, 6.8, 4.0]
assert roas.loc["paid", "actual_roas"] == 1.04 and roas.loc["paid", "tool_roas"] == 0.65 and roas.loc["social", "actual_roas"] == 1.28 and roas.loc["social", "tool_roas"] == 0.74 and roas.loc["email", "tool_roas"] == 7.14 and roas.loc["email", "actual_roas"] == 7.51
```

### 10.3.3 Sampling, privacy thresholds, and delays

Three other properties of these tools change how a report should be read. They are described here without being run; the exact names and thresholds are **to be checked** in the documentation.

**Sampling.** To answer a complex question quickly on a lot of data, a tool may compute its report on only **part** of the sessions and **extrapolate**. The result is an **estimate with its uncertainty**, not a count: a visibly sampled report (some tools show it with an icon or a note) cannot be compared with an exact count. Let us measure the effect on our data by keeping only 10% of the sessions.

```python
smp = s.sample(frac=0.10, random_state=1)
rows = []
for src, gg in smp.groupby("source"):
    k, n = int(gg["ordered"].sum()), len(gg)
    lo, hi = O.wilson(k, n)
    rows.append((src, n, round(k / n * 100, 2), round(lo * 100, 2), round(hi * 100, 2)))
print(pd.DataFrame(rows, columns=["source", "sample_sessions", "conversion_%", "ci_low_%",
                                  "ci_high_%"]).to_string(index=False))
```
<!--output-->
```text
  source  sample_sessions  conversion_%  ci_low_%  ci_high_%
  direct             3524          6.13      5.38       6.97
   email              877          9.58      7.80      11.71
 organic             4327          4.09      3.54       4.72
    paid             1751          3.08      2.37       4.00
referral              621          3.54      2.35       5.31
  social             1602          2.43      1.79       3.31
```

On 10% of the sessions, email conversion is estimated at 9.58% with an interval from **7.80% to 11.71%**, whereas the exact calculation gives 8.68%; social media conversion is estimated at 2.43% for a true value of 2.16%. The small sources suffer most: referral has only 621 sessions in the sample, and its interval goes from 2.35% to 5.31%. Conclusion: a sampled report **is enough for a general trend**, not for comparing two small sources.

**Privacy thresholds.** To protect people, a tool may **hide** rows whose count is too small (for example in demographic reports on a small number of users). A report with missing rows therefore does not add up: the sum of the visible rows may be lower than the total shown. This is the idea of small counts from Volume II (chapter 5, section 5.4.2).

**Processing delays.** A tool's data are not always final when we read them: the last few days may be **incomplete** and fill in later (Google Analytics 4 announces 24 to 48 hours of processing, and some data arrive later still). A report read in the morning often shows yesterday too low. Never compare "yesterday" with a complete average without waiting for the processing delay.

```python hide
smp2 = smp.groupby("source").agg(n=("ordered", "size"), k=("ordered", "sum"))
r_em = smp2.loc["email"]; lo_em, hi_em = O.wilson(r_em["k"], r_em["n"])
assert round(r_em["k"] / r_em["n"] * 100, 2) == 9.58 and round(lo_em * 100, 2) == 7.80 and round(hi_em * 100, 2) == 11.71
r_so = smp2.loc["social"]; assert round(r_so["k"] / r_so["n"] * 100, 2) == 2.43
r_rf = smp2.loc["referral"]; lo_rf, hi_rf = O.wilson(r_rf["k"], r_rf["n"]); assert int(r_rf["n"]) == 621 and round(lo_rf * 100, 2) == 2.35 and round(hi_rf * 100, 2) == 5.31
```

### 10.3.4 Reconciling the tool and the order database

The web analytics tool and the **order database** do not tell the same story, and the database is the authority on revenue. The analyst's job is to **understand the gap**, following the three-step method of Volume II (section 3.3.2): compare the **counts**, compare the **totals**, **explain** the difference.

**Step 1: the counts.** In 2025, the database contains **12,946 orders**, of which **6,078** for the `Website` channel, 5,442 for `Shop`, and 1,426 for `Social` (selling through social media, not to be confused with the website's traffic *source* `social`). A web analytics tool, installed on the **website**, can only see orders **placed on the website**: at best 47% of the year's orders.

![From the orders in the database to those seen by the web analytics tool. Sales in the shop and through social media do not go through it; among those of the website, part escapes tracking (made-up tool view).](figures/ch10-reconciliation.png)

```python hide
ord25 = orders[orders["order_date"] >= "2025-01-01"]
by_channel = ord25["channel"].value_counts()
steps_rec = [("Orders in the database, 2025", len(ord25), MUTED), ("of which Shop channel", int(by_channel["Shop"]), VIOLET), ("of which Social channel", int(by_channel["Social"]), ORANGE),
             ("of which Website channel", int(by_channel["Website"]), BLUE), ("seen by the tool (made-up view)", int(view["ordered"].sum()), AQUA)]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
for i, (name, v, col) in enumerate(steps_rec[::-1]):
    ax.barh(i, v, color=col, height=0.6)
    ax.text(v + 150, i, f"{v:,}", va="center", fontsize=8.5)
ax.set_yticks(range(len(steps_rec))); ax.set_yticklabels([e[0] for e in steps_rec[::-1]]); ax.set_xlim(0, 15500)
ax.xaxis.set_major_formatter("{x:,.0f}")
ax.set_xlabel("Orders in 2025"); ax.set_title("Who sees what?", loc="left")
save(fig, "ch10-reconciliation.png")
```
<!--output-->
```text
figure: ch10-reconciliation.png
```

**Step 2: the totals, month by month.** Within the scope of the website, we compare the number of orders **per month** between the database and the session file.

```python
db_site = ord25[ord25["channel"] == "Website"].groupby(ord25["order_date"].dt.month).size()
web = s.groupby(s["date"].dt.month)["ordered"].sum()
seen = view.groupby(view["date"].dt.month)["ordered"].sum()
rec = pd.DataFrame({"database": db_site, "web_sessions": web, "made_up_tool": seen})
rec["web_gap"] = rec["web_sessions"] - rec["database"]
rec["tool_coverage_%"] = (rec["made_up_tool"] / rec["database"] * 100).round(1)
print(rec.loc[[1, 6, 11, 12]].to_string())
print("total gap, web sessions - database:", int(rec["web_gap"].abs().sum()),
      "| yearly coverage of the made-up tool:",
      f"{rec['made_up_tool'].sum() / rec['database'].sum() * 100:.1f}%")
```
<!--output-->
```text
    database  web_sessions  made_up_tool  web_gap  tool_coverage_%
1        451           451           362        0             80.3
6        468           468           381        0             81.4
11       715           715           558        0             78.0
12       910           910           719        0             79.0
total gap, web sessions - database: 0 | yearly coverage of the made-up tool: 79.3%
```

The session file matches the database **exactly** (zero gap, because the simulated data link every order to a session). The made-up tool, for its part, covers **79.3%** of orders over the year, with a monthly coverage that stays close to that level. In a real situation, we read this coverage as an **indicator of tracking quality**: we compute it every month, and a **sudden drop** (for example after a change to the consent banner or an update of the website) is the sign of a technical problem, not of a fall in sales.

**Step 3: explain.** The possible causes of a coverage gap fall into a few families: the **scope** (sales outside the website), **consent and blockers**, **implementation errors** (code missing from a page), **duplicate events** (next section), and processing **delays**. We test them one by one, as we did for the register and the website in Volume II.

```python hide
assert len(ord25) == 12946 and [int(by_channel[k]) for k in ["Website", "Shop", "Social"]] == [6078, 5442, 1426] and round(6078 / 12946 * 100) == 47
assert int(rec["web_gap"].abs().sum()) == 0 and round(rec["made_up_tool"].sum() / rec["database"].sum() * 100, 1) == 79.3
```

### 10.3.5 The reliability of events: a purchase counted twice

Tools count **events** triggered by code placed in the pages. If this code is badly placed, it fires **twice** (for example when the visitor reloads the confirmation page) or **never** (a page without the code, a loading error, a browser that blocks it). In both cases, the number of conversions moves away from the number of orders.

Let us make up the first case: for 3% of orders, the "purchase" event is sent twice.

```python
ev = O.duplicate_events(s)
print(f"purchase events received: {len(ev):,} | distinct orders: {ev['order_id'].nunique():,} "
      f"| surplus: {(len(ev) / ev['order_id'].nunique() - 1) * 100:.1f}%")
deduplicated = ev.drop_duplicates("order_id")
print(f"after removing duplicates on the order identifier: {len(deduplicated):,}")
```
<!--output-->
```text
purchase events received: 6,262 | distinct orders: 6,078 | surplus: 3.0%
after removing duplicates on the order identifier: 6,078
```

The tool would record **6,262** purchases for **6,078** actual orders, a surplus of **3.0%**: the tool's revenue would be inflated by about as much. The remedy is to **give each purchase a unique identifier** (the order number) and to **remove duplicates**: it is the equivalent, for an event, of the unique key of Volume II (section 2.2.2). Google Analytics 4, for example, provides a parameter for this, `transaction_id`, which its documentation asks you to send with every purchase precisely to avoid duplicates (*not run here*). A tool's revenue that is systematically higher than the database's is a classic sign of duplicates (or of a tax, shipping fees, or canceled orders counted on one side only); revenue that is lower suggests missing events.

```python hide
assert len(ev) == 6262 and ev["order_id"].nunique() == 6078 and round((len(ev) / 6078 - 1) * 100, 1) == 3.0 and len(deduplicated) == 6078
```

### 10.3.6 A checklist before believing a report

Before making a decision based on a web analytics report, ask these questions:

1. **What is the definition** of each metric (session, conversion, rate), for **this version** of the tool?
2. **Is the report sampled?** Are small rows hidden?
3. **Are the data complete** for the period (processing delay)?
4. **What share of the traffic is invisible** (consent, blockers), and **is it the same for every source**?
5. **Are conversions free of duplicates** and aligned with the order database?
6. **Does the scope** match the question (sales in the shop, sales by phone, marketplace)?
7. **Is a comparison** made over the **same period** and with the **same settings**?
8. **Could a test** say whether the spend **caused** the orders (10.2.6)?

> ✅ **Key takeaways.**
> - A tool's report is a **calculation on events**: demand its **definition** before reading it.
> - A tool's data are **incomplete** (consent, blockers, delays), and **unevenly** so depending on the source: this can reverse a budget decision.
> - The **order database** remains the reference: **reconcile** every month (counts, totals, explanation) and track the tool's **coverage**.
> - **Events** can be counted twice or never: **remove duplicates** on the order identifier.
> - The menus and names of a commercial tool change: **check the documentation** of your version.

> 📒 **Practice.** Workbook, chapter 10: application 10.5, exercises 10.9 and 10.10.
