## 5.4 Writing Reports with a Language Model

Writing the Monday comment is the task where a language model saves the most time, and where a mistake costs the most: a wrong number in a well-turned sentence ends up in the minutes of a board meeting. This section applies to writing the logic of section 5.2: **give the model the numbers, check every number in the text**, and keep a human review.

```python hide
facts = O.monthly_facts(con)
```

### 5.4.1 Give calculated numbers, not data

The rule is the same as in 5.1.2, and it matters even more here: **the model does not calculate, it writes**. You first calculate, with a query you control, the few numbers of the comment; you hand them over in a structured form.

```python
print(json.dumps(facts, ensure_ascii=False, indent=1))
```
<!--output-->
```text
{
 "month": "December 2025",
 "revenue": 183845,
 "orders": 1853,
 "average_order_value": 99.2,
 "revenue_vs_previous_month_pct": 27.8,
 "revenue_vs_previous_year_pct": 16.9,
 "orders_vs_previous_year_pct": 9.6,
 "top_category": "Décor",
 "top_category_share_pct": 33.1,
 "late_deliveries_pct": 54.0
}
```

Working this way has three advantages. The **calculations** stay in the database, checked (Chapters 1 and 2). The **cost** is tiny: a hundred tokens or so instead of millions. And **confidentiality** is preserved: no customer appears in these ten values. Add a prompt that says what is forbidden.

```python
TEMPLATE = """Write a three-sentence comment on the month for the owner.
Rules: use ONLY the numbers below, without calculating others; write the unit of each number;
do not put forward any cause; say "up" or "down" according to the sign of each change.
Numbers: {facts}"""
print(TEMPLATE.format(facts="{...}"))
```
<!--output-->
```text
Write a three-sentence comment on the month for the owner.
Rules: use ONLY the numbers below, without calculating others; write the unit of each number;
do not put forward any cause; say "up" or "down" according to the sign of each change.
Numbers: {...}
```

The rule about causes ("do not put forward any cause") is the most important one, and the one most often broken: a model is happy to **explain** ("thanks to the advertising campaign"), because the texts it imitates explain. Yet none of the ten values says why sales went up.

### 5.4.2 What you get

Here is what the small local model wrote from these ten values, with a shorter version of this prompt (recorded output).

```python
print(outputs["comment"]["text"][:420])
```
<!--output-->
```text
The owner of the company has been in business for 10 years.

What is the month of the owner's business?
```

It writes two grammatical sentences that have nothing to do with the month: a number that appears nowhere in the facts ("10 years"), then a question. This is unusable, and no surprise: a model with 135 million parameters is not made for this. For the rest of the section, we therefore wrote **four illustrative texts**, of the kind a capable model could produce. One is faithful (A), two contain mistakes of different kinds (B and C), and the last one (D) is subtle. They are not the output of any product.

```python hide
TEXTS = {
 "A": "In December 2025, revenue reached $184 thousand, up 27.8% from November and up 16.9% from December 2024. Orders increased by 9.6% year over year (1,853 orders), with an average order value of $99.2. The Décor category accounted for 33.1% of revenue; on the other hand, 54.0% of deliveries were late.",
 "B": "December 2025 was an excellent month: revenue reached $1.8 million, up 27.8% from November, thanks to the advertising campaign. Orders fell by 9.6% year over year (1,853 orders), but the average order value climbed to $109. The Décor category made up 33.1% of sales, and 4 deliveries out of 10 were late.",
 "C": "In December 2025, revenue reached $184 thousand, or $27.8 thousand more than in November. The number of orders rose by 9.6% from December 2024. The Décor category accounted for 33% of revenue.",
 "D": "December 2025 was a good month: revenue grew by 9.6% year over year and reached $184 thousand.",
}
```

