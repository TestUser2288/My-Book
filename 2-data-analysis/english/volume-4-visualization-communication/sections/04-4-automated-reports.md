## 4.4 ➕ Going further: automated recurring reports

Every Monday, the owner wants the same numbers for the past week. Calculating them by hand takes an hour, invites copying mistakes, and nobody feels like doing it on the forty-seventh Monday. This section shows how to **have a program produce the report**, while watching out for two dangers: an automatic report that **sends out errors without warning**, and generated text that **describes chance as if it were an event**.

### 4.4.1 When to automate, and when not to

Automating costs time (writing, testing, maintaining) and pays off only if certain conditions are met.

| Condition | Why |
|---|---|
| The report is **recurring** (weekly, monthly) | the gain repeats, the cost is paid once |
| The **definitions are stable** and written down | a program does not understand that we have changed our minds |
| The **format is stable** | we do not spend our time patching the program |
| The **data arrive clean** (Volume II) | a program quickly passes on the errors of a dirty source |
| **Someone is responsible** for it | a program without an owner breaks in silence |

If one of them is missing, start with a notebook that you rerun by hand: it is already a reproducible report (section 4.2.7). Automation comes when the notebook no longer changes.

> ⚠️ **Pitfall: automating an analysis you do not yet understand.** An automated report freezes choices of method. If those choices are not settled, you automate mistakes, and you give them the authority of the machine as a bonus.

### 4.4.2 The weekly report

Our weekly report fits on one page: the five indicators the owner follows (revenue, orders, average order value, margin, on-time deliveries), each compared with the **previous week** and with the **same week last year**, a one-sentence summary, and the ordinary variation at the bottom of the page. The shop's weeks run from Monday to Sunday. The whole chain is in one function: load the data, calculate, write.

```python
md, k, noise = O.report_md(d, "2025-11-10")
lines = [l for l in md.splitlines() if l.strip()]
print("\n".join(lines))
```
<!--output-->
```text
# Weekly report: Monday, November 10, 2025, to Sunday, November 16, 2025
**In one sentence.** Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
| Indicator | This week | Previous week | Same week last year |
|---|---:|---:|---:|
| Revenue ($) | 31,312 | 30,240 | 27,320 |
| Orders | 332 | 312 | 286 |
| Average order value ($) | 94.3 | 96.9 | 95.5 |
| Gross margin before tax ($) | 10,216 | 9,815 | 8,583 |
| On-time deliveries (%) | 77.7 | 77.6 | 80.9 |
**Reading the result.** Week-over-week revenue: no unusual change from the previous week (+3.5%, within the ordinary variation of ±20%).
*Ordinary variation = 1.5 times the standard deviation of the last 26 changes: ±20% from week to week, ±21% from year to year.*
```

```python hide
if os.environ.get("REGENERATE_SCREENSHOTS") == "1" or not os.path.exists("figures/ch04-weekly-report.png"):
    from tools_capture import capture
    capture(O.report_html(md), "figures/ch04-weekly-report.png", width=820, height=500, html=True)
```

We can turn it into a document that anyone can read: here, the Markdown is converted into an HTML page (with the free tool pandoc) and opened in a browser.

![The weekly report for the week of November 10, 2025, produced by the program: one sentence, a table of five indicators, and the ordinary variation at the bottom of the page. Real screenshot of an HTML page generated locally.](figures/ch04-weekly-report.png)

The conversion takes one command, which can also be launched from a program.

```bash noexec
pandoc report.md --from gfm --to html --standalone --output report.html
```

### 4.4.3 Text that knows when to keep quiet

The delicate part of an automatic report is the **sentence**: "revenue is up 3.5%". A naive program writes it every week, for any change at all, and readers learn to stop reading: what they are told changes every week without ever meaning anything.

Recall the principle (Volume III, chapter 6): a change is a signal only if it **goes beyond the ordinary variation**. Our generator applies a simple rule: it comments on a change only if it exceeds **one and a half times** the standard deviation of past changes (the last 26 weeks); otherwise, the sentence says "no unusual change" and gives the number in parentheses. It does not say "stable": +14.6% is not nothing, it is only too little to stand out from the usual ups and downs. Let us compare the two generators over the 51 complete weeks of 2025.

