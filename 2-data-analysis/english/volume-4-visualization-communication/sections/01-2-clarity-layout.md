## 1.2 Clarity, simplicity, and layout

The right type of chart is not enough: a chart can be correct and unreadable. This section gives the moves that turn a "correct" chart into a **clear** one: removing, ordering, naming, titling, aligning, comparing, adapting to the room. It ends with a complete redesign, step by step, of the chart the owner did not understand.

### 1.2.1 Removing what says nothing

Every element of a chart asks the eye for a small effort: a line, a color, a legend, a grid. When the element **carries information**, the effort is worth it. When it carries none, it merely competes with the elements that matter. This is sometimes called the **data-ink ratio**: the share of the ink (of the pixels) that draws data, out of all the ink used.

Let us look at the starting chart, the one you sent without reworking it, on the website's conversion rate by traffic source:

![Five states of the same chart: the draft, then sorting, one accent color, direct labels with neither grid nor axis, and finally the title that states the conclusion. Figure built with matplotlib from the 2025 web sessions (simulated data).](figures/ch01-steps.png)

```python hide
O.fig_steps()
conv = F["conv"]
assert [round(v, 1) for v in conv.values] == [8.7, 6.9, 4.0, 3.8, 3.0, 2.2]
```
<!--output-->
```text
figure: ch01-steps.png
```

The first panel ("the draft") piles up common flaws that we can count:

- **Six bright colors** for six categories that have no reason to be told apart by color (the axis already names them).
- A **legend** that repeats what the axis says, and that overlaps the grid.
- A **black grid**, more visible than the data.
- A vertical axis called "value", with no unit; a title, "Chart 1", that says nothing.
- Names **tilted** at 45 degrees, which you have to tilt your head to read, and raw names from the database ("referral", "organic") instead of plain language.

To decide what to remove, here is a simple test: **if I hide this element, does the reader lose anything?** If not, remove it. The test sounds brutal; it almost always gives a better chart. The only exception is whatever is needed to **avoid a misreading**: the unit, the period, the source, a zero.

> 💡 **Intuition.** A clear chart is not an **empty** chart: it is a chart in which everything that remains has a reason to be there. The grid, for example, is not forbidden; keep it **very light** (it helps to read a value) or replace it with the values written on the bars.

### 1.2.2 Ordering and labeling directly

**Ordering.** The categories of a database are often in alphabetical order, or in the order in which they appeared: that order has **no meaning** for the reader. You should sort:

- by **decreasing value** (or increasing) for a comparison of categories: the largest at the top of a horizontal chart;
- by **natural order** when there is one: months in calendar order, age bands from youngest to oldest, the steps of a funnel in the order of the journey;
- and only as a last resort, in alphabetical order (when the reader is looking for a specific name in a long list).

In the second panel of the previous figure, sorting alone makes the ranking appear immediately: email (8.7%), direct (6.9%), organic search (4.0%), partner sites (3.8%), paid ads (3.0%), social media (2.2%). We also turned the bars **horizontal**, because the names are long: a name written horizontally is read effortlessly.

**Labeling directly.** A legend forces the eye to go back and forth between the bar and the color key. When you can write the name **on** or **next to** the element, the legend goes away:

- for bars, the name is already on the axis, and the **value** is written at the end of the bar (panel 3);
- for lines, the name is written **at the end of the line** (as we did for the lines of section 1.1.3);
- for a scatter plot, label the few points that matter and leave the others anonymous.

With the values written, the horizontal axis and the grid become useless: we remove them. The table below sums up the logic of these first three moves.

| Move | What you remove | What you gain |
|---|---|---|
| Sort | the arbitrary order of the database | a ranking read effortlessly |
| Label directly | the legend and the value axis | less going back and forth |
| Rename | raw names ("referral") | language the reader understands |

### 1.2.3 The title that states the conclusion

The title is the **first thing read**, and very often the only one. There are two ways to use it:

- the **descriptive** title says what the chart is about: "Monthly revenue 2025";
- the **headline** title says **what to conclude from it**: "Monthly revenue is multiplied by 2.5 between February and December: November and December bring in 25% of the year."

![Same line, two titles: on the left the descriptive title, on the right the headline title, with two annotated points (February and December) and the November-December zone highlighted. Figure built with matplotlib from the monthly revenue of 2025 (simulated data).](figures/ch01-title.png)

```python hide
O.fig_title()
m = F["m"]
assert round(m[2]) == 73 and round(m[12]) == 184 and round(m[12] / m[2], 1) == 2.5
assert round((m[11] + m[12]) / m.sum() * 100, 1) == 24.7
```
<!--output-->
```text
figure: ch01-title.png
```

The two lines are identical. But on the left, the reader has to hunt for the information: where is the bump? How big is it? Why show it? On the right, she is told: from \$73 thousand in February to \$184 thousand in December, that is, **2.5 times** as much, and the last two months make up a quarter of the year (24.7%). She may disagree, but she knows **what you are claiming**.