```python
import textwrap
for k in "AB":
    print(textwrap.fill(f"{k}: {TEXTS[k]}", 95), "\n")
```
<!--output-->
```text
A: In December 2025, revenue reached $184 thousand, up 27.8% from November and up 16.9% from
December 2024. Orders increased by 9.6% year over year (1,853 orders), with an average order
value of $99.2. The Décor category accounted for 33.1% of revenue; on the other hand, 54.0% of
deliveries were late. 

B: December 2025 was an excellent month: revenue reached $1.8 million, up 27.8% from November,
thanks to the advertising campaign. Orders fell by 9.6% year over year (1,853 orders), but the
average order value climbed to $109. The Décor category made up 33.1% of sales, and 4
deliveries out of 10 were late. 
```

On a quick read, A and B look alike. Now count the differences: that is what the checker does automatically.

### 5.4.3 An automatic number checker

The principle is simple: **every number in the text must be found in the numbers supplied**. Four steps:

1. **extract** every number from the text with a regular expression that understands the way numbers are written in English ("1,853", "27.8%", "\$184 thousand", "\$184K") and keeps the unit;
2. **draw up the list of allowed values**: the numbers supplied, their obvious conversions (\$183,845 = \$183.8 thousand), and their absolute values (a fall of 3% can be written "-3%" or "down 3%");
3. **compare with the tolerance of the rounding as written**: "\$184 thousand" is confirmed by 183.845 thousand, because the number is written without decimals. "\$184,000," on the other hand, would be reported, since it claims to be exact to the dollar: ask for thousands in the prompt;
4. **classify** each number: *confirmed*, *doubtful unit* (the value exists, but not with this unit), or *not found*.

```python
import re
pattern = r"[+\-−]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[+\-−]?\d+(?:\.\d+)?"      # 1,853; 27.8; -3
print(re.findall(pattern, "Up 27.8% (1,853 orders, $184 thousand)"))
```
<!--output-->
```text
['27.8', '1,853', '184']
```

The full function `check_numbers` (in `build/tools_ch05.py`) performs these four steps. Let us apply it to text B.

```python
vb = O.check_numbers(TEXTS["B"], facts)
print(vb[["number", "status", "fact"]].to_string(index=False))
```
<!--output-->
```text
      number        status                          fact
$1.8 million     not found                              
       27.8%     confirmed revenue_vs_previous_month_pct
        9.6%     confirmed   orders_vs_previous_year_pct
       1,853     confirmed                        orders
        $109     not found                              
       33.1%     confirmed        top_category_share_pct
           4     not found                              
          10 doubtful unit   orders_vs_previous_year_pct
```

Three numbers are **not found**: "\$1.8 million" (revenue is \$0.18 million: wrong by a factor of ten), "\$109" (the average order value is \$99.2), and the "4" of "4 deliveries out of 10" (the late rate is 54%, more than five out of ten). The "10" is classified as "doubtful unit" because of a **chance match** with 9.6: the rounding tolerance of a number without decimals is wide, and small numbers lend themselves to it. The sentence is reported all the same, but this is a reminder that the checker is sometimes right for the wrong reason. A check of directions completes the first one: the written "fell" contradicts the positive sign of the change.

```python
print(O.check_directions(TEXTS["B"], facts)[["written", "actual", "status"]].to_string(index=False))
```
<!--output-->
```text
 written   actual                  status
increase increase               confirmed
decrease increase contradictory direction
```

Here is the annotated text as a reviewer would see it: green, a confirmed number; orange, a doubtful unit; red, a number not found.

```python hide
base = "font-family:DejaVu Sans,sans-serif;font-size:19px;line-height:1.7;color:#0b0b0b"
body = ""
for k in "ABC":
    v = O.check_numbers(TEXTS[k], facts)
    body += f"<h3 style='margin:18px 0 4px;font-size:15px;color:#52514e'>Text {k}</h3><p style='margin:0'>{O.annotate_html(TEXTS[k], v)}</p>"
leg = "<p style='font-size:14px;color:#52514e;margin-top:22px'><mark style='background:#d6f0e3;padding:1px 6px'>confirmed</mark> <mark style='background:#fde4c8;padding:1px 6px'>doubtful unit</mark> <mark style='background:#f9c9c8;padding:1px 6px'>not found</mark></p>"
page = f"<html><body style='{base};margin:26px 34px;background:#fcfcfb'>{body}{leg}</body></html>"
png = os.path.join("figures", "ch05-annotated-report.png")
if os.environ.get("REGENERATE_SCREENSHOTS") == "1" or not os.path.exists(png):
    from tools_capture import capture
    capture(page, png, width=1000, height=570, html=True)
print("screenshot:", png)
```
<!--output-->
```text
screenshot: figures/ch05-annotated-report.png
```