```python
res = []
for monday in pd.date_range("2025-01-06", "2025-12-22", freq="7D"):
    s = O.week_kpis(d, monday)
    v = s["cur"]["revenue"] / s["year"]["revenue"] - 1
    res.append((monday.date(), v, abs(v) >= 1.5 * O.weekly_noise(d, monday, yearly=True)))
r = pd.DataFrame(res, columns=["monday", "change", "commented"])
print("weeks:", len(r), "| commented on by the naive generator:", len(r),
      "| by the cautious generator:", int(r["commented"].sum()))
print(f"median yearly change: {r['change'].median() * 100:+.1f}% | "
      f"range: {O.fmt(r['change'].min() * 100, 0, True)}% to {O.fmt(r['change'].max() * 100, 0, True)}%")
```
<!--output-->
```text
weeks: 51 | commented on by the naive generator: 51 | by the cautious generator: 10
median yearly change: +12.0% | range: −14% to +44%
```

Over 51 weeks, the naive generator would have issued 51 comments, the cautious one **ten**. Here are its two sentences, for an ordinary week and then for a week worth examining.

```python
for monday in ("2025-11-10", "2025-12-01"):
    sentence = O.report_md(d, monday)[0].splitlines()[2]
    print(monday + ":", sentence.replace("**In one sentence.** ", ""))
```
<!--output-->
```text
2025-11-10: Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
2025-12-01: Revenue of $46,088: up 29.3% from the same week last year (beyond the ordinary variation of ±20%).
```

Two remarks on these results, which show the limits of a text generator.

1. **The ten weeks flagged are all up**, while the median yearly change over the 51 weeks is +12%: the shop grows from one year to the next, so the baseline "same week last year" is on average lower. A finer version would remove this overall growth (exercise 4.11). Even so, the report now says **few things, and mostly the right ones**.
2. **The text says what happened, never why.** The week of December 1 is flagged (+29%), but the program cannot explain it. A reader will think of the late-November promotion; yet last year too, it ended on November 30, just before the week used as the baseline: so that is not the reason. The explanation is left to the reader or to the analyst, who can add a two-line comment. A good setup therefore combines **automatic numbers and a human word when something is flagged**.

> 💡 **Intuition.** An automatic report that comments on everything is a report people stop reading. A report that **keeps quiet** when there is nothing to say makes every sentence count.

The text here covers only revenue, but the table shows something else: in the week of December 1, on-time deliveries fall to 46%, versus 78% the week before. An attentive reader gets worried. The "Same week last year" column is reassuring: last year, it was 40%. The table **gives the context** that the text leaves out, which is why it matters to keep the comparison with the previous year next to each indicator.

```python hide
k1 = O.week_kpis(d, "2025-12-01")
assert [round(k1[w]["on_time"] * 100) for w in ("cur", "prev", "year")] == [46, 78, 40]
```

### 4.4.4 Checks before sending

A manual report has a safeguard: the person who prepares it sees when something is off ("hold on, Tuesday is missing"). An automatic report has **none**, except those we give it. Before sending, the program checks that the data are complete, fresh, and consistent; at the slightest doubt, it **does not send**, and it raises the alarm.

```python
for name, ok in O.checks_before_sending(d, "2025-11-10").items():
    print("OK    " if ok else "FAILED", name)
```
<!--output-->
```text
OK     seven days present
OK     latest date in the data covers the week
OK     daily file revenue = order lines revenue (within $1)
OK     daily file orders = distinct orders
OK     no missing value in the week
```

Let us put these checks to the test by damaging the data: a day missing from the daily file, then a file that stops too early.

```python
def send(d, monday):
    failures = [name for name, ok in O.checks_before_sending(d, monday).items() if not ok]
    if failures:
        raise RuntimeError("report NOT sent, failed checks: " + "; ".join(failures))
    return "report sent"

j = d["days"]
cases = {"intact data": d,
         "one missing day": {**d, "days": j[j["date"] != "2025-11-12"]},
         "file stopped on November 14": {**d, "days": j[j["date"] <= "2025-11-14"]}}
for name, dd in cases.items():
    try:
        print(name, "→", send(dd, "2025-11-10"))
    except RuntimeError as e:
        print(name, "→", e)
```
<!--output-->
```text
intact data → report sent
one missing day → report NOT sent, failed checks: seven days present; daily file revenue = order lines revenue (within $1); daily file orders = distinct orders
file stopped on November 14 → report NOT sent, failed checks: seven days present; latest date in the data covers the week; daily file revenue = order lines revenue (within $1); daily file orders = distinct orders
```

With the damaged data, the program refuses to send and says why. A single missing day makes three checks fail at once: it is the **accumulation** of different checks (completeness, freshness, matching totals) that makes the error hard to miss.

