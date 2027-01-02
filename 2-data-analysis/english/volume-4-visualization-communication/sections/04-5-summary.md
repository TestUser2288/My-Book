## Chapter 4 summary

```python hide
assert round(a["e"] * 100) == 19 and round(a["inc"] / 1000) == -18 and round(a["tipping"] * 100) == 36 and a["days"] == 153
assert round(a["mo_reg"]) == 32 and round(a["mo_promo"]) == 24 and round(a["raw_orders"] * 100, 1) == 7.8
assert round(c[2024]["rise"] * 100) == 71 and round(c["dec_over_dec_2024"] * 100) == 12
weekly = d["days"].set_index("date")["order_count"].resample("W-SUN").sum()
assert round((weekly["2024-11-25":"2024-12-22"].mean() / weekly["2023-11-27":"2023-12-24"].mean() - 1) * 100) == 8
```

You can now:

- **tell the logbook from the story**: the first follows the order of the work and speaks to the person who checks, the second follows the order of the reader's need and speaks to the person who decides;
- **structure a story in four parts** (context, tension, evidence, resolution), **start with the answer** (Minto's pyramid), and **give one message per figure** with a title that concludes;
- **tell the promotion analysis in four figures and a storyboard**: the obvious number (+7.8% orders, flat revenue), the real effect (+19%, interval from 14% to 25%), the cost (\$24 of margin per order instead of \$32, that is, \$18 thousand lost over 153 days), the tipping point (+36% orders), then the recommendation;
- **sort what goes into the story and what goes into the appendix** (the question to ask: "if I remove it, does the reader change their conclusion?");
- **recognize a dishonest story**: cherry-picking (+71% orders between October and December 2024, but +12% from December to December), implied causality, uncertainty removed, a chart that exaggerates; and **choose your verbs** according to what is established;
- **structure a report in eight parts** and **write for a busy reader** (short sentences, active verbs, one term for one thing, jargon translated, the answer at word 2 and not at word 91);
- **write numbers**: round to the precision you have, name the unit, compare, tell percent from points, follow your readers' conventions;
- **state uncertainty and limitations** without losing the reader (what we know, what we do not know, what it would take to settle it);
- **proofread with a checklist and a tool** that compares the numbers in the text with the computed numbers, and **let the code produce the text** so that the two cannot diverge;
- ➕ **cut down without betraying**: five-line summary, one-page note, eight-slide presentation, anticipated questions (even at the high end of the effect, \$11 thousand lost; with advertising, \$25 thousand);
- ➕ **automate a recurring report** with text that keeps quiet when the change stays within the ordinary (10 weeks commented on out of 51 instead of 51), **checks before sending** that block a report built on damaged data, a parameterized notebook, and a schedule that warns you when it fails.

The following table sums up what we measured in this chapter.

| Question | Result |
|---|---|
| Effect of promotions on orders (raw, then on comparable days) | +7.8%, then +19% (interval from 14% to 25%) |
| Margin per order, outside and during promotions | \$32 and \$24 (−26%) |
| Margin increment of the 153 promotion days | −\$18 thousand (−\$11 thousand at the high end of the effect, −\$25 thousand with advertising) |
| Effect needed not to lose margin | +36% orders |
| Rise from October to December 2024, then December versus December | +71%, then +12% |
| "Story" summary versus "logbook" summary | 62 words versus 99, 0 technical terms versus 5, answer at word 2 versus word 91 |
| Weeks of 2025 flagged by the automatic report | 10 out of 51 (all up) |

The thread running through the chapter fits in one sentence: **an analysis is worth only what its reader understands and does with it**, and this can be prepared: we choose what we show, in the order the reader needs it, with numbers that can be traced. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **The answer first, the evidence next, the detail in the appendix.** Each level of the document must make sense on its own.
> 2. **Never a number copied by hand.** The text is produced by the code, or checked against it.
> 3. **An automatic report must know when to keep quiet and when to stop.** Keep quiet when the change is ordinary, stop when the data are doubtful.

> ⚠️ **An honest reminder.** The data are **simulated**: the "built-in truth" (+18% orders) is known only because we wrote the simulator. In real life, the effect of promotions is **estimated**, and the analysis is not an experiment: this is exactly what section 4.2.5 teaches you to say. The mock-ups of pages and slides are drawn; no presentation software was run.

Chapter 5 deals with **presenting to decision makers**: understanding your audience, gathering their needs, presenting results and recommendations. There you will find again, from the angle of speaking and relationships, what this chapter set out from the angle of writing.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.6 (arc and storyboard, titles and figures, checking the numbers, reproducible report, one-page note, automatic report) and exercises 4.1 to 4.12.