![Screenshot (Chromium, local HTML page) of texts A, B, and C annotated by the checker.](figures/ch05-annotated-report.png)

Text A is entirely green: it can go to review. Text C shows the case of the **doubtful unit**: "27.8" exists, but as a **percentage** (the change from November), not as an amount in thousands of dollars.

### 5.4.4 What the checker does not see

We must be clear about the limits, because a checking tool that gives false assurance is worse than no tool. Text D passes the number check.

```python
vd = O.check_numbers(TEXTS["D"], facts)
print(vd[["number", "status", "fact"]].to_string(index=False))
```
<!--output-->
```text
       number    status                        fact
         9.6% confirmed orders_vs_previous_year_pct
$184 thousand confirmed                     revenue
```

Each number exists, and yet the sentence is wrong: "9.6%" is the increase in the number of **orders**, not in revenue (+16.9%). It is the mistake of the **right number attached to the wrong subject**, which the simple checker does not detect. You can strengthen it by associating keywords with each fact ("revenue" for `revenue_vs_previous_year_pct`) and requiring a number to be confirmed **in a sentence about its subject**; it is an exercise in the workbook, and it will never remove the need for review.

Here is what such a check does not detect either:

- a **cause asserted** without evidence ("thanks to the campaign"): forbid it in the prompt, search for it by keywords (*thanks to, because of, due to, driven by*), review;
- a **reversed sign**: the checker compares absolute values, so "-27.8%" would be confirmed; only the check of directions, which reads the words, can catch a wrong direction;
- an **omission**: text C says nothing about the 54% of late deliveries, although it is the worrying number of the month;
- the **tone** ("an excellent month"), which judges without measuring;
- a number that is **correct but out of context** (a comparison with an unsuitable period).

### 5.4.5 Human review, and the template alternative

The complete chain for a report comment is therefore: **calculated numbers → writing → automatic checker → human review**, with a stop if the checker reports anything. The human review covers what the code does not see: omissions, the subject of each number, the tone, the causes asserted, the fit with the reader.

There is an alternative, often better for a **recurring** report: use no model at all. Chapter 4 of Volume IV showed a text produced by a **template** (a fill-in-the-blanks sentence completed by the code): it never gets a number wrong, since it reads them.

```python
def comment(f):
    way = "up" if f["revenue_vs_previous_month_pct"] > 0 else "down"
    return (f"In {f['month']}, revenue reached ${f['revenue'] / 1000:,.0f} thousand, "
            f"{way} {abs(f['revenue_vs_previous_month_pct']):.1f}% from the previous month. "
            f"{f['orders']:,} orders, with an average order value of ${f['average_order_value']:.1f}.")
print(comment(facts))
print(O.check_numbers(comment(facts), facts)["status"].value_counts().to_dict())
```
<!--output-->
```text
In December 2025, revenue reached $184 thousand, up 27.8% from the previous month. 1,853 orders, with an average order value of $99.2.
{'confirmed': 4}
```

All four numbers of the template are confirmed. The choice is therefore a trade-off. The **template** is safe, monotonous, and limited to what was planned. The **model** is flexible, nuanced, and requires a systematic check. A frequent combination: the template produces the base text, a model suggests a **rewording** (smoother, shorter), and the checker compares both versions with the numbers.

> ⚠️ **The model bears no responsibility; you do.** A report signed with your name is checked by you. "The AI wrote it" is no excuse, either for the owner or for a board.

> ✅ **Key takeaways.** Give the model **calculated numbers**, forbid it to state causes, **check every number** (confirmed, doubtful unit, not found) and every direction of change, then **review**: the automatic check finds the wrong numbers, not the misleading sentences. For a simple recurring report, a **template** is better than a model.

> 📒 **Practice.** Workbook, chapter 5: application 5.6 (check a text) and exercises 5.10 and 5.11.