A recipe for a headline title: **a subject, a verb, a number, a comparison**. "Monthly revenue (subject) is multiplied (verb) by 2.5 (number) between February and December (comparison)." Put the secondary information (period, unit, method) in a smaller **subtitle**, in gray, and the **source** at the foot of the chart.

> ⚠️ **Pitfall.** A headline title is a **commitment**: it must be true, and the chart must show it. "Sales collapse" above a two percent drop is a lie; "Sales fall by 2%" is information. The title is not the place to exaggerate.

**Annotating what you know.** A chart can also carry **annotations**: a short phrase, in the right place, that explains a dip or a bump. Here is the shop's daily revenue over eleven weeks of 2025, without and then with annotations.

![Daily revenue from March 1 to May 15, 2025: on the left without annotation, with unexplained dips; on the right with the two known events (a three-day website outage, a two-day exceptional closure). Figure built with matplotlib from the series "with incidents" (simulated data).](figures/ch01-annotation.png)

```python hide
O.fig_annotation()
assert round(F["outage"], 2) == 1.18 and round(F["closure"], 2) == 1.33 and round(F["normal"], 2) == 3.04
assert round(F["outage"] / F["normal"] * 100) == 39 and round(F["closure"] / F["normal"] * 100) == 44
assert round(F["april_22"], 2) == 1.43 and (pd.Timestamp("2025-05-15") - pd.Timestamp("2025-03-01")).days // 7 + 1 == 11
```
<!--output-->
```text
figure: ch01-annotation.png
```

On the left, the two deepest dips raise questions: a measurement error, a real drop? On the right, a simple band explains them: the three-day **website outage** (\$1.18 thousand a day on average, or 39% of an ordinary day, whose median is \$3.04 thousand) and the two-day **exceptional closure** (\$1.33 thousand, or 44%). The reader no longer wonders what happened; she can move on to the next question. To annotate is to do in her place the detective work you have already done. And only that work: the isolated dip of April 22 (\$1.43 thousand) has no known cause, so we leave it without a label rather than invent one.

### 1.2.4 Axes, units, alignment, and visual hierarchy

Here are a few short rules that prevent most misreadings.

**Axes.**

- A **bar** **always** starts at zero (the length is the measurement). A **line** may start elsewhere, provided that the axis is **readable** and that you are not trying to suggest a disaster or a miracle (1.4.1).
- The **unit** is written: "\$ thousand", "%", "orders per day". An axis without a unit forces the reader to guess.
- **Tick marks** are few and round (0, 50, 100, 150), in the reader's own number format: here, a comma for thousands and a point for decimals.
- Avoid **breaking** an axis in the middle (the "zigzags" that skip values); if one value dwarfs the others, move it to a second chart.

**Numbers.** Round to what the decision requires: "\$1,325 thousand", not "\$1,324,763.72". Keep the **same number of decimals** throughout a series (8.7%, 6.9%, 4.0%: not 8.7%, 6.9%, and 4%). A number with neither unit nor period is not a result.

**Alignment and space.** Align titles, subtitles, and notes on the **left**, along the same vertical line (the edge of the axis); leave **white** space between blocks rather than lines; group what belongs together (a title and its subtitle) and separate what is different.

**Visual hierarchy.** In a chart, not everything is equally important. Say so through **size** (the title larger than the tick labels), **weight** (the title in bold), **color** (a single bright hue, the rest in gray), and **position** (the message at the top left, the source at the bottom). A useful rule: you should be able to **blur** the figure and still make out the title, the highlighted element, and the rest.