> 🧭 **In practice: some useful checks.** All seven days of the week are present; the latest date in the data covers the week; the totals of two sources match (revenue in the daily file and in the order lines); there are no missing values; no number changes by more than a factor of ten (probably a unit error). The same ideas are developed in Volume II, chapter 3.

### 4.4.5 Parameterized notebooks

A simple way to automate is to write a **notebook** whose first cell contains the parameters (here, the Monday of the week), then to run it for each value. Specialized tools (papermill, Quarto) do this; the mechanics are in any case available through the libraries `nbformat` and `nbclient`, which we use here on a notebook built on the fly.

```python
import nbformat, nbclient
def run(start):
    nb = nbformat.v4.new_notebook()
    code = ("import sys, os; sys.path.insert(0, 'build'); import tools_ch04 as O\n"
            "d = O.load(os.environ['DATA'])\n"
            "print(O.report_md(d, start)[0].splitlines()[2])")
    nb.cells = [nbformat.v4.new_code_cell(f'start = "{start}"'), nbformat.v4.new_code_cell(code)]
    nbclient.NotebookClient(nb, timeout=120, resources={"metadata": {"path": "."}}).execute()
    return nb.cells[1].outputs[0].text.strip().replace("**In one sentence.** ", "")
for monday in ("2025-11-10", "2025-12-01"):
    print(monday + ":", run(monday))
```
<!--output-->
```text
2025-11-10: Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
2025-12-01: Revenue of $46,088: up 29.3% from the same week last year (beyond the ordinary variation of ±20%).
```

The notebook produces the same text as the direct function: that is the point. Its advantage is that it **keeps the outputs** (figures, tables) and can be turned into an HTML page or a PDF; its drawback is that it is harder to test than a function. In practice, we choose **a tested function** for the calculation, and a notebook (or a template) for the formatting.

### 4.4.6 Scheduling the run

A program that must run every Monday at seven o'clock is not launched by a person. On Linux, this is the job of **cron** (or of a systemd timer); there are equivalents on Windows (Task Scheduler) and in data tools (the schedulers of business intelligence platforms, the scheduled jobs of a code repository). The principle is the same: one line that says **when** and **what**.

```bash noexec
# crontab -e: every Monday at 7:00 a.m., produce the report and keep a record of the run
0 7 * * 1  cd /srv/reports && ./make_report.sh >> run.log 2>&1
```

The script itself must behave properly: stop at the first error, never send a report if a check fails, and **say so** when it fails.

```bash noexec
#!/usr/bin/env bash
set -euo pipefail                         # stop at the first error
# the Monday of the last complete week, whatever day we rerun the script
monday=$(date -d "last sunday - 6 days" +%F)
python make_report.py --monday "$monday" --output "reports/$monday.html"
python send.py "reports/$monday.html"     # reached only if the checks passed
echo "$(date -Is) report $monday sent"
```

That leaves the opposite problem: a program that **crashes in silence** is worse than a program that does not exist, because nobody knows they should look at it. Two safeguards.

1. **Warn on failure**: the scheduler or the script sends a message to the person in charge when it ends badly.
2. **Warn on silence**: a "heartbeat check" verifies every Monday that the report did arrive; its absence is itself an alert.

Here is what to expect over the life of such a report.

| What can go wrong | Safeguard |
|---|---|
| The data arrive late | freshness check, retry later, alert |
| A source changes format | checks on columns and totals (Volume II) |
| The definition of an indicator changes | versioned KPI sheet; the program reads the sheet |
| Sending fails | log, alert to the person in charge |
| The generated text becomes absurd | cautious rules (4.4.3), quarterly review |
| The person in charge leaves | documentation, named owner, shared repository |
| Nobody reads it anymore | a question to the owner: "is this report still useful to you?" |

### 4.4.7 What an automatic report does not replace

An automatic report gives **the week's numbers**; it gives neither the decision nor the analysis of a new problem. Three habits keep it from becoming a blind routine.

1. **A field for a human comment**, optional, filled in when a change is flagged: "week of December 1: the late-November promotion explains nothing (same dates last year); cause under review".
2. **A quarterly review**: are the indicators still the right ones, the thresholds still fair, the layout still clear?
3. **A way to say "stop"**: any reader must be able to ask for a report to end, change, or be extended.

> ✅ **Key takeaways.** Automating a report means **writing its rules once and for all**: which numbers, which comparison, which threshold for commenting, which checks before sending. The rules are the real deliverable; the run is only a repetition.

> 📒 **Practice.** Workbook, chapter 4: application 4.6, exercises 4.11 and 4.12.
