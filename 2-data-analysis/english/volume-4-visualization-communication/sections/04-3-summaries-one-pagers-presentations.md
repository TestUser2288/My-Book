## 4.3 ➕ Going further: executive summaries, one-pagers, and presentations

The full report is a reference document; most decisions are made with **less**: five lines in an email, one printed page, ten minutes in front of a team. This section shows how to cut down without betraying the content, with the same analysis (the promotions) as a common thread.

### 4.3.1 The five-line executive summary

When you only have five lines, each one must play a part. Here is a reliable structure, taken from the pyramid:

| Line | Role | For the promotions |
|---|---|---|
| 1. **Context** | what the reader already knows | The shop runs three promotions a year (153 days). |
| 2. **Finding** | the answer | They add orders but lose margin. |
| 3. **Why** | the number that explains it | Each order earns \$8 less; the gain in volume does not make up for it. |
| 4. **Recommendation** | what we propose | Cut the discount and test the next promotion on some of the days. |
| 5. **Decision requested** | what we expect from the reader, and by when | Approval of the test by November 15. |

We can produce these lines from the computed numbers, which guarantees that they agree with the report.

```python
five = [f"Context: the shop runs three promotions a year, "
        f"that is, {a['days']} days in three years.",
        f"Finding: they add {O.fmt(a['e'] * 100, 0)}% more orders "
        f"but lose about {O.usd(sig(-a['inc'], 2))} of margin.",
        f"Why: each order earns {O.usd(a['mo_promo'])} instead of {O.usd(a['mo_reg'])}; "
        f"it would take {O.fmt(a['tipping'] * 100, 0)}% more orders.",
        "Recommendation: cut the discount and test the next promotion on some of the days.",
        "Decision requested: approval of the test by November 15."]
print("\n".join(five))
```
<!--output-->
```text
Context: the shop runs three promotions a year, that is, 153 days in three years.
Finding: they add 19% more orders but lose about $18,000 of margin.
Why: each order earns $24 instead of $32; it would take 36% more orders.
Recommendation: cut the discount and test the next promotion on some of the days.
Decision requested: approval of the test by November 15.
```

One last check: does the text fit in an email window, and does every number have a source?

```python
text = " ".join(five)
print(O.readability(text))
print("numbers without a source:", O.check_numbers(text, allowed + [15]))
```
<!--output-->
```text
{'sentences': 5, 'words': 64, 'words_per_sentence': 12.8, 'technical_terms': 0, 'numbers': 7}
numbers without a source: []
```

> 🧭 **In practice: the email subject line is the first summary.** "Promotions: \$18,000 of margin lost, test proposed, decision by November 15" says more than "Promotion analysis". Readers who do not open the message already know the essentials.

### 4.3.2 The single page

The **one-page** note is one of the most powerful formats, and one of the hardest: the constraint forces you to choose. It follows an almost universal template.

```python hide
O.fig_one_pager(a)
```
<!--output-->
```text
figure: ch04-one-pager.png
```

![A one-page note (drawn mock-up): the title states the message, the recommendation is at the top in a box, three numbers to remember, one figure that proves the title, and the limitations at the bottom of the page.](figures/ch04-one-pager.png)

The layout reads from top to bottom, in order of importance, and follows these rules.

1. **The title is a conclusion.** "Promotions: selling more, earning less."
2. **The recommendation is at the top**, in a box: a reader who stops there already has the essentials.
3. **Three numbers, not ten.** Each with its comparison. Beyond that, the reader remembers none of them.
4. **A single figure**, which proves the title. If two figures are needed, the note has two messages.
5. **The limitations at the bottom of the page**, brief, mentioning what is not measured.
6. **No jargon**, no detail on the method: a pointer to the full report is enough.

How do you make one? The tool hardly matters, as long as the page is **reproducible**: a word processor or document editor (Word, LibreOffice Writer) for a one-time document; an HTML or Markdown template converted to PDF for a recurring document (section 4.4); or a composed figure, like the one above, for a very short note. Whatever the tool, **keep the source** (the table and the code that produced the numbers).

> 💡 **Intuition.** The one-page constraint is an **exercise in deciding**: for each element, "if I remove it, does the reader change their conclusion?" Whatever changes nothing goes, and the note is stronger for it.

### 4.3.3 The eight-slide presentation

For a ten-minute meeting, count **one to two minutes per slide**, that is, seven or eight slides plus the appendices. The story of section 4.1 carries over almost directly.

```python hide
O.fig_slides()
```
<!--output-->
```text
figure: ch04-slides.png
```

![Eight slides for ten minutes (drawn mock-up). Each title is a conclusion; the figures prove, the bullets sum up, and the method is in the appendix.](figures/ch04-slides.png)