> 🧭 **In practice.** Keep a **single accent color** per chart (the book's blue) and put all the context in gray. The eye goes straight to what is colored, so what is colored must be what you want to say.

### 1.2.5 Small multiples

When there are **several series to compare over time**, it is tempting to draw everything on a single chart. With three lines, it works; with six, it turns into a plate of spaghetti. **Small multiples** offer an alternative: **one small chart per series, all on the same scale, side by side**.

![On the left, six lines of monthly revenue by category on a single chart; on the right, the same lines as small multiples, one category per panel, with the other five in gray for reference. Figure built with matplotlib from 2025 sales (simulated data).](figures/ch01-small-multiples.png)

```python hide
O.fig_small_multiples()
xx = O.load()["x"]
pm = xx[xx["year"] == 2025].pivot_table(index="month", columns="category", values="amount", aggfunc="sum") / 1000
assert pm.idxmax()["Garden"] == 7 and round(pm["Garden"].max(), 1) == 56.7 and round(pm["Décor"].max(), 1) == 60.9
assert pm.idxmax()["Décor"] == 12 and round(pm.loc[12, "Décor"] / pm.loc[11, "Décor"], 1) == 2.2
assert round(pm["Stationery"].max(), 1) == 7.8 and pm.idxmax()[["Home", "Cookware", "Bath", "Stationery"]].eq(12).all()
assert 13 < pm["Décor"].loc[1:11].min() and pm["Décor"].loc[1:11].max() < 28
```
<!--output-->
```text
figure: ch01-small-multiples.png
```

On the left, it is hard to tell which line is which, and several lines merge. On the right, each panel tells a simple story:

- **Garden** peaks in July (\$56.7 thousand) and comes back down;
- **Décor** stays between \$13 and \$28 thousand from January to November, then **more than doubles** between November and December (\$60.9 thousand, or 2.2 times November);
- **Home**, **Cookware**, **Bath**, and **Stationery** rise at the end of the year, with Stationery staying below \$8 thousand a month.

Three rules for successful small multiples: the **same scale** in every panel (otherwise you compare slopes that do not have the same unit, see 1.4.3); a meaningful **order** of the panels (by value, by season, not at random: here, by annual revenue); and the **other series in gray** in each panel, so that the reader sees where each one stands relative to the others.

### 1.2.6 Thinking about the room: legibility on a projection screen

A chart designed on an office screen is often unreadable once projected in a meeting room or shrunk to fit on a slide. There are two reasons: **distance** (people read from afar) and **shrinking** (the size of the characters decreases with that of the figure).

![The same chart with 6.5-point fonts (left) and 12-point fonts (right): from the back of a room, the left-hand version is lost; the right-hand one holds up better, but it still falls short of the 18 points recommended for a slide. Figure built with matplotlib from the website's conversion rate by source (simulated data).](figures/ch01-projection.png)

```python hide
O.fig_projection()
assert round(10 * 6 / 11, 1) == 5.5
```
<!--output-->
```text
figure: ch01-projection.png
```

The guidelines used in this book are the following:

- **at least 18 points** for any projected text, **24 points or more** for titles;
- a figure inserted in a slide gets **shrunk**: a 10-point font in a figure 11 inches wide, brought down to 6 inches, becomes a **5.5-point** font. So draw the figure **at the size** at which it will be seen, or make the fonts larger;
- **few elements**: six bars can be read from ten feet away, sixty cannot;
- **thick lines** (at least 2 points) and **large markers**;
- **strong contrast** with the background (section 1.3.4); a light, plain background is easier to read on than a gradient or a photograph.

> ⚠️ **Pitfall.** Testing your chart **on screen, up close**. Step back ten feet, or shrink it to the size of a postage stamp: if all you see is gray, you need to simplify.

### 1.2.7 A single message: redrawing in five moves

The path from the draft of section 1.2.1 to the final chart takes five moves, which you can apply to almost any chart:

1. **Put in order**: sort, turn horizontal if the names are long, rename.
2. **One color, one accent**: everything in gray except the element of the message (here, email).
3. **Label directly**: values at the end of the bars; remove the legend, the grid, and the axis that is no longer needed.
4. **Title with the conclusion**: a title that states the message, a source at the foot.
5. **Reread**: the blur test, the "nothing left to remove" test, a reading by someone else.

Here is the core of the final state, in about ten lines: quality comes from the **choice of elements**, not from the amount of code.

```python
import matplotlib.pyplot as plt
s = F["conv"].sort_values()                         # the website's conversion rate by source, in %
fig, ax = plt.subplots(figsize=(6, 3))
ax.barh(s.index, s.values, color=["#b9b8b0"] * 5 + ["#2a78d6"])   # gray, except email
for i, v in enumerate(s.values):
    ax.text(v + 0.1, i, f"{v:.1f}%", va="center")
ax.set_title("Email converts 4 times as well as social media", loc="left", fontweight="bold")
ax.set_xticks([]); ax.grid(False)
for side in ("top", "right", "bottom", "left"):
    ax.spines[side].set_visible(False)
print(len(ax.patches), "bars; title:", ax.get_title(loc="left"))
plt.close(fig)
```
<!--output-->
```text
6 bars; title: Email converts 4 times as well as social media
```

To turn it into the final chart, only the readable names and the source line are missing. The **checklist** below, which guides the rereading, deserves to be pinned above your desk:

| Question before sending | Expected answer |
|---|---|
| Do I have **one single idea**? | Yes, and I can say it in one sentence. |
| Does the **title** state the conclusion? | Yes, with a number. |
| Are the bars **sorted**? | Yes, or the order is natural. |
| Do the **colors** mean something? | Yes, one accent color, the rest in gray. |
| Can I **remove** anything? | No: everything that remains is useful. |
| Are the **unit**, the **period**, and the **source** there? | Yes, in small type, but legible. |

> ✅ **Key takeaways.** Clarity is not an artistic talent: it is a **procedure**. Put in order, accent, label, title, reread. A clear chart is one in which the reader has nothing to guess.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 to 1.5, exercises 1.4 to 1.6.
