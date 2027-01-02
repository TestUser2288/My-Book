# Chapter 1: Visualization Principles

> "A chart is not an illustration of the analysis: it is the analysis, as the other person is going to read it."


One Monday, the owner sends you a one-line message, with a screenshot attached: "**I got your chart, and I don't understand what I'm supposed to conclude from it.**" The chart in question is the one you sent on Friday, with some pride: the website's conversion rate by traffic source, six bars in six colors, a black grid, a legend, a title that says "Chart 1". Every number is correct. And yet an attentive reader, who knows her business better than you do, gets nothing out of it.

This is not a data problem: it is a **translation** problem. Between the table of numbers in front of you and the decision the owner has to make, there is a person, and that person has a few seconds. The chart is what crosses that gap. If it is badly chosen, badly ordered, overloaded, or misleading without meaning to be, all the analysis of the three previous volumes is lost at the last step.

![Before and after: the same table of six conversion rates by source, on the left as the tool produces it with careless settings, on the right after a few simple moves (sorting, one color, direct labels, a title that states the conclusion). Figure built with matplotlib from the website's 2025 sessions (simulated data).](figures/ch01-before-after.png)


The figure above is the program of this chapter. On the left, the draft; on the right, the same data after half an hour of work. Nothing was added that is not already in the table: we **sorted**, **removed**, **named**, and **stated**. The message itself does not change: email converts about **four times** as well as social media (8.7% against 2.2%). But on the right, the owner **reads** it in three seconds.

This chapter sets out the principles that make this possible. It does not talk about any tool yet: dashboard tools come in chapter 2, programming charts in chapter 3. The principles hold for all of them.

## The path through this chapter

- **1.1 Choosing the right chart.** We start from the **question** the reader is asking, not from the type of chart we know how to make. A decision tree, the **hierarchy of visual encodings** (position, length, angle, area, color), the same data told in four ways, the catalog (bars, lines, scatter plots, histograms, waterfalls, heatmaps), and what is better avoided (crowded pie charts, dual axes, radar charts, 3D).
- **1.2 Clarity, simplicity, and layout.** Removing what says nothing, ordering, labeling directly, writing a **title that states the conclusion**, taking care of axes and units, comparing with **small multiples**, thinking about the meeting room, and **redrawing** a chart in five moves, before and after.
- **1.3 ➕ Color theory, accessibility, design systems.** Three families of palettes, color that has one meaning and only one, **color blindness** simulated by computation, **contrast** computed with a public formula, and the **design page** that makes all of a company's dashboards consistent.
- **1.4 ➕ Common mistakes and misleading charts.** Ten pitfalls, each with the chart that misleads and its corrected version: truncated axis, areas and 3D, different scales, dual axis, cherry-picked period, percentages without counts, suggested correlation, nine-slice pie chart, Simpson's paradox in pictures, log scale that is not flagged. For each one: **who is misled, by what, with what consequence**.

> 💡 **Intuition.** A chart is an **argument**. Like any argument, it has a thesis (what to conclude), evidence (the data), and a form (what makes it convincing, or misleading). Choosing a chart means choosing the most **honest** form, and the **fastest to read**, for a thesis you can defend.

> ⚠️ **Pitfall.** "That's how my tool made it" is not a justification. The default settings of a piece of software know neither your reader, nor your question, nor the decision that follows: they produce a **possible** chart, not a **good** one.

## The data of the chapter

The examples come from the simulated **shop** of the previous volumes: orders and order lines for 2023–2025 (revenue, sales tax included, of \$1,139, \$1,189, then \$1,325 thousand), daily activity (advertising, promotions, weather), the website's sessions in 2025 (conversion by source), the income statement, returns, **cities** (twenty fictional cities, from "City A" to "City T", on an invented map), and the series "with incidents" (a website outage, an exceptional closure) from Volume III. Everything is **simulated**; the built-in truth acts as the judge here: a chart is "faithful" if it lets the reader see what really happened in the data.

People are referred to **by their role**: the owner, the logistics manager, the lender. The numbers in the prose are computed by executed blocks; the figures are all drawn with matplotlib (the code is stored in `build/tools_ch01.py` so as not to clutter the text). No screenshot of a commercial product appears in this chapter.


## 1.1 Choosing the right chart

Before drawing anything, you need to know **what the reader is looking for**: comparing, following a change, seeing a distribution, spotting a relationship, locating a gap. This section gives a method for going from the question to the chart, explains why some forms are easier to read than others (it is a matter of perception, not of taste), shows the same data told in four ways, then reviews the charts you should know and those better avoided.

### 1.1.1 Start from the question, not from the chart

A beginner opens their tool, picks "chart" from the menu, then looks at what the tool suggests. An experienced analyst does the opposite: they first write, in one sentence, **the question the chart must answer**. The type of chart almost always follows.

![Decision tree: each question you ask about the data calls for a family of charts. Diagram drawn with matplotlib.](figures/ch01-decision-tree.png)


Let us read the tree with three of the owner's questions:

- "Which categories weigh the most in revenue?" This is a **comparison of quantities** between categories: horizontal bars, sorted.
- "Are sales picking up again?" This is a **change over time**: a line.
- "Are the days with a lot of advertising also the days with a lot of sales?" This is a **relationship between two variables**: a scatter plot.

Two charts do not answer the same question, even with the same data. The **first rule** of this chapter fits on one line: *if you cannot write the question, you do not yet know which chart to make*.

> 💡 **Intuition.** The right chart is the one that makes the **useful comparison** immediate. If the question is "which one is the largest?", the chart must place the quantities side by side, on the same baseline. If the question is "how is it changing?", it must connect the points in the order of time. Everything else is decoration.

Before going on, here is a distinction that prevents many mistakes: **exploring** and **explaining** do not call for the same chart. To explore, you make twenty of them, quick and ugly, for yourself alone: that is the work of Volume III. To explain, you choose **one**, and you polish it, because someone else will read it without you. This chapter deals with the second situation.

### 1.1.2 What the eye can do: the hierarchy of encodings

A chart turns numbers into **visual marks**: positions, lengths, angles, areas, colors. But not all marks are equal: experiments in the psychology of perception, repeated over several decades, show that we compare positions along a common scale very **precisely**, lengths quite well, angles less well, areas badly, and color intensities very badly.

![The six revenue figures by category encoded by position, length, angle, area, and color intensity: the same information becomes harder and harder to rank. The categories are in alphabetical order; from the second panel on, only their initial is written. Diagram drawn with matplotlib from 2025 revenue (simulated data).](figures/ch01-encodings.png)


In the figure, the same six revenue figures by category (from \$354 thousand for the garden to \$57 thousand for stationery) are shown in five ways. Try to **rank** the six categories from largest to smallest in each panel:

1. **Position** (dots on a common scale): the order is read effortlessly, and so is the gap.
2. **Length** (bars): almost as precise, provided that the bars start from the **same zero**.
3. **Angle** (slices of a pie chart): you can guess the order of the large slices; that of neighboring slices becomes uncertain.
4. **Area** (circles): you know that "it is bigger", not by how much.
5. **Color** (intensity): you can tell light from dark, not six levels.

A small calculation makes the difference concrete. A pie chart translates 100% into 360 degrees: the difference between two neighboring slices comes down to a few degrees.

```python
angle = F["share_cat"] * 3.6                    # 100% = 360 degrees
print(angle.round(0).head(4).to_string())
print("Garden - Home gap:", round(angle.iloc[0] - angle.iloc[1]), "degrees")
```
<!--output-->
```text
category
Garden      96.0
Home        83.0
Décor       70.0
Cookware    63.0
Garden - Home gap: 13 degrees
```

The garden weighs 16% more than the home category (\$354 against \$305 thousand); on the pie chart, that makes a **13-degree** gap between two angles of 96 and 83 degrees. On bars, the 16% gap is that between two lengths, which the eye measures directly.

> ✅ **Key takeaways.** When you have the choice, encode the important information by **position** or **length**, never by area or color alone. Color is there to **distinguish** (categories) or to **highlight** (one element), not to **measure**.

This hierarchy does not forbid anything: a pie chart, a map with circles, or a heatmap have their place. It states **the price to pay**: every time you leave position or length, you lose precision, so you must make up for it with **number labels** or with a simple message.

### 1.1.3 The same dataset, told in four ways

Let us take a single table: the monthly revenue in 2025 of each of the three channels, that is, thirty-six numbers. Four reasonable charts exist, and **each one answers a different question**.

![Monthly revenue in 2025 by channel, told in four ways: grouped bars, lines, stacked areas, heatmap. Figure built with matplotlib (simulated data).](figures/ch01-four-ways.png)


- **Grouped bars**: "*which channel is the strongest, month by month?*" We compare neighboring heights. In December, the website sells \$90 thousand, the shop \$73 thousand, and social media \$20 thousand. Thirty-six bars is a lot: a month is easy to read, a trend is not.
- **Lines**: "*how does each channel change?*" We follow a shape over time; the website is ahead of the shop almost every month (except in April and August), and its August dip is more pronounced. The lines are **labeled directly** (the name at the end of the line): no legend needed.
- **Stacked areas**: "*what is the total, and what is it made of?*" December's total (\$184 thousand) is read at once. On the other hand, only the bottom layer (the shop) starts from zero: the shape of the middle layer mixes its own changes with those of the layer underneath. This is not the chart for comparing the channels.
- **Heatmap**: "*when are the strong months of each channel?*" It lets you spot them very quickly (December, darker), but gives **no precise number**.

Over the whole year, the website accounts for 46.6% of revenue (\$618 thousand out of \$1,325 thousand), the shop for 42.3%, and social media for 11.0%. None of the four charts says this straight away: it is a **fifth question** (the composition of the year), which calls for yet another form (a single 100% bar, or three sorted bars).

> ⚠️ **Pitfall.** Making **a single** chart that answers every question. There is no such thing: a chart is good for **one** question, and a report contains several. Section 1.2 comes back to this with the requirement of one message per figure.

### 1.1.4 The catalog: eight charts to know

Here are the charts used most often, each introduced by its question, all drawn with the shop's data.

![Eight questions, eight charts: compare, follow over time, show a composition, see a distribution, relate two variables, compare with a target, follow a funnel, locate places. Figure built with matplotlib (simulated data).](figures/ch01-gallery.png)


The table below reviews the eight basic **forms**. It covers five of the panels (the gap to a target and the funnel are bars too; maps have their own section, 3.4) and adds three forms: the box plot, the waterfall, and the heatmap.

| Chart | It answers… | Remember | Pitfall |
|---|---|---|---|
| **Bars** (horizontal if the names are long) | Compare quantities between categories | **Always** start from zero; sort by value, unless there is a natural order (months, ages) | Truncated axis (1.4.1); too many bars |
| **Line** | Follow a change over time | Time is on the horizontal axis, evenly spaced; the vertical axis may start above zero **if you say so** | Connecting points that do not follow one another; too few points |
| **100% stacked bars** | Compare compositions | Put the important share at the bottom; few segments | More than four segments: only the bottom one can still be compared |
| **Histogram** | See the shape of a variable (skewness, extreme values) | Choose the bin width, and state it | An arbitrary width that creates or erases peaks |
| **Box plot** | Compare distributions between groups | Median, quartiles, and extreme values are visible | Hides shapes (two peaks); must be explained to a nontechnical audience |
| **Scatter plot** | See (and compute) the relationship between two variables | One point per unit; optional trend curve | Correlation is not causation (1.4.7) |
| **Waterfall** | Explain how one total leads to another | A single starting total, steps in order, a final total | Too many steps; no reference to the total |
| **Heatmap** | Cross two categories (day × month) | **Sequential** palette, values written in the cells | Badly chosen color ramp (1.3.1) |

Two charts in this catalog deserve a worked example: the waterfall and the heatmap, which beginners know less well.

**The waterfall** explains **how you get from one total to another**. From the gross margin of 2025 (\$417 thousand) to operating income (\$40 thousand), the path is a series of expenses.

![Waterfall: from the gross margin of 2025 (\$417 thousand) to operating income (\$40 thousand), the expenses taken away one by one. Figure built with matplotlib from the simulated income statement.](figures/ch01-waterfall.png)


Without any calculation, we read that staff (\$141 thousand), marketing (\$73 thousand), and rent and utilities (\$65 thousand) together absorb **67%** of the gross margin, and that operating income keeps only 9.6% of it. (If you add up the rounded labels, you get 39 rather than 40: it is a rounding effect, not a mistake.) A table would give the same numbers; the waterfall also gives **their relative weight** and **the order in which they follow one another**. As for its title, it states the conclusion ("absorb two-thirds of the gross margin"), which we will learn to do in 1.2.3.

**The heatmap** crosses two categories, here the day of the week and the month, and represents the number of orders by a color intensity. (Throughout the book, weeks run from Monday to Sunday.)

![Heatmap of the orders of 2025: the day of the week in rows, the month in columns, the number of orders written in each cell. Figure built with matplotlib (simulated data).](figures/ch01-heatmap.png)


Of the 12,946 orders of 2025, Saturdays account for 2,607 (20.1%) and Sundays for 1,212 (9.4%). Two patterns appear at a glance: two **columns** (November and December, 26% of the year's orders) and one **row** (Saturday). The darkest cell (Saturdays in December, 341 orders) is worth **5.4 times** the lightest (Sundays in February, 63). Writing the values in the cells makes up for the low precision of color (1.1.2).

> 🧭 **In practice.** For a heatmap, a **sequential** ramp (from light to dark, a single hue) suits counts; a **diverging** ramp (two hues on either side of a neutral center) suits gaps to a reference (budget, average). Section 1.3.1 shows both.

### 1.1.5 What is better avoided, and why

Some charts are so common that they seem neutral. They all have an alternative that is easier to read.

**The pie chart.** It suits **two or three slices**, one of which is close to a quarter, a half, or three-quarters (angles the eye recognizes), and whose **sum is a whole**. As soon as neighboring slices have to be compared, bars win.

![Pie chart and sorted bars for the same six shares of 2025 revenue by category (Garden 26.7%, Home 23.0%, Décor 19.5%, Cookware 17.6%, Bath 8.9%, Stationery 4.3%). Figure built with matplotlib (simulated data).](figures/ch01-pie.png)


On the pie chart, you can guess that Garden is the largest slice and Stationery the smallest. You **cannot see** that Décor (19.5%) is ahead of Cookware (17.6%) by less than two points, nor that Bath weighs about twice as much as Stationery. On the sorted bars, all of this is read effortlessly, and the percentages written on the right spare any guessing.

**The dual axis.** Two lines, one on the left-hand scale, the other on the right-hand scale: the reader believes that the lines "move together", but it is you who chose the two scales. Section 1.4.4 shows how almost any two series can be made to match; instead, draw two charts one above the other (same time axis), or a scatter plot.

**The radar chart (spider chart).** It lines up variables on axes that radiate from a center and connects the values with a polygon. We compare the **areas** of polygons badly, and the order of the axes (which is arbitrary) changes the shape. A series of small bars, one per variable, answers the same question with much better precision.

**3D and shadow effects.** A bar in perspective hides those behind it, distorts heights depending on the viewing angle, and adds a **third dimension that carries no information**. There is no case in which the 3D version reads better than the flat one; it only adds clutter and opportunities to mislead (1.4.2).

**The donut and the speedometer gauge.** These are hollowed-out pie charts or half pie charts: to save space, they add the loss of precision of area to that of angle. For **a single** metric compared with a target, a large number, together with its gap to the target, is easier to read.

> ⚠️ **Pitfall.** Choosing a form "because it looks modern" or "because the software suggests it first". If a form needs an explanation before it can be read, it costs your reader the time you wanted to save them.

### 1.1.6 A method in five questions

To choose, ask these five questions in order:

1. **What is the reader's question**, in one sentence? (Compare? Follow? Break down? Relate? Measure a gap?)
2. **What decision will follow?** If none, perhaps you need a number, not a chart.
3. **How many values?** Two to fifteen categories: bars. About ten dates or more: a line. Thousands of points: a scatter plot or a histogram.
4. **What precision is needed?** A fine comparison requires position or length; a rough overview tolerates color.
5. **In what context will it be read?** An office screen, a meeting room, a sheet printed in black and white? This changes the size, the colors, and the amount of information (1.2.6 and 1.3).

> ✅ **Key takeaways.** The form follows from the **question**, the precision from the **hierarchy of encodings**, the restraint from the **reader**. When two forms are equally good, take the one that needs the least explanation.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.


## 1.2 Clarity, simplicity, and layout

The right type of chart is not enough: a chart can be correct and unreadable. This section gives the moves that turn a "correct" chart into a **clear** one: removing, ordering, naming, titling, aligning, comparing, adapting to the room. It ends with a complete redesign, step by step, of the chart the owner did not understand.

### 1.2.1 Removing what says nothing

Every element of a chart asks the eye for a small effort: a line, a color, a legend, a grid. When the element **carries information**, the effort is worth it. When it carries none, it merely competes with the elements that matter. This is sometimes called the **data-ink ratio**: the share of the ink (of the pixels) that draws data, out of all the ink used.

Let us look at the starting chart, the one you sent without reworking it, on the website's conversion rate by traffic source:

![Five states of the same chart: the draft, then sorting, one accent color, direct labels with neither grid nor axis, and finally the title that states the conclusion. Figure built with matplotlib from the 2025 web sessions (simulated data).](figures/ch01-steps.png)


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


The two lines are identical. But on the left, the reader has to hunt for the information: where is the bump? How big is it? Why show it? On the right, she is told: from \$73 thousand in February to \$184 thousand in December, that is, **2.5 times** as much, and the last two months make up a quarter of the year (24.7%). She may disagree, but she knows **what you are claiming**.

A recipe for a headline title: **a subject, a verb, a number, a comparison**. "Monthly revenue (subject) is multiplied (verb) by 2.5 (number) between February and December (comparison)." Put the secondary information (period, unit, method) in a smaller **subtitle**, in gray, and the **source** at the foot of the chart.

> ⚠️ **Pitfall.** A headline title is a **commitment**: it must be true, and the chart must show it. "Sales collapse" above a two percent drop is a lie; "Sales fall by 2%" is information. The title is not the place to exaggerate.

**Annotating what you know.** A chart can also carry **annotations**: a short phrase, in the right place, that explains a dip or a bump. Here is the shop's daily revenue over eleven weeks of 2025, without and then with annotations.

![Daily revenue from March 1 to May 15, 2025: on the left without annotation, with unexplained dips; on the right with the two known events (a three-day website outage, a two-day exceptional closure). Figure built with matplotlib from the series "with incidents" (simulated data).](figures/ch01-annotation.png)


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


On the left, it is hard to tell which line is which, and several lines merge. On the right, each panel tells a simple story:

- **Garden** peaks in July (\$56.7 thousand) and comes back down;
- **Décor** stays between \$13 and \$28 thousand from January to November, then **more than doubles** between November and December (\$60.9 thousand, or 2.2 times November);
- **Home**, **Cookware**, **Bath**, and **Stationery** rise at the end of the year, with Stationery staying below \$8 thousand a month.

Three rules for successful small multiples: the **same scale** in every panel (otherwise you compare slopes that do not have the same unit, see 1.4.3); a meaningful **order** of the panels (by value, by season, not at random: here, by annual revenue); and the **other series in gray** in each panel, so that the reader sees where each one stands relative to the others.

### 1.2.6 Thinking about the room: legibility on a projection screen

A chart designed on an office screen is often unreadable once projected in a meeting room or shrunk to fit on a slide. There are two reasons: **distance** (people read from afar) and **shrinking** (the size of the characters decreases with that of the figure).

![The same chart with 6.5-point fonts (left) and 12-point fonts (right): from the back of a room, the left-hand version is lost; the right-hand one holds up better, but it still falls short of the 18 points recommended for a slide. Figure built with matplotlib from the website's conversion rate by source (simulated data).](figures/ch01-projection.png)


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


## 1.3 ➕ Color theory, accessibility, and design systems for dashboards

Color is the most powerful and the most misused tool in visualization: it catches the eye before anything else, and it is not read in the same way by everyone. This section presents three families of palettes, the rule "one color, one meaning", the **simulation of color blindness**, and the **calculation of contrast**, then shows how to gather these decisions in a **design page** that applies to all of a company's dashboards. The section is optional if you only want to make a decent chart, but essential if you build dashboards that other people will read every day.

### 1.3.1 Three families of palettes

You do not use the same palette for **categories**, for **ordered quantities**, and for **gaps around a center**.

![Three families of palettes: qualitative (unordered categories), sequential (from low to high, here 2025 revenue by category and by month in \$ thousand), and diverging (a variance from a budget, centered on zero: blue is above budget, red below). Figure built with matplotlib (simulated data).](figures/ch01-palettes.png)


- **Qualitative** (left panel): **clearly distinct** hues, with no order among them, for **categories**. Six hues at most: beyond that, the eye can no longer tell them apart and the reader has to check the legend (group categories instead, or switch to small multiples, section 1.2.5). Here the bars are already named by the axis: the colors are only there to show the palette, and in a report a single hue would do (1.2.1).
- **Sequential** (middle): **one hue**, from light to dark, for an **ordered quantity** (from low to high). The values here range from \$2.9 thousand (Stationery in July) to \$60.9 thousand (Décor in December). Dark means "a lot", without exception.
- **Diverging** (right): two hues on either side of a **neutral center**, for a **gap to a reference**. The reference here is the budget: out of seventy-two cells (six categories, twelve months), twenty-two are **below** budget (in red), the others above (in blue). Three cells, including the most extreme (+32.4%, Garden in October), exceed the scale's ±25% limit: beyond it, every cell has the same shade, which is what the pointed end of the color bar signals.

Here are three classic mistakes to avoid:

- Using a **qualitative** palette (a rainbow) for a quantity: the eye reads **categories** where there is a continuum, and believes it sees sharp boundaries where there are none.
- Using a **sequential** palette for a gap: the center ("on budget") becomes an arbitrary color in the middle of the scale.
- Placing the **center** of a diverging palette anywhere other than on the neutral value: zero must be light gray, not pale blue.

> 💡 **Intuition.** Choosing a palette means answering the question: "*what should the color say?*" Distinct categories? An intensity? One side of a threshold? The answer decides the family.

### 1.3.2 One color, one meaning (and only one)

Within a set of charts, a color must always **mean the same thing**: if blue stands for the "Shop" channel in one chart, it does not stand for "budget" in the next. Without this discipline, the reader has to reread the legend of every figure, which is exactly what the colors were supposed to spare them.

A few simple conventions:

- one **main color** (here, blue) for the element of the message; **gray** for the context;
- one **alert color** (red) reserved for what is unfavorable, and one **success color** (aqua) for what is favorable. Use them **sparingly**: a dashboard where everything is red or green no longer signals anything;
- never a supposedly universal **cultural meaning**: red is "bad" only in contexts where that has been agreed, and the same goes for green being "good";
- the **same color** for the same category **throughout the document** (the shop is always blue, the website always orange).

> ⚠️ **Pitfall.** "Red for losses, green for gains" seems obvious. It is not readable by everyone (1.3.3), nor always right: a drop in returns is **good** news. Saying in words what the color means ("below budget", "above") is better than assuming it will be understood.

### 1.3.3 Color blindness: simulate instead of assuming

"Color blindness" refers to a family of differences in color vision. The most common form is a difficulty in telling **red** from **green** (among people of Northern European ancestry, about one man in twelve and one woman in two hundred; it is less common in most other populations). Its two main types, in their complete form, are **protanopia** (no sensitivity to red) and **deuteranopia** (no sensitivity to green); much rarer, **tritanopia** concerns blue and yellow.

There is no need to guess what these people see: you can **compute** it. Each type of vision corresponds to a **3 × 3 matrix** that transforms the original colors into perceived colors. The matrices used here were published in 2009 by Machado and his colleagues; we first convert the sRGB color into linear light intensities, multiply by the matrix, then go back to sRGB.

```python
import numpy as np
from matplotlib.colors import to_rgb
M_DEUT = np.array([[0.367322, 0.860646, -0.227968],        # deuteranopia (severity 1.0)
                   [0.280085, 0.672501, 0.047413],
                   [-0.011820, 0.042940, 0.968881]])
def deut_view(color):
    v = np.array(to_rgb(color))
    lin = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)    # sRGB -> linear
    o = np.clip(M_DEUT @ lin, 0, 1)
    return np.where(o <= 0.0031308, 12.92 * o, 1.055 * o ** (1 / 2.4) - 0.055)
red, green = "#d62728", "#2ca02c"
dist = lambda a, b: round(float(np.linalg.norm((np.array(a) - np.array(b)) * 255)))
print("red-green distance, typical vision:", dist(to_rgb(red), to_rgb(green)))
print("red-green distance, deuteranopia  :", dist(deut_view(red), deut_view(green)))
```
<!--output-->
```text
red-green distance, typical vision: 209
red-green distance, deuteranopia  : 30
```

The "distance" here is the length of the segment between two colors in red-green-blue space (from 0 to 442): it is only a rough guide, but the order of magnitude speaks for itself. The classic red and green, which are **209** apart for typical vision, drop to **30** in deuteranopia: they become two browns that are almost impossible to tell apart.

![The same bars seen by different people. Top row: the classic "red-green" palette; bottom row: the book's palette. Columns: typical vision, protanopia, deuteranopia, tritanopia, grayscale (black-and-white printing). Simulation computed with matplotlib.](figures/ch01-color-blindness.png)


The top row shows the result: in protanopia and deuteranopia, the first four bars of the "red-green" palette are reduced to shades of olive and brown. In grayscale, which is also what happens to a page printed in black and white, red and green have almost the same **lightness** (a ratio of only 1.48): they can hardly be told apart either. The book's palette, at the bottom, does better on hues: blue stays blue, and orange becomes an ocher that is quite distinct from it in protanopia and deuteranopia. It is not perfect for all that: orange and red, already close for typical vision (distance 38), become even closer in deuteranopia (31), and in grayscale blue and red (lightness ratio of 1.12), like orange and aqua (1.14), are almost identical. **This is why the palette is never enough**: bars carry their names, and series their labels.

The rules that follow from this are simple:

1. **Never let color alone carry the information.** Back up the color with a **label** (the name of the channel at the end of the line), a **symbol** (▲ ▼), a marker **shape**, or a **pattern** (hatching, solid and dashed lines).
2. **Vary the lightness**, not just the hue: a light color and a dark one can be told apart in every form of vision.
3. **Avoid the red-green pair** for opposing categories. If the convention of the trade imposes it (favorable/unfavorable), add the sign (+ and −) or a word.
4. **Test**: simulate the three forms before publishing a chart or a dashboard, just as you check the spelling.

> ✅ **Key takeaways.** A chart must remain readable **without color** (in black and white, or for a person who confuses red and green). Color reinforces the information; it is not its only carrier.

### 1.3.4 Contrast can be computed

Light gray text on a white background tires the eye and becomes unreadable on a projection screen. Rather than judging "by eye", we measure the **contrast ratio** between two colors, with the formula published in the Web Content Accessibility Guidelines (WCAG). It starts from the **relative luminance** of a color, which measures how much light it gives off, with a different weight for each primary (the eye is more sensitive to green than to blue):

$$L = 0.2126\,R + 0.7152\,G + 0.0722\,B \qquad\text{(after conversion to linear intensities)}$$

The contrast ratio between two colors with luminances $L_1 \ge L_2$ is then $(L_1 + 0.05)\,/\,(L_2 + 0.05)$. It ranges from **1** (two identical colors) to **21** (black on white). The guidelines ask for at least **4.5:1** for body text, and **3:1** for large text (18 points, or 14 points in bold) and for the graphical elements needed to understand the content (bars, lines, icons).

```python
def rel_lum(c):
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
def contrast_ratio(c1, c2):
    a, b = sorted([rel_lum(c1), rel_lum(c2)], reverse=True)
    return (a + 0.05) / (b + 0.05)
print("black on white:", round(contrast_ratio((0, 0, 0), (1, 1, 1)), 1))
print("the book's blue on white:", round(contrast_ratio(to_rgb("#2a78d6"), (1, 1, 1)), 1))
```
<!--output-->
```text
black on white: 21.0
the book's blue on white: 4.4
```

Black on white reaches the maximum (21:1), as expected. The book's blue on white gives 4.4:1, **just below** the 4.5 threshold for body text. You can use it for large titles, lines, and bars, not for a paragraph in small type.

![Contrast ratio of eight color combinations, computed with the formula of the accessibility guidelines: only the dark texts reach 4.5:1; aqua (2.7:1) and a gray that is too light (1.7:1) are insufficient. Figure built with matplotlib.](figures/ch01-contrast.png)


The figure applies the formula to the book's colors, on its light background. The main text (19.2:1) and the secondary text (7.7:1) pass easily. The gray of the tick labels (3.5:1) is suitable only for large elements: this is a deliberate choice, because we want tick labels to be **barely noticed**. Blue (4.3:1) and orange (3.1:1) are suitable for lines and large titles, not for body text. Aqua (2.7:1) is **insufficient** for writing, and even falls short of the 3:1 asked of graphical elements: we keep it for surfaces (a bar, an area), always **backed up by a label**. That is why the colored titles and labels in this chapter's charts use darkened versions of the palette (5.2:1 for the dark aqua, 4.9:1 for the dark red), obtained as in application 1.7. Finally, a very light gray on white (1.7:1) is a classic of the "discreet text" that nobody reads.

> 🧭 **In practice.** Important numbers are written in **ink** (black or very dark gray), never in a light color. Color is there to point to an element, not to write in. And for text written **on** a color (a number inside a bar), compute the contrast of that pair too: white on the book's blue gives 4.4:1, acceptable for large text only.

### 1.3.5 One design page for all the dashboards

When a company produces dozens of dashboards, each one may end up with its own colors, its own fonts, its own way of naming "revenue" (before tax? with tax?). Readers who go from one to another have to **relearn** how to read every time. The answer fits on one page: the **design system** (or "data style guide"), which settles the choices of this section once and for all.

![One page of rules for the shop's dashboards: palette (with the meaning of each color), typography, grid, components (a KPI card, a chart card), and conventions. Mock-up drawn with matplotlib; it does not reproduce the interface of any tool.](figures/ch01-design-system.png)


The page in the figure has five headings:

1. **Palette**: five colors plus a gray, each with its **role** (main, to watch, favorable, secondary, unfavorable, context).
2. **Typography**: three or four sizes, with their use (page title, chart title that states the conclusion, text, source).
3. **Grid and spacing**: a margin, a gutter, a number of columns, a maximum number of visuals per page (six, here).
4. **Components**: the form of a KPI card (above: "Revenue with tax, 2025: \$1,325 thousand, +11.4% on 2024") and that of a chart card.
5. **Conventions**: "one title = one conclusion", "always the period, the unit, the source", "never color alone", unambiguous **names** ("revenue before tax" or "revenue with tax", never "revenue" alone), the format of numbers.

There are three benefits, from the most obvious to the most underrated: **consistency** (readers recognize at once what they are looking at), **speed** (colors are not debated again for every new dashboard), and **quality** (accessibility decisions are made **once**, by someone who has time to test them, rather than ten times, by someone in a hurry).

> 🧭 **In practice.** Keep the design page **next to the code or the file of the dashboard**, with a version number, and reread it before every new dashboard. Dashboard tools (chapter 2) let you save a palette and a theme to reuse them; the menus change from one version to the next: check your tool's documentation.

> ✅ **Key takeaways.** Three families of palettes for three uses; one color, one meaning; color is **never** alone; contrast can be **computed**; and all of this goes into a **design page** that you apply everywhere.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercises 1.7 and 1.8.


## 1.4 ➕ Common mistakes and misleading charts

A chart can mislead without a single number being false. All it takes is an axis that does not start at zero, a well-chosen period, or two adjusted scales for the reader to draw a conclusion that the data do not support. This section presents **ten pitfalls**. Each is shown by a chart that misleads, then by its corrected version; and for each one we answer three questions, because that is how you measure how serious a mistake is: **who is misled, by what, with what consequence**.

One clarification before we start: most of these pitfalls are **unintentional**. We fall into them because the tool suggests it by default, because the chart "looked better" that way, or because we did not see what the reader would see. But the effect is the same, and so is the responsibility of the person who publishes.

> ⚠️ **The honesty rule.** If you like a chart **because it supports your message**, reread it as if you were trying to contradict it. The three questions of this section (who, what, what consequence) are there for that.

### 1.4.1 The truncated axis

**The pitfall.** A bar represents a value by its **length**. If the axis does not start at zero, the length no longer represents the value: it represents the **gap** to the value where the axis was cut. Revenue for 2023, 2024, and 2025 (\$1,139, \$1,189, and \$1,325 thousand) gives an example.

![On the left, the three annual revenue figures on bars whose axis is cut at \$1,100 thousand: 2025 looks almost six times as tall as 2023. On the right, the same bars with an axis at zero: +16% in two years. Figure built with matplotlib (simulated data).](figures/ch01-truncated-axis.png)


```python
t = F["t"]
visual = (t[2025] - 1100) / (t[2023] - 1100)        # heights of the bars if the axis starts at 1,100
actual = t[2025] / t[2023]
print(f"apparent height: x{visual:.1f}; actual ratio: x{actual:.2f} (+{(actual - 1) * 100:.0f}%)")
```
<!--output-->
```text
apparent height: x5.8; actual ratio: x1.16 (+16%)
```

With an axis cut at \$1,100 thousand, the bar for 2025 looks **5.8 times** as tall as the one for 2023; in reality, 2025 is only 16% higher. The chart on the right, starting at zero, tells the truth.

**Who is misled, by what, with what consequence?** *The owner, or the lender*, by the **length of the bars**, which suggests that the business has grown almost sixfold. *Consequence:* an investment or a hire decided on imaginary growth; and, when reality catches up with the enthusiasm, lasting damage to the trust in all of the analyst's charts.

**The fix.** For **bars**, the axis starts at zero, without exception. For a **line**, you may start elsewhere, provided that the axis is visible and that you are not trying to dramatize (if the gap is small, **say so** in the title: "+16% in two years").

### 1.4.2 Areas scaled by the wrong dimension, and 3D

**The pitfall.** When you represent a value by a circle, a square, or an icon, you have to decide what is proportional to the value: the **dimension** (radius, side) or the **area**. If you take the radius, a value three times as large gives a circle with **nine** times the area, and it is the area that the eye perceives.

![On the left, circles whose radius is proportional to the value (1, 2, 3): the one for value 3 looks nine times as big as the one for value 1. On the right, circles whose area is proportional to the value: the impression from 1 to 3 is respected. Diagram drawn with matplotlib.](figures/ch01-radius-area.png)


The same goes for **3D charts**: a bar in perspective can no longer be read against a grid, its height depends on the viewing angle, and the bars at the back are partly hidden. There is **no case** in which the 3D effect helps to read a number.

**Who is misled, by what, with what consequence?** *Any reader*, by the **area** and the **perspective**, which amplify large values. *Consequence:* gaps that are overestimated or ranked wrongly (the bar in front looks larger than the one behind, even when it is smaller).

**The fix.** Represent values by **length** (flat bars); if you absolutely must use circles (on a map), make the **area** proportional to the value, and add **number labels**. No 3D.

### 1.4.3 Different scales that make things look comparable when they are not

**The pitfall.** When you place two charts side by side, each with **its own axis**, they look equally large, even if one represents almost four times as much as the other. The monthly revenue of the shop and of social media in 2025 shows it.

![At the top, two lines (shop, social media), each with its own axis: the two variations seem to have the same magnitude. At the bottom, the same lines on the same axis from \$0 to \$85 thousand: the actual scale appears. Figure built with matplotlib (simulated data).](figures/ch01-scales.png)


At the top, the shop's line and the social media line both climb spectacularly, and you could believe they carry comparable weight. At the bottom, with a common axis, the shop reaches \$73.4 thousand in December and social media \$20.4 thousand: social media accounts for only **11.0%** of the year's revenue. We also see that, in relative terms, social media grows **more** from February to December (×3.7) than the shop (×2.2), but from a much lower level: both readings are true, and it is the common axis that allows us to hold them together.

**Who is misled, by what, with what consequence?** *A manager who compares channels*, by the **apparent equality** of charts with free axes. *Consequence:* an advertising budget split as if the two channels carried the same weight.

**The fix.** When you **compare**, put the series on **the same axis** (small multiples with a common scale, section 1.2.5). When you want to show the **shape** of a small-scale series, you may leave its axis free, but **say so** ("each chart has its own axis") and avoid placing the charts side by side as if they were comparable.

### 1.4.4 The dual axis

**The pitfall.** Two lines on a single chart, one read on the left (in \$ thousand), the other on the right (in number of orders): you can choose the two scales so that the lines **match** or, on the contrary, so that they diverge. With the monthly advertising spend and orders of 2025, here is what a "good" choice of scales gives.

![On the left, monthly ad spend (left axis, from \$0 to \$14 thousand) and the number of orders (right axis, from 0 to 2,000) in 2025: the two lines seem to move together, because the two scales were chosen for that. On the right, the scatter plot of the same twelve months: the relationship shows without any choice of scale. Figure built with matplotlib (simulated data).](figures/ch01-dual-axis.png)


The correlation between the two series over these twelve months is 0.80: it really exists. But the chart on the left **does not prove it**: the apparent agreement of the lines is the result of the scales chosen on the right (0 to 2,000) and on the left (0 to 14). With 0 to 3,000 on the right, the line for orders would be much flatter and would no longer look like the one for ad spend. The scatter plot on the right involves **no adjustment of one series to the other**: one point per month, ad spend on the horizontal axis, orders on the vertical axis.

**Who is misled, by what, with what consequence?** *Managers who read "advertising sells"*, by the **manufactured match** of two scales. *Consequence:* an advertising budget increased on the strength of a resemblance between lines that could have been obtained with many other pairs of series.

**The fix.** Two charts **one above the other** on the same time axis (one per series), or a scatter plot. If you use a dual axis in spite of everything, **color** each axis like its line and write the units; avoid adjusting the scales so that the lines touch. But correlation, even when real, is **not a cause**: see 1.4.7.

### 1.4.5 The cherry-picked period

**The pitfall.** "Sales have grown by 53% in three months." The sentence is based on **correct** numbers: monthly revenue goes from \$120 thousand in October to \$184 thousand in December 2025 (three months shown, two months apart). But on its own, it suggests that growth is accelerating.

![On the left, a line over three months only (October to December 2025), titled "Sales have grown by 53% in three months". On the right, three full years: the same rise happens again at the end of every year (orange zone); it is a season. Figure built with matplotlib (simulated data).](figures/ch01-cherry-picking.png)


Over three full years, the same rise from October to December is found every time: +53.0% in 2023, +54.7% in 2024, +53.1% in 2025. This is not an acceleration, it is the **season**. And by choosing other endpoints, you can also tell the opposite story: from January to February 2025, revenue falls by 19%, yet nobody would say that the shop is collapsing.

**Who is misled, by what, with what consequence?** *The lender or the owner*, by the **choice of endpoints**. *Consequence:* a forecast extrapolated from a seasonal slope (too much stock ordered for January, staff hired in December for a demand that will not last).

**The fix.** Show **at least one full cycle** (one more year than what you want to talk about), compare with the **same month of the previous year**, and say why you chose the period. An honest sentence is better than a flattering period: "December revenue is 17% higher than in December 2024."

### 1.4.6 Percentages without counts

**The pitfall.** A ranking of **rates** ("the most returned products") puts at the top products with **few sales**, because a small count makes a rate jump around. Take the returns on the lines sold through social media: 120 products, with an average return rate of 6.7%.

![On the left, the ranking of the six products with the highest return rate (from 19% to 14%), without their counts. On the right, the rate of each product against the number of lines sold, with the average (solid line) and the 95% limits (dashed lines): small counts spread out like a funnel. Figure built with matplotlib (simulated data).](figures/ch01-sample-sizes.png)


On the left, the ranking looks alarming: product 116 has **18.5%** of its sales returned, almost three times the average. But product 116 was sold only **27 times** through social media, and **5** of those lines were returned. One return more or less moves its rate by **3.7 points**. The "typical" (median) product has 64.5 lines sold; the six in the ranking have between 27 and 65.

To find out whether these rates are **too** high, we compare each rate with what chance alone would give for a count of that size: a limit around the average, which tightens as the count grows (the "funnel plot" on the right).

```python
p0 = F["ret_avg"] / 100                                  # average return rate on social media
g = F["ret_g"]
se = np.sqrt(p0 * (1 - p0) / g["n"])
for name, z in (("95%", 1.96), ("99.8%", 3.09)):
    above = int((g["rate"] / 100 > p0 + z * se).sum())
    print(f"products above the {name} limit: {above}")
print("expected by chance at 95%:", round(0.025 * len(g)))
```
<!--output-->
```text
products above the 95% limit: 6
products above the 99.8% limit: 0
expected by chance at 95%: 3
```


Six products exceed the 95% limit, against **three** expected by pure chance out of 120 products (about four with an exact calculation, because for small counts chance more easily produces high rates); none exceeds the 99.8% limit. So the right message is neither "these products are bad" nor "all is well": it is "**to watch**, with counts too small to conclude".

**Who is misled, by what, with what consequence?** *The purchasing manager*, by a **ranking of rates without counts**. *Consequence:* a product withdrawn from the catalog, or a supplier blamed, on the strength of five returns.

**The fix.** Always **give the count** next to the rate ("18.5% of 27 lines"), rank only the products with a minimum count, or draw a **funnel plot** that shows where chance is enough to explain the gap (intervals and small counts are covered in Volume III, chapters 2 and 4).

### 1.4.7 The suggested correlation

**The pitfall.** Two lines that rise together do not necessarily **cause** each other. Here are the shop's advertising spend and orders, month by month, over three years.

![On the left, the scatter plot of monthly ad spend and monthly orders over 36 months, titled "correlation 0.81". On the right, the same points with November-December in orange, March-May in blue, and the other months in gray: the season drives both advertising and sales. Figure built with matplotlib (simulated data).](figures/ch01-correlation.png)


Over 36 months, the correlation is **0.81**: strong. The figure on the right explains why it proves nothing: in November and December, the shop spends on average **\$12,214** a month on advertising, against **\$5,158** in the other months (2.4 times as much), and records **1,574** orders against **898** (1.8 times as many). The season pushes both up. If we remove November and December, the correlation drops to **0.16**: almost nothing. (This pitfall and the way to untangle it are covered in Volume III, chapters 2 and 3: here, remember that the **chart** must not suggest a cause that the analysis has not established.)

**Who is misled, by what, with what consequence?** *The owner*, by a **scatter plot or a title that mentions a correlation without putting it in perspective**. *Consequence:* doubling the advertising budget while counting on an effect that the season alone explained.

**The fix.** Color or separate by the hidden variable (the season), **compare within the same season**, and write the title with caution: "Ad spend and orders rise together at the end of the year, but the season is enough to explain it."

### 1.4.8 The nine-slice pie chart

**The pitfall.** Beyond four or five slices, a pie chart can no longer be read: the colors blur together, a legend, if there is one, forces the eye to go back and forth, and neighboring slices cannot be told apart. The 2025 revenue by city (20 fictional cities) is a textbook case.

![On the left, a nine-slice pie chart (the first eight cities and "other cities"): neighboring colors and angles blur together. On the right, the same shares as sorted bars, with "other cities" (30.4%) in gray. Figure built with matplotlib (simulated data).](figures/ch01-nine-slice-pie.png)


Two slices, City F (6.2%) and City G (6.0%), differ by only 0.2 points, or **0.8 degrees** of angle: nobody can separate them on a pie chart. On the bars, the order and the values are immediate. And the largest "slice" is that of the **other cities** (30.4%), which is a catch-all: we put it in gray, at the bottom, so that it is not mistaken for a city.

**Who is misled, by what, with what consequence?** *An area manager*, by too many colors and angles that are too close. *Consequence:* a wrong ranking of the cities, hence a misplaced sales priority.

**The fix.** Sorted bars, number labels, small categories grouped into a discreet "other", or a chart limited to the first eight.

### 1.4.9 Simpson's paradox in pictures

**The pitfall.** An overall average can say the opposite of every subgroup (this is Simpson's paradox, seen in Volume III, chapter 1). A chart that shows only the overall average misleads all the more because it is "simple". Average revenue per day, with and without a promotion, is an example.

![On the left, average revenue per day on days without a promotion (\$3,339) and on promotion days (\$3,300): promotions "bring in less". On the right, the same comparison month by month (January, June, July, November, the only months with promotions): promotions bring in more, every time. Figure built with matplotlib (simulated data).](figures/ch01-simpson.png)


```python
promo = F["promo_overall"]    # average revenue per day, without (0) and with (1) a promotion
by_month = F["promo_month"]   # same, for the months that have promotions
print(promo.round(0).to_string())
print(((by_month[1] / by_month[0] - 1) * 100).round(1).to_string())
```
<!--output-->
```text
promo_active
0    3339.0
1    3300.0
month
1     15.5
6      2.2
7      6.7
11    15.3
```

On the left, a promotion day brings in \$3,300 on average, or **1.2% less** than a day without a promotion (\$3,339). On the right, month by month, promotions bring in **more**: +15.5% in January, +2.2% in June, +6.7% in July, +15.3% in November. The explanation is a matter of **composition**: the 153 promotion days fall in January (63 days), June (21), July (42), and November (27), never in December, whereas the days **without** a promotion include the whole of December, the best month of the year (\$5,357 a day on average). The overall average compares days from different seasons.

**Who is misled, by what, with what consequence?** *The owner*, by an **overall average** presented without the season. *Consequence:* dropping promotions that really do raise revenue, for a reason that lies in the calendar. (Whether they also raise the **margin**, which the discounts eat into, is another question, covered in Volume III.)

**The fix.** Compare **like with like** (same month, same day of the week) and show it: the second chart is the right one.

### 1.4.10 The log scale that is not flagged

**The pitfall.** A log scale turns **ratios** into **equal distances**: going from 1 to 10 takes up as much room as going from 10 to 100. It is valuable for values that spread over several orders of magnitude (or for growth rates), but it **compresses** the gaps, and, used without saying so, it misleads. The 2025 revenue of the 120 products, from best to worst seller, gives the example.

![On the left, the 2025 revenue of each of the 120 products as bars on a linear scale: a few products dominate. On the right, the same chart on a log scale that is not flagged: the decline looks gentle and steady. Figure built with matplotlib (simulated data).](figures/ch01-log.png)


On the left, we see what is true: a few products dominate (the first brings in \$66.0 thousand, or **7.9 times** the median product), and ten products alone account for **29.1%** of revenue. On the right, the same series on a log scale, with no mention of it, looks like a steady slope: the gaps between products seem modest. What is more, a **bar** on a log scale no longer measures anything: its length depends on the arbitrary place where the axis is cut.

**Who is misled, by what, with what consequence?** *A nontechnical reader*, by a **scale they did not recognize**. *Consequence:* underestimating how concentrated revenue is, and therefore the risk of depending on a few products.

**The fix.** Use the log scale **only** for lines or points (never for bars), **write it** ("log scale") on the axis or in the title, and highlight the tick marks (1, 10, 100) that make it clear that one step is a factor of 10.

### 1.4.11 A checklist before publishing

To finish, here is the list to go through **before sending** a chart. Each row refers to one of this section's pitfalls.

| Pitfall | The question to ask |
|---|---|
| Truncated axis (1.4.1) | Do my bars start at zero? |
| Areas and 3D (1.4.2) | Is the quantity represented by a length, or by an area proportional to the value? |
| Different scales (1.4.3) | If I am comparing, are the axes common? If not, is it written? |
| Dual axis (1.4.4) | Were the two scales chosen with no ulterior motive? Would a scatter plot not be more honest? |
| Cherry-picked period (1.4.5) | Does my chart show at least one full cycle? |
| Percentages without counts (1.4.6) | Is the count visible next to the rate? |
| Suggested correlation (1.4.7) | Does a hidden variable (season, size, price) explain both lines? |
| Nine-slice pie chart (1.4.8) | More than four slices? Then use bars. |
| Simpson (1.4.9) | Does my average mix subgroups that are not comparable? |
| Log scale (1.4.10) | Is it written? Are my bars on a linear scale? |

> ✅ **Key takeaways.** A misleading chart is not a false chart: it is a **true chart that suggests a false conclusion**. For every chart, ask: *who could be misled, by what, with what consequence?* And always prefer the version that shows the counts, the full axis, the whole period, and a like-for-like comparison.

> 📒 **Practice.** Workbook, chapter 1: applications 1.8 and 1.9, exercises 1.9 to 1.14.


## Chapter 1 summary

You can now:

- **start from the reader's question** to choose the chart (compare, follow, break down, show a distribution, relate, explain a path, cross) rather than from the tool;
- **rank the encodings** by reading precision (position, length, angle, area, color) and make up for it with number labels every time you leave position or length;
- **tell the same data in four ways** and know which question each one answers;
- **avoid** crowded pie charts, dual axes, radar charts, 3D, and gauges, and replace them with bars, two charts one above the other, or a scatter plot;
- **remove, order, name, title, reread**: redraw a chart in five moves, with a **title that states the conclusion**, a single accent color, and direct labels;
- **compare with small multiples** on a common scale, and **annotate** what you know about the dips and the bumps;
- **adapt** the figure to the room (at least 18 points, few elements, thick lines);
- (optionally) **choose a palette** according to what the color has to say (categories, intensity, gap), never let color alone carry the information, **simulate color blindness**, and **compute contrast**;
- (optionally) **set it all down in a design page** that applies to every dashboard;
- (optionally) **recognize ten pitfalls** (truncated axis, areas and 3D, different scales, dual axis, cherry-picked period, percentages without counts, suggested correlation, nine-slice pie chart, Simpson in pictures, log scale that is not flagged) and ask of each one: *who is misled, by what, with what consequence?*

The following table sums up the chapter in six questions, to go through **before sending a chart**.

| Question | The answer we expect |
|---|---|
| **What question does the chart answer?** | One sentence, with the decision that follows. |
| **Which form?** | The one that answers this question with a position or a length (bars, line, scatter plot). |
| **What can be removed?** | Everything that says nothing: redundant legend, heavy grid, meaningless colors. |
| **What does the title say?** | The conclusion, with a number; the unit, the period, and the source at the foot. |
| **Who will not see it well?** | A color-blind person, an audience facing a projection screen, someone with a black-and-white printout: the chart stays readable. |
| **Who could be misled?** | Nobody: axis at zero, full period, visible counts, like-for-like comparison. |

The thread running through the chapter fits in one sentence: **a chart is an argument, and the reader must be able to read it, believe it, and challenge it**. What remains, in this volume, is to see **where to make** these charts: dashboard tools (chapter 2), programming in Python (chapter 3), then how to arrange them into a story (chapter 4) and how to present them (chapter 5).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.9 (choosing a form, pie chart versus bars, redrawing in five moves, titles and annotations, small multiples, simulating color blindness, contrasts of a palette, truncated axis and cherry-picked period, funnel plot of small counts) and exercises 1.1 to 1.14.