| Slide | Content | Time |
|---|---|---|
| 1 | **Headline title** and the decision expected | 30 s |
| 2 | The obvious number, which misleads (tension) | 1 min |
| 3 | The real effect, with its interval | 1 min 30 s |
| 4 | The cost: why each order earns less | 1 min 30 s |
| 5 | The result: \$18 thousand of margin lost | 1 min |
| 6 | Robustness: even in the best case, margin falls | 1 min |
| 7 | **The recommendation**: what we do, who, when | 2 min |
| 8 | Appendix: method and limitations (**not presented**, for questions) | |

Some practical rules:

- **one message per slide**, stated in the title (the rule of 4.1.4);
- **three bullets at most**, each under ten words; if a slide needs a long explanation, it belongs in the report;
- **the figure fills the space**: one readable figure is worth more than three bullets;
- **do not read the slide's text aloud**: the audience reads faster than you speak;
- **the speaker notes** hold what you say in addition, not what you display;
- **the recommendation comes second to last**, never buried: the last slide of the presentation is usually the one for questions and appendices.

The common presentation programs (PowerPoint, Keynote, LibreOffice Impress, Google Slides) are all suitable; what counts is **command of the template** (one grid, two fonts, one palette), not the tool. For recurring presentations whose numbers change, you can also write the slides as text and produce them with a tool such as Marp or Quarto. Here is what the beginning of a presentation looks like in Marp, not run here.

```markdown
---
marp: true
---
# Promotions: selling more, earning less
Decision expected: approve a test of the next edition by November 15

---
# On comparable days, promotions add 19% more orders
![w:700](figures/ch04-story-2-effect.png)
```

> ⚠️ **Pitfall: the slide that doubles as a document.** A slide sent by email without a presentation must make sense on its own; a slide on a screen must be understood in five seconds. These two demands are incompatible: choose, or make two documents (the one-page note is the right one to send).

### 4.3.4 Anticipating questions

A presentation is often won or lost in the **questions**. The most frequent ones can be prepared, with numbers already computed, on a sheet of paper or an appendix slide.

| Likely question | Prepared answer |
|---|---|
| "What if the effect were stronger than you say?" | Even at the high end of the interval (+25%), margin falls by \$11 thousand. |
| "Did you count the advertising?" | On promotion days, advertising spend is higher by about \$7 thousand in total: the loss rises to \$25 thousand. |
| "How many more orders would it take?" | Over 35%: nearly twice the estimated effect. |
| "What if we halved the discount?" | See below: if the effect on orders held, margin would turn positive again once the discount was cut by about 40%. That is an assumption, hence the test. |
| "What about the customers it attracts?" | Not measured: it is the first limitation in the report. |

The fourth answer is a **scenario**, not a result: we make an assumption (the effect on orders stays the same with a smaller discount) and look at what it implies. We calculate it without presenting it as a forecast.

```python
N, gap = a["n_orders"], a["mo_reg"] - a["mo_promo"]
without = N / (1 + a["e"]) * a["mo_reg"]
for share in (1.0, 0.75, 0.5, 0.25):
    margin = N * (a["mo_reg"] - gap * share)
    print(f"discount at {share * 100:3.0f}% of the current one: "
          f"margin {O.usd(margin / 1000)} thousand, "
          f"increment {O.usd((margin - without) / 1000, 0, True)} thousand")
```
<!--output-->
```text
discount at 100% of the current one: margin $128 thousand, increment −$18 thousand
discount at  75% of the current one: margin $139 thousand, increment −$6 thousand
discount at  50% of the current one: margin $151 thousand, increment +$5 thousand
discount at  25% of the current one: margin $162 thousand, increment +$17 thousand
```

The output shows that the **break-even point** is at around 60% of the current discount (that is, a discount cut by about 40%), and it must be read with the assumption that makes it possible: the smaller the discount, the less likely the effect on orders is to stay at 19%. This is precisely what the proposed test will measure.

> ✅ **Key takeaways.** Preparing for questions means **continuing the analysis after the report**. Each answer has a status: a result (drawn from the data), a scenario (a named assumption), or an unknown (to be admitted frankly). Not confusing them is half of honesty.

### 4.3.5 Choosing the format for the reader and the moment

The same analysis takes a different form depending on who reads it, and when.

| Reader and moment | Format | Length |
|---|---|---|
| The owner, between two appointments | five-line email | 100 words |
| The owner, before a decision | one-page note | 1 page + report attached |
| The team, in a meeting | presentation | 7 to 8 slides + appendices |
| A fellow analyst taking over | full report and notebook | as long as necessary |
| A future reader (archives) | full dated report, with the fingerprint of the data | same |

Chapter 5 returns to **knowing your audience**: how to gather their needs, adapt the level of detail, and prepare the oral presentation. Let us remember here that **the same content changes form with the situation**, and that the analyst's job is to have the three short forms ready.

> 📒 **Practice.** Workbook, chapter 4: application 4.5, exercises 4.9 and 4.10.
