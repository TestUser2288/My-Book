## 1.3 ➕ Color theory, accessibility, and design systems for dashboards

Color is the most powerful and the most misused tool in visualization: it catches the eye before anything else, and it is not read in the same way by everyone. This section presents three families of palettes, the rule "one color, one meaning", the **simulation of color blindness**, and the **calculation of contrast**, then shows how to gather these decisions in a **design page** that applies to all of a company's dashboards. The section is optional if you only want to make a decent chart, but essential if you build dashboards that other people will read every day.

### 1.3.1 Three families of palettes

You do not use the same palette for **categories**, for **ordered quantities**, and for **gaps around a center**.

![Three families of palettes: qualitative (unordered categories), sequential (from low to high, here 2025 revenue by category and by month in \$ thousand), and diverging (a variance from a budget, centered on zero: blue is above budget, red below). Figure built with matplotlib (simulated data).](figures/ch01-palettes.png)

```python hide
O.fig_palettes()
xc = O.load()["x"]
pv = xc[xc["year"] == 2025].pivot_table(index="category", columns="month", values="amount", aggfunc="sum") / 1000
assert round(pv.values.min(), 1) == 2.9 and round(pv.values.max(), 1) == 60.9
bud = O.load()["bud"]
bb = bud.pivot_table(index="category", columns="month", values=["revenue_budget", "revenue_actual"], aggfunc="sum")
va = (bb["revenue_actual"] / bb["revenue_budget"] - 1) * 100
assert round(bud["revenue_actual"].sum() / bud["revenue_budget"].sum() * 100 - 100, 1) == 3.6
assert (round(va.values.min(), 1), round(va.values.max(), 1), int((va.values < 0).sum()), va.size) == (-18.9, 32.4, 22, 72)
assert round(va.loc["Garden", 10], 1) == 32.4 and round(va.loc["Home", 1], 1) == 28.4 and round(va.loc["Bath", 4], 1) == 29.5 and int((va.values > 25).sum()) == 3
```
<!--output-->
```text
figure: ch01-palettes.png
```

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

```python hide
O.fig_color_blindness()
assert np.allclose(O.simulate(red, "Deuteranopia"), deut_view(red))
d_ty = float(np.linalg.norm((np.array(to_rgb(red)) - np.array(to_rgb(green))) * 255))
assert round(d_ty) == 209 and round(255 * 3 ** 0.5) == 442
assert round(O.contrast(red, green), 2) == 1.48
d = lambda name: round(float(np.linalg.norm((np.array(O.simulate(red, name)) - np.array(O.simulate(green, name))) * 255)))
assert [d(n) for n in ("Protanopia", "Deuteranopia")] == [89, 30]
dor = lambda name: round(float(np.linalg.norm((np.array(O.simulate(O.ORANGE, name)) - np.array(O.simulate(O.RED, name))) * 255)))
import itertools
lr = lambda a, b: round(O.contrast(a, b), 2)
assert (lr(O.BLUE, O.RED), lr(O.ORANGE, O.AQUA)) == (1.12, 1.14)
assert dor("Deuteranopia") == 31 and round(float(np.linalg.norm((np.array(to_rgb(O.ORANGE)) - np.array(to_rgb(O.RED))) * 255))) == 38
```
<!--output-->
```text
figure: ch01-color-blindness.png
```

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

```python hide
O.fig_contrast()
assert round(contrast_ratio((0, 0, 0), (1, 1, 1)), 1) == 21.0 and round(contrast_ratio(to_rgb("#2a78d6"), (1, 1, 1)), 1) == 4.4
assert abs(contrast_ratio(to_rgb("#2a78d6"), (1, 1, 1)) - O.contrast("#2a78d6", "#ffffff")) < 1e-9
r = lambda a, b: round(O.contrast(a, b), 1)
assert [r(O.INK, O.SURFACE), r(O.INK2, O.SURFACE), r(O.MUTED, O.SURFACE), r(O.BLUE, O.SURFACE), r(O.ORANGE, O.SURFACE), r(O.AQUA, O.SURFACE)] == [19.2, 7.7, 3.5, 4.3, 3.1, 2.7]
assert r("#ffffff", O.BLUE) == 4.4 and r("#c8c8c8", "#ffffff") == 1.7
assert r(O.AQUA_DARK, O.SURFACE) == 5.2 and r(O.RED_DARK, O.SURFACE) == 4.9
```
<!--output-->
```text
figure: ch01-contrast.png
```

The figure applies the formula to the book's colors, on its light background. The main text (19.2:1) and the secondary text (7.7:1) pass easily. The gray of the tick labels (3.5:1) is suitable only for large elements: this is a deliberate choice, because we want tick labels to be **barely noticed**. Blue (4.3:1) and orange (3.1:1) are suitable for lines and large titles, not for body text. Aqua (2.7:1) is **insufficient** for writing, and even falls short of the 3:1 asked of graphical elements: we keep it for surfaces (a bar, an area), always **backed up by a label**. That is why the colored titles and labels in this chapter's charts use darkened versions of the palette (5.2:1 for the dark aqua, 4.9:1 for the dark red), obtained as in application 1.7. Finally, a very light gray on white (1.7:1) is a classic of the "discreet text" that nobody reads.

> 🧭 **In practice.** Important numbers are written in **ink** (black or very dark gray), never in a light color. Color is there to point to an element, not to write in. And for text written **on** a color (a number inside a bar), compute the contrast of that pair too: white on the book's blue gives 4.4:1, acceptable for large text only.

### 1.3.5 One design page for all the dashboards

When a company produces dozens of dashboards, each one may end up with its own colors, its own fonts, its own way of naming "revenue" (before tax? with tax?). Readers who go from one to another have to **relearn** how to read every time. The answer fits on one page: the **design system** (or "data style guide"), which settles the choices of this section once and for all.

![One page of rules for the shop's dashboards: palette (with the meaning of each color), typography, grid, components (a KPI card, a chart card), and conventions. Mock-up drawn with matplotlib; it does not reproduce the interface of any tool.](figures/ch01-design-system.png)

```python hide
O.fig_design_system()
assert round(F["t"][2025]) == 1325 and round((F["t"][2025] / F["t"][2024] - 1) * 100, 1) == 11.4
```
<!--output-->
```text
figure: ch01-design-system.png
```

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
