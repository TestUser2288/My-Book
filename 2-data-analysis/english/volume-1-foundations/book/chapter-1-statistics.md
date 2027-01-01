# Chapter 1: Statistics Essentials

> "A number without context is an opinion passing itself off as a fact."

It is your second week at the shop. The owner puts their head around your office door, holding a handwritten table:

"Our average order value is **\$100**. Is that a good number?"

You open your mouth to say "yes" or "no", and you stop. Good **compared with what**? With last year, with what the competition does, with what it would take to cover the costs? And above all: is this "\$100" an amount that **many customers really spend**, or the result of a few large orders that pull the average up? Both situations give the same number, and yet they call for very different decisions.

This chapter gives you the **vocabulary** to answer this kind of question. The statistics you will meet here is not "heavy mathematics": it is a small number of ideas that come back in every analysis, and that you need to have **at your fingertips** before you open Excel, write an SQL query, or start a notebook.

## The path through this chapter

The **core path** has four sections, each of which answers one of the owner's questions:

- **1.1 Descriptive statistics**: *how do we sum up thousands of orders in a few honest numbers?* The center (mean, median), the spread (standard deviation, quartiles), the shape (skewness, outliers), and the averages that mislead.
- **1.2 Distributions and the normal curve**: *what shape do the things we observe take?* Counting returns and orders, measuring ages and amounts: a few "distributions" are enough to describe most situations.
- **1.3 Sampling and sampling error**: *if I observe only some of the customers, how far off can my number be?* The confidence interval, the sample size, and the biases that no sample size can fix.
- **1.4 Correlation and causation**: *sales go up when advertising goes up: is it advertising that makes them go up?* Measuring a relationship, then learning not to jump to a conclusion.

An optional section (➕) completes the chapter: **1.5 Everyday business math**, with percentages, growth rates, weighted averages, margins, and rounding, that is, the calculations you will do **every day**.

> 🧭 **How to read this chapter.** Every idea follows the same rhythm: a concrete **question**, a **small example worked by hand** (on a few rows, so that you can see what is going on), the **formula** explained, then the **application to the shop's data**. Code is kept to the bare minimum: what matters is understanding what you are computing. The exercises and the applications to redo yourself are in the **workbook**, pointed to by the 📒 symbol at the end of each section.

## The chapter's data

> 📦 **The data.** The whole volume relies on the **simulated** data of the shop (the generator is in `build/shop_data_a1.py`): a small home and decoration retailer, with **6 categories** and **120 products**, three sales channels (`Shop`, `Website`, `Social`), and customers spread over twenty fictional cities ("City A" to "City T"). In this chapter, we use:
>
> - `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 order lines between January 2023 and December 2025;
> - `customers.csv`: 6,000 registered customers;
> - `returns.csv`: the lines that customers sent back;
> - `daily_activity.csv`: one row per day (orders, revenue, weather, promotion, advertising spend).
>
> Because the data are made up, we know the **truth** that generated them, and we will reveal it along the way: it is the only way to **check** that a statistical method really answers the question asked, something reality almost never allows.

An order is made of one or more **lines** (a product, a quantity, a price). The **order value** is the sum of the amounts of its lines: averaged over all orders, it gives what the owner calls the "average order value". Let us load the data and compute this first number.

```python
import pandas as pd
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
order_value = lines.groupby("order_id")["amount"].sum()     # one order = one or more lines
print(len(orders), "orders,", len(lines), "lines")
print("average order value:", round(order_value.mean(), 2), "$")
```
<!--output-->
```text
36395 orders, 83905 lines
average order value: 100.38 $
```


This average is correct, but it does not answer the owner's question yet. The four sections that follow explain why, and what you need to compute **on top of it**.


## 1.1 Descriptive statistics: center, spread, shape

Describing a dataset means answering three questions: **around which value** do the observations lie (the center), **how far** are they from one another (the spread), and **what does** their distribution **look like** (the shape: symmetric or stretched, with or without extreme values). These three families of numbers are the **descriptive statistics**. They prove nothing: they **summarize**. But a good summary prevents half of all analysis mistakes, and a bad one (an average on its own, for example) creates plenty of them.

### 1.1.1 Summarizing order values: the center

To keep the calculations readable, let us start with **just nine orders**: the first nine recorded in the physical shop on April 15, 2025. Their values, in dollars, in the order in which they came in:

$$9.69,\;\; 207.56,\;\; 132.37,\;\; 258.83,\;\; 66.75,\;\; 22.56,\;\; 50.27,\;\; 48.74,\;\; 128.25.$$

**The mean** (or average) is the total divided by the number of observations:

$$\bar x=\frac{1}{n}\sum_{i=1}^{n}x_i=\frac{925.02}{9}=102.78\text{ dollars}.$$

It is the amount each order would have if we **shared the total out equally**. It is also the balance point: if we placed the nine amounts along a ruler, the ruler would balance at \$102.78.

**The median** is the middle value once the observations are sorted in increasing order: half of the orders are below it, half above. Let us sort them:

$$9.69,\;\; 22.56,\;\; 48.74,\;\; 50.27,\;\; \mathbf{66.75},\;\; 128.25,\;\; 132.37,\;\; 207.56,\;\; 258.83.$$

With nine values, it is the fifth one: **\$66.75**. (With an even number of values, we average the two middle ones.)

The two summaries differ by **\$36**, and this gap is a piece of information: a few large orders (\$207.56 and \$258.83) **pull the mean up** without touching the median. If we removed the \$258.83 order, the mean would drop to \$83.3 and the median to \$58.5; if we replaced it with \$2,588.30 (a misplaced decimal point), the mean would shoot up to \$361.6, while the median would not move. The median is **robust** to extreme values; the mean is not.

> 💡 **Mean and median in one picture.** The mean is the **center of gravity** of the distribution: it takes into account how far away each value is. The median is the **center of position**: it only looks at the order of the values. When the distribution is stretched to one side, the mean lets itself be dragged to that side; the median stays in the middle of the observations.

Two other summaries of the center are often useful. **The mode** is the most frequent value: it makes sense for a variable that takes few values (the number of lines per order), not for a dollar amount where almost every value is different (we then use the **modal class** of a histogram instead). **The trimmed mean** removes a percentage of the values at each end before averaging: it is a compromise between the mean (sensitive to extremes) and the median (which ignores them all).

Let us look at these four summaries over the shop's 36,395 orders.

```python
from scipy.stats import trim_mean
print(order_value.agg(["mean", "median"]).round(2).to_dict())
print("trimmed mean (5% removed at each end):", round(trim_mean(order_value, 0.05), 2))
print("mode of the number of lines per order:", lines.groupby("order_id").size().mode()[0])
```
<!--output-->
```text
{'mean': 100.38, 'median': 79.8}
trimmed mean (5% removed at each end): 92.44
mode of the number of lines per order: 2
```


The gap between mean and median shows up again at full scale: **\$100.38** against **\$79.80**, that is, a \$21 difference. The trimmed mean (\$92.44) falls between the two. And the most telling fact is that **61% of orders are below the mean**: most of the orders the owner sees go by are smaller than the shop's "average order". As for the number of lines per order, it is most often **2** (this is the mode, reached by 35% of orders).

#### Which summary should you report?

No summary is good in itself: a summary is suited to the **question asked**.

| Question | Suitable summary | Why |
|---------------------------|----------------|---------------------------|
| How much does an order bring in **on average**, to forecast a month's revenue? | the **mean** | total = mean × number of orders; the mean preserves the total |
| What does a **typical** customer spend per order? | the **median** | it is not pulled up by the large orders |
| Above what amount is an order "large"? | a **percentile** (for example the 95th: \$254) | we want a threshold, not a center |
| What is the most common number of lines per order? | the **mode** | a variable with few values |

For the owner, the honest answer is therefore: "the average order value is \$100; **but** one order in two is below \$80, and the largest 10% of orders make up **28%** of revenue all by themselves". The mean is for forecasting, the median for describing. The two together say something that neither says alone.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.1.

### 1.1.2 Measuring spread

Two shops can have the same average order value of \$100: one with orders all between \$90 and \$110, the other with orders from \$5 to \$900. The center does not tell them apart. **Spread** measures how far the observations are from one another.

**The range** is the difference between the largest and the smallest value: $258.83-9.69=249.14$ dollars for our nine orders. Simple, but fragile: it depends on only two observations.

**The quartiles** cut the sorted observations into four equal parts. The first quartile $Q_1$ leaves 25% of the values below it, the third quartile $Q_3$ leaves 75%. With $n$ sorted values, the most common method (the one used by Excel's `QUARTILE.INC`, and by R and pandas by default) looks for the value at position $1+p\,(n-1)$, interpolating between two neighboring observations when the position is not a whole number. For $n=9$: $Q_1$ is at position $1+0.25\times8=3$, which gives **\$48.74**, and $Q_3$ at position $1+0.75\times8=7$, which gives **\$132.37**. **The interquartile range** (IQR) is $Q_3-Q_1=83.63$ dollars: it is the range of the middle 50% of values, unaffected by extremes.

**The variance and the standard deviation** measure the **typical** distance from the observations to the mean. We start from the deviations $x_i-\bar x$, square them (so that positive and negative deviations do not cancel out), add them up, and divide by $n-1$:

$$s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)^2,\qquad s=\sqrt{s^2}.$$

The calculation on our nine orders, with a mean of \$102.78:

| Order $x_i$ | Deviation $x_i-\bar x$ | Squared deviation |
|---:|---:|---:|
| 9.69 | −93.09 | 8,665.7 |
| 22.56 | −80.22 | 6,435.2 |
| 48.74 | −54.04 | 2,920.3 |
| 50.27 | −52.51 | 2,757.3 |
| 66.75 | −36.03 | 1,298.2 |
| 128.25 | 25.47 | 648.7 |
| 132.37 | 29.59 | 875.6 |
| 207.56 | 104.78 | 10,978.8 |
| 258.83 | 156.05 | 24,351.6 |
| **Sum** | 0 | **58,931.5** |

The deviations add up to 0 by construction (this is what defines the mean). The variance is $58{,}931.5/8\approx7{,}366.4$ (in squared dollars) and the standard deviation is $s=\sqrt{7{,}366.4}\approx\mathbf{85.83}$ dollars. The standard deviation is expressed in **the same unit** as the data, which makes it easy to interpret: an order is typically \$86 away from the mean.

> 💡 **Why divide by $n-1$ and not by $n$?** The deviations are measured from the mean **of the sample**, which is precisely the value that makes the sum of squared deviations as small as possible: they are automatically a little smaller than the deviations from the true (unknown) mean. Dividing by $n-1$ corrects this bias in the variance. We also say that, once the mean is known, **only $n-1$ deviations are free**: the last one follows from the others, since they add up to zero. With thousands of observations, the difference between $n$ and $n-1$ vanishes; with nine observations, it matters.

Finally, **the coefficient of variation** $\text{CV}=s/\bar x$ expresses the spread **relative** to the center. It lets you compare quantities with different units (order values in dollars and delivery times in days), provided they are positive and measured from a true zero: here, $85.83/102.78\approx0.84$.

Over all the orders:

```python
q1, q3 = order_value.quantile([0.25, 0.75])
print("quartiles:", round(q1, 2), round(q3, 2), "| interquartile range:", round(q3 - q1, 2))
print("standard deviation:", round(order_value.std(), 2), "| coefficient of variation:", round(order_value.std() / order_value.mean(), 2))
print("min and max:", order_value.min(), order_value.max())
```
<!--output-->
```text
quartiles: 42.9 135.4 | interquartile range: 92.5
standard deviation: 80.73 | coefficient of variation: 0.8
min and max: 2.32 987.9
```


The shop's order values have a standard deviation of **\$81** for a mean of \$100: a coefficient of variation of **0.80**, which is very high. The middle 50% of orders go from \$43 to \$135 (an IQR of \$92.50), while the smallest is worth \$2.32 and the largest \$988. There is a bit of everything, and that is why **the mean alone is a poor portrait** of the orders.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.2.

### 1.1.3 Shape: skewness, tails, and outliers

The third aspect of a distribution is its **shape**. Let us draw the order values.


![The values of the shop's orders. Left, the histogram (classes of \$20): the distribution is stretched to the right, and the mean (orange) is larger than the median (violet). Right, the box plot: the box goes from the first to the third quartile, the line inside it is the median, and the points above the whisker are the values that the 1.5 interquartile range rule calls "outliers".](figures/ch01-order-values.png)

The histogram has the typical look of amounts: a **peak on the left** (many small orders) and a **long tail on the right** (a few very large orders). We say that the distribution is **right-skewed**. The **box plot** sums up the same information: the box contains the middle half of the orders ($Q_1$ to $Q_3$), the thick line is the median, the whiskers extend to the farthest values that are not considered extreme, and the isolated points are the extremes.

We measure asymmetry with the **coefficient of skewness**, the average of the standardized deviations raised to the third power:

$$g_1=\frac{1}{n}\sum_{i=1}^{n}\left(\frac{x_i-\bar x}{s}\right)^3.$$

(In this basic version, $s$ is computed by dividing by $n$.) It is 0 for a symmetric distribution, positive when the tail is on the right, and negative when it is on the left. The **kurtosis** (here the "excess" kurtosis: 0 for a normal curve) measures the weight of the **tails**: it is large when there are more extreme values than a normal curve would predict. Excel (`SKEW`, `KURT`) and pandas use the same version, corrected for small samples.

```python
print("skewness:", round(order_value.skew(), 2), "| kurtosis (excess):", round(order_value.kurt(), 2))
```
<!--output-->
```text
skewness: 1.85 | kurtosis (excess): 5.8
```

#### Outliers: a rule, not a verdict

When is a value an "outlier"? **Tukey's** rule (the one that draws the whiskers) calls extreme any value lying more than **1.5 interquartile ranges** beyond the quartiles:

$$x<Q_1-1.5\times\text{IQR}\qquad\text{or}\qquad x>Q_3+1.5\times\text{IQR}.$$

For our nine orders, the upper bound is $132.37+1.5\times83.63\approx257.8$ dollars: the \$258.83 order exceeds it **by one dollar**. For all the orders together, the lower bound is negative (no order can be "too small") and the upper bound is:


135.40 + 1.5 × 92.50 = **\$274.15**. Beyond it, the rule flags **1,400 orders**, or 3.8% of the total; the skewness is **1.85** and the kurtosis **5.8**, which confirms a heavy right tail.

> ⚠️ **"Outlier" does not mean "wrong".** Tukey's rule flags **unusual** values, not errors. A \$700 order from a customer who is furnishing a living room is perfectly valid; a \$2,588.30 order because the decimal point slipped is a typing error. Faced with an extreme value, ask yourself **three questions, in this order**: is it an *error* (to be corrected or removed)? Is it a *legitimate but rare* case (to be kept, knowingly)? Or is it a case of **another kind** (a business order, a reseller) that deserves a separate analysis? We **never delete** a value just because it is large, and we always say what we did.

The **five-number summary** (minimum, $Q_1$, median, $Q_3$, maximum) is the most economical portrait of a distribution: 2.32, 42.90, 79.80, 135.40, 987.90. It shows the skewness at a glance: the median is closer to $Q_1$ than to $Q_3$, and the maximum is very far from $Q_3$.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.3.

### 1.1.4 When averages lie

An average is a simple calculation, which is what makes it dangerous: we compute it without thinking about **what it is averaging**. Two pitfalls come back again and again.

#### The average of averages

The owner asks: "What is the shop's return rate?" You have the rate of each of the three channels, computed on the lines sold in 2023-2025:

| Channel | Lines sold | Lines returned | Return rate |
|---|---:|---:|---:|
| Shop | 39,362 | 1,211 | 3.08% |
| Social | 9,071 | 605 | 6.67% |
| Website | 35,472 | 3,186 | 8.98% |

Averaging the three rates gives 6.24%. But the rate of **the whole business** is the total number of returns divided by the total number of lines: 5,002 / 83,905 = **5.96%**. The gap (0.28 percentage points) comes from the fact that the simple average treats the three channels **as equals**, although they do not carry the same weight: the `Shop` channel sells nearly half of the lines, and its rate is the lowest. **An average of percentages must be weighted** by the size of each group (this is the weighted average, detailed in section 1.5.3). The practical rule: **always go back to the totals** (returns and lines), never to the ratios.


#### Simpson's paradox

The second pitfall is more unsettling: **a pattern seen in the whole can be reversed in every subgroup**. Here is an example that is deliberately made up (the numbers do not come from the shop's data). The shop tested two email campaigns, A and B, on 1,500 customers each. We count the customers who bought something within the week, separating loyal customers (who hold a loyalty card) from new ones:

| | Campaign A | | Campaign B | |
|---|---:|---:|---:|---:|
| | sent | purchases | sent | purchases |
| Loyal customers | 1,200 | 240 (20%) | 300 | 66 (22%) |
| New customers | 300 | 15 (5%) | 1,200 | 78 (6.5%) |
| **Overall** | 1,500 | 255 (**17.0%**) | 1,500 | 144 (**9.6%**) |

In **each** group, campaign B converts better (22% against 20% for loyal customers, 6.5% against 5% for new ones). And yet, **overall**, A wins by a wide margin (17.0% against 9.6%). There is no calculation error: campaign B was sent mostly to new customers, who by nature buy much less. The **type of customer** is a **confounder**: it is linked both to the campaign received and to the result. To compare the campaigns fairly, let us give both the same mix, half loyal and half new: A would reach $(20+5)/2=12.5\%$ and B $(22+6.5)/2=14.25\%$. B is ahead, as in each group. (Whether such small gaps could be due to chance is another question, for section 1.3.)


The lesson is not "you should always split the data" (you can split forever and find anything you like), but: **before comparing groups, ask yourself whether they are comparable**. Sections 1.3 and 1.4 will come back to this question, which is at the heart of data analysis.

> ✅ **Key takeaways.** (1) The mean and the median answer different questions: the mean preserves the total, the median describes the typical case. (2) A center without a spread is not a summary. (3) An extreme value is a question, not an error. (4) An average of ratios is computed from the totals; a comparison of groups requires comparable groups.

> 📒 **Practice.** Workbook, chapter 1: application 1.2, exercises 1.4 and 1.5.

### 1.1.5 The same numbers in Excel and in R

A number that comes out of a single tool is a number that still needs checking. Let us see how to get the same summaries in **Excel** and in **R**, and why they agree.

In Excel, we type the nine order values in a column, and each summary is then a formula. Here is the sheet with its formulas; they were **checked by having LibreOffice Calc compute them**, and the drawing is a mock-up (it is not a screenshot of Excel).


![Mock-up of an Excel sheet: the nine order values in column A, and the summaries computed by formulas (columns C to E). The mock-up is drawn from the values computed by LibreOffice Calc: it is not a screenshot of Excel.](figures/ch01-excel-summary.png)

The results agree with the calculation by hand: \$102.78, \$66.75, \$48.74, \$132.37, \$85.83. Three remarks on reading them:

- `QUARTILE.INC` uses the "inclusive" interpolation seen above (position $1+p(n-1)$); there is also `QUARTILE.EXC` (position $p(n+1)$), which gives **other quartiles** on small datasets. Always state which version you are using.
- `STDEV.S` divides by $n-1$ (standard deviation of a sample); `STDEV.P` divides by $n$. On a sample, the first one is the one you need.
- `TRIMMEAN(range, proportion)` removes the stated proportion **in total** (half on each side) and rounds the number of removed values down to an even number: with 9 values and 0.25, we remove 2.25 → 2 values (the smallest and the largest); the trimmed mean in the sheet is therefore computed on 7 values.

In R, the same summaries take a few lines. Let us compute them on the orders of **the year 2025** (the same file, another tool):

```r
orders <- read.csv("data/orders.csv"); lines <- read.csv("data/order_lines.csv")
order_value <- tapply(lines$amount, lines$order_id, sum)
v25 <- order_value[as.character(orders$order_id[substr(orders$order_date, 1, 4) == "2025"])]
c(mean = mean(v25), median = median(v25), std_dev = sd(v25))
quantile(v25, c(0.25, 0.75))      # type 7: same method as pandas and QUARTILE.INC
```
<!--output-->
```text
     mean    median   std_dev 
102.32996  81.61500  82.32644 
   25%    75% 
 44.09 137.72 
```


In pandas, on the same 12,946 orders of 2025: mean **102.33**, median **81.62**, standard deviation **82.33**, quartiles 44.09 and 137.72. These are the numbers R has just printed (up to rounding in the display). That the three tools agree is not a formality: it is the first **cross-check**, which this book practices as often as it can. When two tools give two results, the difference is almost always a **convention** (inclusive or exclusive quartiles, $n$ or $n-1$) or **different data** (filtered rows, empty values), and you have to find it before you publish.

> 🧭 **In practice.** Excel to explore and share, SQL to query large volumes, Python or R to automate and reproduce: chapter 2 covers Excel, chapter 3 SQL, and chapter 4 Python and R. This volume teaches you to **move from one to another** while finding the same numbers.

> 📒 **Practice.** Workbook, chapter 1: application 1.3.


## 1.2 Distributions and the normal curve

Saying that the average order value is \$100 does not tell us **what share** of orders exceeds \$200. To answer this kind of question, we need to know how the values are spread out, that is, their **distribution**. This section presents the few distributions that are enough to describe most of what you meet in business: **counts** (returns, orders), **measurements** (ages), and **amounts**. It also teaches you to recognize when none of these models fits, which happens more often than people think.

### 1.2.1 What is a distribution?

A **distribution** describes **how often** each value (or each interval of values) appears. There are two large families:

- a **discrete** variable only takes isolated values (the number of lines in an order: 1, 2, 3…); its distribution is the list of the probabilities $P(X=k)$;
- a **continuous** variable takes every value in an interval (an order value in dollars, a temperature); we no longer speak of the probability of one exact value (it is zero) but of the probability of falling **within an interval**, which is the **area** under a curve called the **density**.

A histogram is the **observed** picture of a distribution; a theoretical distribution (binomial, Poisson, normal…) is a **model** of it, that is, a formula with one or two parameters that reproduces the shape. The model is handy: it lets us compute probabilities that cannot be read directly from the data (the probability of a rare event, for example), provided that **its assumptions hold**.

The simplest distribution is the **uniform** one: every value has the same probability. The minute at which an order is placed (from 0 to 59) is a good example: nothing sets 5:03 p.m. apart from 5:48 p.m. Orders fall in the first fifteen minutes of the hour with a frequency of 25.0%, very close to the 25% predicted by the uniform distribution ($15/60$).


### 1.2.2 Counting: the binomial and Poisson distributions

#### The binomial distribution: how many returns out of $n$ lines?

The owner wants to know whether a batch of **50 lines sold on the website** can contain 10 returns or more, which would be a warning sign. The website's return rate is 8.98%. Each line is returned or not (two outcomes), independently of the others, with the same probability $p$: this is the setup of the **binomial** distribution with parameters $n=50$ and $p=0.0898$.

The probability of getting exactly $k$ returns is

$$P(K=k)=\binom{n}{k}\,p^k\,(1-p)^{n-k},\qquad E(K)=np,\qquad \text{Var}(K)=np(1-p).$$

The coefficient $\binom nk=\frac{n!}{k!\,(n-k)!}$ counts the ways of choosing which lines are returned. Let us work out the two simplest cases by hand: **no return** ($k=0$), $P(K=0)=(1-p)^{50}=0.9102^{50}$, which is about 0.0091, or 0.9%; and the **expected** number of returns, $np=50\times0.0898=4.49$, with a standard deviation $\sqrt{np(1-p)}$ of 2.02. Getting 10 returns or more therefore means being more than two standard deviations away from the mean: a possible but rare event.

```python
from scipy.stats import binom
print("P(0 returns):", round(binom.pmf(0, 50, 0.0898), 4))
print("P(10 returns or more):", round(binom.sf(9, 50, 0.0898), 4))      # sf(9) = P(K > 9)
```
<!--output-->
```text
P(0 returns): 0.0091
P(10 returns or more): 0.0123
```

To **check** that the model describes the data well, we draw 50 website lines at random from the shop's data, 20,000 times, and count the returns. The left-hand chart below compares the observed frequencies with the probabilities of the model: they match almost perfectly. The observed frequency of "10 returns or more" is 1.24%, against 1.23% expected.


#### The Poisson distribution: how many extra lines in an order?

When we **count events in an interval** (a day, an order, an hour) and these events occur **independently** and at a constant average rate $\lambda$, we get the **Poisson** distribution:

$$P(N=k)=e^{-\lambda}\,\frac{\lambda^k}{k!},\qquad E(N)=\text{Var}(N)=\lambda.$$

Its signature is that **the variance equals the mean**. Let us check this on a simple case: the number of lines **beyond the first one** in an order (number of lines minus one). Its mean is 1.31 and its variance 1.31: two nearly equal numbers, which is a good sign. By hand, with $\lambda=1.3$: $P(N=0)=e^{-1.3}\approx0.273$, $P(N=1)=1.3\,e^{-1.3}\approx0.354$, $P(N=2)=\frac{1.3^2}{2}e^{-1.3}\approx0.230$. The right-hand chart compares the observed frequencies with the Poisson distribution: the agreement is excellent.


![Two counting distributions against the shop's data. Left: the number of returns in a batch of 50 website lines (blue bars: 20,000 draws from the data; orange dots: binomial distribution). Right: the number of extra lines in an order (bars: observed frequencies; dots: Poisson distribution with the same mean).](figures/ch01-counts.png)

#### When the Poisson distribution no longer fits

Let us now apply the same distribution to a related quantity, the **number of orders per day**. The mean is 33.2 orders, but the variance is 169: **5.1 times** the mean. This is no longer Poisson. The reason is that the days are not comparable: a Saturday in December, just before the holidays, has nothing in common with a Tuesday in August. The Poisson distribution assumes a **constant rate**; here, the rate changes every day, and mixing different rates **inflates the variance**.

If we restrict ourselves to **comparable** days (the Tuesdays without promotion in September and October, over three years), the variance/mean ratio falls to 1.3, much closer to 1 (it stays a little above, because business grows from year to year; and with only 27 days, the estimate itself is noisy). The lesson is a general one: **a model is valid only where its assumptions hold**, and comparing the variance with the mean is a quick test for the Poisson distribution.


### 1.2.3 The normal curve

The **normal** distribution (or Gaussian distribution, the "bell curve") is the most famous of all. It is described by two parameters: the **mean** $\mu$ (the center of the bell) and the **standard deviation** $\sigma$ (its width). Its density is

$$f(x)=\frac{1}{\sigma\sqrt{2\pi}}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right).$$

There is no need to memorize the formula. What you should remember is **three properties**: the curve is **symmetric** around $\mu$; it is **entirely determined** by $\mu$ and $\sigma$; and it follows the **68-95-99.7** rule:

- about **68%** of the values lie within **1 standard deviation** of the mean;
- about **95%** within **2 standard deviations**;
- about **99.7%** within **3 standard deviations**.

The age of the shop's customers is an example. Over the 6,000 customers, the mean age is 43.3 years and the standard deviation 13.7 years. The rule predicts 68% of customers between 30 and 57 years old; we observe **66.3%**. Within two standard deviations (from 16 to 71) we observe **97.4%** (predicted: 95%), and within three, **99.8%** (predicted: 99.7%). The agreement is good: age is roughly normal here. (The isolated peak at age 18, visible in the figure, is an artifact of the simulation: "younger" customers were brought up to 18. In real data, such a peak signals a **cutoff** or a default value, and deserves a check.)


![The age of customers (histogram, gray outline) and the normal curve with the same mean and the same standard deviation (orange). The three blue areas correspond to ±1, ±2, and ±3 standard deviations: under the normal curve, they contain about 68%, 95%, and 99.7% of the values.](figures/ch01-normal.png)

#### The $z$-score: measuring in standard deviations

How can we say that a 70-year-old customer is "very old" for this customer base? By placing them **relative to the mean, in number of standard deviations**. This is the **$z$-score**:

$$z=\frac{x-\mu}{\sigma}.$$

For age 70: z = (70 − 43.3) / 13.7 ≈ 1.95.

A score of 1.95 means that the customer is almost two standard deviations **above** the mean. Normal distribution tables (or the Excel formula `=NORM.S.DIST(1.95,TRUE)`, where `TRUE` asks for the cumulative probability) give the probability of being below a given $z$-score: for $z=1.95$, **97.4%** (this is the customer's **percentile**). About **2.5%** of customers should therefore be 70 or older if age were exactly normal; we observe **3.1%**. The $z$-score has a precious advantage: it lets us **compare quantities with different units** (an order of \$250 and an age of 70) by bringing them to the same scale.

> 💡 **Why is the normal curve everywhere?** When we **add up** (or average) many small independent influences, the result is approximately normal, even if each influence is not. This is what the **central limit theorem** establishes, and section 1.3 illustrates it. That is why repeated measurement errors, or the heights of adults of the same sex, often follow a bell curve, and why the **means** of large enough samples are approximately normal, almost whatever the shape of the original data. (The ages of our customers form a bell because the simulation was built that way; in a real population, ages often do not.)

### 1.2.4 When the normal curve does not fit

Order values, on the other hand, are **not** normal: as we saw, their histogram is stretched to the right (skewness 1.85). A normal model fitted to these orders would predict **negative** order values. How can we **check** this other than "by eye"? With a **quantile-quantile plot** (Q-Q plot). We compare each quantile of the data with the corresponding quantile of the normal distribution: if the data are normal, the points line up along a straight line; a bend reveals the departure.


![Quantile-quantile plots. Left, the order values: the points clearly leave the line (the right tail is much longer than that of a normal distribution). Right, their logarithm: the alignment is much better, but not perfect (at both ends the points fall below the line: there are more very small orders, and fewer very large ones, than a normal distribution of the logarithm predicts).](figures/ch01-qq.png)

The order values form a very clear curve (correlation with the line of 0.925); their **logarithm** lines up much better (0.986). When the logarithm of a variable is roughly normal, the variable is called **log-normal**: this is the typical case of amounts, incomes, and company sizes, which result from **multiplying** effects (a price times a quantity, times a discount…) rather than adding them. The normal model would predict 11% of negative orders, which is absurd; the log-normal model cannot. Yet the plot shows that the log-normal is itself **only an approximation** (remaining skewness of −0.71): very small orders are more numerous than the model predicts (1.2% of orders are below \$5, against 0.1% predicted), and very large ones less numerous.

What should you do with a variable that is not normal? Three approaches are common. You can **transform** it (the logarithm) to get back to a bell. You can **change the summary**: median and percentiles instead of mean and standard deviation, which assumes no particular shape. Or you can **assume nothing** and let the data speak (simulation, so-called "nonparametric" methods). What matters is **not to apply** a 68-95-99.7 rule **by reflex** to a variable that is not bell-shaped.

#### Which distribution for which phenomenon?

| Phenomenon in the shop | Plausible distribution | Parameters | What to check |
|------------------|------------------------|------------------------|------------------|
| Minute of an order | uniform | none | equal frequencies |
| Returns among $n$ lines | binomial | $n$, $p$ (9.0% for the website) | independence, constant $p$ |
| Extra lines per order | Poisson | $\lambda$ (1.3) | variance ≈ mean |
| Orders per day | Poisson **within a homogeneous group of days** | a varying $\lambda$ | variance ≈ mean within the group |
| Age of customers | normal | $\mu$ (43 years), $\sigma$ (14 years) | Q-Q plot, symmetry |
| Value of an order | skewed; log-normal as a first approximation | mean and standard deviation of the logarithm | Q-Q plot of the logarithm |

> ✅ **Key takeaways.** (1) A theoretical distribution is a model of the shape of the data; it lets you compute probabilities, **if its assumptions hold**. (2) Binomial to count successes out of $n$ trials, Poisson to count events in an interval (variance = mean). (3) The normal curve is described by $\mu$ and $\sigma$; the $z$-score measures in standard deviations; the 68-95-99.7 rule only makes sense for a bell-shaped variable. (4) Amounts are skewed: take the logarithm, or summarize with the median and percentiles; check with a Q-Q plot.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 and 1.7.


## 1.3 Sampling and sampling error

Almost every analysis rests on a **sample**: some of the customers, some of the orders, some of the answers to a survey, from which we want to draw a conclusion about **the whole**. The owner asks: "You looked at 100 orders and found an average of \$98: could the real number be \$110?" To answer, we need to know how far a number computed on a part can be from the "true" number. That is the subject of this section: **quantifying the error due to the luck of the draw**, then recognizing the errors that chance does not explain.

### 1.3.1 Population, sample, parameter, statistic

Four words are enough for everything that follows.

- The **population** is the whole we want to draw conclusions about (all the orders of 2025, all the shop's customers).
- The **sample** is the part actually observed, of size $n$.
- A **parameter** is a characteristic of the population (the mean $\mu$ of the 2025 order values), fixed but generally unknown.
- A **statistic** is a characteristic of the sample (the mean $\bar x$ of the 100 orders observed), known, but **which changes from one sample to the next**.

We use the statistic $\bar x$ to **estimate** the parameter $\mu$. The **sampling error** is the gap $\bar x-\mu$ due solely to the fact that we have not seen the whole population: another draw of 100 orders would have given another $\bar x$.

This shop has a luxury you will rarely have: all 12,946 orders of 2025 are in the file, and their average value is **\$102.33**. Here, for a question about 2025, there is therefore no sampling to do. We will nevertheless **pretend** that we can only see 100 orders, because it is the best way to watch the method at work: we know the exact answer, so we can judge the estimate. Two important remarks before we start:

- **A census is not the end of uncertainty.** The orders of 2025 are a complete population for describing 2025; they are **a sample** of what 2026 will be. As soon as we generalize to the future ("the average order value will be…"), we are back in a sampling situation.
- **"Population" is a choice made by the analyst**, not a given: if the question is about active customers, people who signed up years ago and never came back are not part of the population.

### 1.3.2 Sampling error in action

Let us simulate the work of an analyst who only sees 100 orders. We draw 100 orders of 2025 at random, compute their mean, and **start again 1,000 times**.

```python
import numpy as np
rng = np.random.default_rng(1)
ids25 = orders.loc[orders["order_date"] >= "2025-01-01", "order_id"]
pop = order_value.loc[ids25].values                 # the population: all the order values of 2025
means = [rng.choice(pop, 100, replace=False).mean() for _ in range(1000)]
print("mean of the means:", round(np.mean(means), 2), "| true mean:", round(pop.mean(), 2))
print("standard deviation of the means:", round(np.std(means), 2), "| σ/√n:", round(pop.std() / 10, 2))
```
<!--output-->
```text
mean of the means: 102.17 | true mean: 102.33
standard deviation of the means: 8.11 | σ/√n: 8.23
```


Three observations. First, **the 1,000 means are all over the place**: from \$79.5 to \$132.1, while the true mean is \$102.3. Second, they are **centered on the true value** (their mean is \$102.17): drawing at random creates no bias. Finally, their spread, called the **standard error**, is \$8.11: very close to $\sigma/\sqrt n$ (\$8.23). This is the central formula of this section:

$$\text{standard error of }\bar x=\frac{\sigma}{\sqrt n}.$$

The standard error tells us **how far the mean of a sample typically is from the true mean**. It decreases with the **square root** of $n$: to halve the error, you must **quadruple** the sample; to divide it by 10, you must multiply the sample by 100. Returns diminish fast. Here are the observed error and the predicted error for four sample sizes:

| Size $n$ | Observed standard error (1,000 draws) | $\sigma/\sqrt n$ |
|---:|---:|---:|
| 10 | \$25.4 | \$26.0 |
| 30 | \$14.8 | \$15.0 |
| 100 | \$8.3 | \$8.2 |
| 400 | \$4.1 | \$4.1 |


> 💡 **The law of large numbers.** As $n$ grows, $\bar x$ gets closer to $\mu$. This is what the standard error says: it tends to zero. In practice: the mean of 10 orders drawn at random is \$68.3, that of 100 orders \$98.1, that of 1,000 orders \$97.2, and that of all 12,946 orders \$102.3 (the approach is not steady: an occasional step back is normal). But the law does not say **how fast**: that is the job of the standard error. And it assumes a **random draw**: the *first* 1,000 orders of the year (in January, during the winter sales) have an average value of \$92.6, far from the truth. That is not a sample, it is a slice of the calendar.


#### The shape of the distribution of means: the central limit theorem

Order values themselves have a very skewed distribution. But let us look at the distribution of the **means** of several orders.


![The central limit theorem on the order values of 2025. Left, the distribution of a single order (very skewed). Then the distribution of the mean of 5, 30, and 200 orders, over 2,000 draws each: it becomes more and more symmetric and gets closer to the normal curve (orange) with mean μ and standard deviation σ/√n.](figures/ch01-clt.png)

With 5 orders, the distribution of the mean is still stretched to the right (skewness 0.88); with 30, it is already much less so (0.43); with 200, it hugs the normal curve (0.04). This is the **central limit theorem**: **the mean of a large number of independent observations approximately follows a normal distribution, whatever the shape of the original data**, with mean $\mu$ and standard deviation $\sigma/\sqrt n$. It is what justifies most of the confidence intervals and tests in the chapters that follow. In return, it requires $n$ to be large enough: the more skewed the original distribution, the more observations you need (a few dozen already give a decent approximation here; for amounts concentrated on a few big customers, you would need many more).

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercise 1.8.

### 1.3.3 The confidence interval of a mean

A mean alone is a **point** estimate: we cannot tell whether it is precise. A **confidence interval** (CI) adds a range to it. Since $\bar x$ is approximately normal, centered on $\mu$ with standard deviation $\sigma/\sqrt n$, 95% of samples give a mean within about **two standard errors** of the true value. Hence the interval:

$$\bar x\;\pm\;t\,\frac{s}{\sqrt n},$$

where $s$ is the standard deviation of the sample (we do not know $\sigma$) and $t$ is a coefficient (1.96 for a large $n$; a little more for a small $n$, from **Student's $t$ distribution**: 2.306 for $n=9$).

**By hand, on our nine orders** (mean \$102.78, standard deviation \$85.83): the standard error is $85.83/\sqrt9=28.61$ dollars and the margin of error $2.306\times28.61\approx65.97$ dollars, hence the interval **[\$36.8, \$168.8]**. It is **huge**, and that is as it should be: with nine widely spread orders, we know almost nothing about the true average order value. (With so few observations, and skewed ones at that, even the 95% level is only approximate.)

With a sample of **100 orders** of 2025, drawn at random:

```python
from tools_ch01 import mean_ci
sample = np.random.default_rng(12).choice(pop, 100, replace=False)
low, high = mean_ci(sample)
print("mean:", round(sample.mean(), 2), "| 95% CI: [", round(low, 1), ",", round(high, 1), "]")
```
<!--output-->
```text
mean: 110.94 | 95% CI: [ 92.9 , 129.0 ]
```


We found \$110.9 with a standard deviation of \$91.1; the 95% interval is [\$92.9, \$129.0], with a **half-width of \$18.1**. The true mean (\$102.3) is indeed inside the interval. So the owner can be told: with 100 orders, the average order value is known to within about **plus or minus \$18**, or 16%. With an observed average of \$98 and the same precision, "\$110" would therefore not be ruled out: it would lie inside the interval.

#### What does "95%" mean?

The "95%" does **not** describe the probability that $\mu$ is in *this* interval (once the interval is computed, $\mu$ is in it or it is not). It describes the **method**: if we repeated the sampling a great many times, **95% of the intervals built this way would contain** the true value. Let us check: we build 1,000 intervals from 1,000 samples of 100 orders.


![Forty 95% confidence intervals, each built on a different sample of 100 orders. The vertical line is the true mean; the blue intervals contain it, the red ones miss it.](figures/ch01-ci.png)

Of the 1,000 intervals, **94.2%** contain the true mean: 58 miss it, slightly more than the 50 expected. With 1,000 draws, a gap of this size can come from chance alone; the skewness of order values may also play a part, since the central limit theorem is only an approximation. Among the first 40, shown in the figure, the ones in red miss it: that is the **price** of a confidence level of 95% and not 100%. To aim for 99%, we widen the interval (coefficient 2.58 instead of 1.96); to get a narrower interval, we pay with a lower confidence level, or with a larger sample.

> ⚠️ **Three wrong readings to avoid.** (1) "There is a 95% chance that $\mu$ is in the interval": the randomness is in the sample, not in $\mu$. (2) "95% of orders are in the interval": the interval is about the **mean**, not about individual orders, which range from \$2 to \$988. (3) "Two overlapping intervals prove that there is no difference": it is subtler than that, and it is the subject of the tests in Volume III.

### 1.3.4 The confidence interval of a proportion

Many business questions are about a **proportion**: the return rate, the share of satisfied customers, the open rate of an email. The owner asks: "Out of 400 website lines, 36 were returned: is the rate 9%?" The observed figure is $\hat p=36/400=9.0\%$. Its standard error is

$$\text{standard error}(\hat p)=\sqrt{\frac{\hat p\,(1-\hat p)}{n}}=\sqrt{\frac{0.09\times0.91}{400}}\approx0.0143,$$

and the 95% interval is $\hat p\pm1.96\times0.0143$, that is, 9.0% ± 2.8 percentage points: **[6.2%, 11.8%]**. Even with 400 lines, the return rate is known only to within nearly three percentage points, which is a lot for a rate of 9%. Let us see what a draw of 400 lines from the data gives.

```python
from tools_ch01 import proportion_ci
web = lines.merge(orders[["order_id", "channel"]], on="order_id").query("channel == 'Website'")
returned = web["line_id"].isin(pd.read_csv("data/returns.csv")["line_id"]).values
draw = np.random.default_rng(8).choice(returned, 400, replace=False)
print("observed rate:", round(draw.mean(), 4), "| Wald CI:", np.round(proportion_ci(draw.sum(), 400), 4))
```
<!--output-->
```text
observed rate: 0.0975 | Wald CI: [0.0684 0.1266]
```


Of these 400 lines, 39 were returned: 9.75%, with an interval of [6.8%, 12.7%]. The return rate of the website as a whole is 8.98%. When the proportion is **close to 0 or 1**, or the sample is small, the "Wald" interval above (symmetric around $\hat p$) becomes unreliable (it can even drop below 0%); the **Wilson** interval, which is slightly asymmetric, gives [7.2%, 13.1%] here, and it is the one to prefer. Above all, remember the **order of magnitude**: for a proportion near 50%, the margin is about $1/\sqrt n$ (3 percentage points for $n=1{,}000$, 5 for $n=400$).


### 1.3.5 How many observations do you need?

Before a survey, one question dominates: **what sample size** do we need to reach a given precision? We turn the formulas around. For a **mean** and a desired margin of error $e$:

$$n=\left(\frac{1.96\,\sigma}{e}\right)^2.$$

We always round up to the next whole number. To know the average order value to within plus or minus \$5, with a standard deviation of \$82.3, we need $n=(1.96\times82.3/5)^2$, that is, **1,041 orders**. At ±\$10, we need a quarter of that: 261. For a **proportion** $p$ and a margin $e$:

$$n=\frac{1.96^2\;p\,(1-p)}{e^2}.$$

For a return rate of about 9%, known to within ±2 percentage points, we need $n=1.96^2\times0.09\times0.91/0.02^2$, that is, **787 lines**; within ±1 point, **3,147**. If we know nothing about $p$, we take the worst case, $p=0.5$ (where the product $p(1-p)$ is largest): ±3 points then require 1,068 respondents (1,067.1 before rounding up), the classic figure of opinion polls.


Two points of method. First, **these formulas assume a sample drawn at random from a population much larger** than the sample itself. When the sample is a sizable fraction of the population (say more than 5%), the error is smaller: we multiply it by the **finite population correction** $\sqrt{(N-n)/(N-1)}$. For 400 orders drawn from 12,946, it is 0.984 (negligible); for 5,000 orders, 0.78. Second, **precision has a cost that grows very fast**: going from ±\$10 to ±\$5 takes four times as many orders, and from ±\$5 to ±\$2.50 four times as many again. It often pays more to **draw a small sample well** than to enlarge a bad one, which brings us to the last question.


### 1.3.6 Biases, which size does not fix

Everything so far in this section measures the error due **to chance**. It disappears as $n$ grows. There is another kind of error, **bias**, which **never** disappears with size: it comes from the **way** the sample was put together, and a large biased sample simply gives a wrong answer **with great confidence**.

Here is an example from the shop. The owner wants to know: "**On average, how many orders does a customer place in three years?**" There are two ways to question the data:

- **Method A**: draw 300 customers at random from the list of the 6,000 registered customers and count their orders.
- **Method B**: draw 300 *orders* at random ("the customers we meet at the checkout") and count, for each one, the orders of its customer.

Method B seems natural ("we take people who buy"); but a customer who orders 40 times is **40 times as likely** to be met as a customer who orders only once. Loyal customers are overrepresented.


![Two ways of estimating the average number of orders per customer, with 1,000 samples of 300 each. Method A (blue), which draws customers from the list, is centered on the truth (black line). Method B (orange), which draws orders, is centered far above it: the bias does not depend on the size of the sample.](figures/ch01-bias.png)

The truth is **6.07 orders per customer** (counting the 1,194 registered customers who never ordered). Method A gives 6.06 on average, with a standard error of 0.44: no bias. Method B gives **15.88** on average, more than two and a half times the truth. And it is not a matter of size: with 3,000 orders drawn by method B, the 95% confidence interval becomes [15.6, 16.5], **very narrow and very wrong**. It is the perfect picture of being "precisely wrong".

The same mechanism is at work everywhere: the survey of customers who **agreed** to answer (the unhappy and the enthusiastic respond more than the indifferent), the analysis of customers who are **still active** (those who left are forgotten), the study of **success stories** only. Section 5.3 comes back to it in the context of surveys.

> ⚠️ **Sampling error, bias, measurement error: three different things.** **Sampling error** comes from the luck of the draw; it decreases as $1/\sqrt n$ and is quantified by the confidence interval. **Selection bias** comes from the way the sample is put together; it does not decrease with $n$ and does **not** show in the confidence interval. **Measurement error** comes from the way we observe (a typing error, a badly worded question, a faulty sensor); when it always pushes in the same direction, it too persists as $n$ grows. A narrow interval only guarantees that little is left to chance, **never** that there is no error.

> ✅ **Key takeaways.** (1) A sample statistic varies from one draw to the next; its standard deviation is the standard error, $\sigma/\sqrt n$ for a mean (to halve it, quadruple $n$). (2) The central limit theorem makes the mean approximately normal, hence the interval $\bar x\pm t\,s/\sqrt n$; "95%" describes the method, not a probability about $\mu$. (3) A proportion has standard error $\sqrt{\hat p(1-\hat p)/n}$; $n$ is found by turning the formula around. (4) No sample size fixes a selection bias: always ask "**how did these observations get into my file?**".

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.9 and 1.10.


## 1.4 Correlation and causation

Here is the question that comes up in every company: "On days when we spend more on advertising, we sell more. So advertising works, right?" The first half of the sentence is an observation about the data (a **correlation**); the second is a **claim about the world** (a **causation**). We move from one to the other far faster than we should. This section teaches you to measure a relationship, to read it correctly, and then to ask what produces it.

### 1.4.1 Measuring a relationship: covariance and correlation

For two quantities measured on the same days (advertising spend $x$ and the number of orders $y$), the **covariance** averages the products of the deviations from the mean:

$$\text{cov}(x,y)=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)(y_i-\bar y).$$

It is positive when $x$ and $y$ tend to be above or below their means **together**, negative when one is high while the other is low. But its scale depends on the units (dollars × orders). So we divide it by the two standard deviations to get **Pearson's correlation coefficient**, which has no unit and lies between $-1$ and $+1$:

$$r=\frac{\text{cov}(x,y)}{s_x\,s_y}=\frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2\;\sum(y_i-\bar y)^2}}.$$

$r=+1$: the points lie exactly on an increasing straight line; $r=-1$: on a decreasing one; $r=0$: no **linear relationship**. The square $r^2$ can be read as the share of the variation of $y$ that is "shared" with that of $x$ along the line.

**By hand on six days.** Let us take six days of November 2025, starting on Monday the 3rd: advertising spend (rounded to the dollar) and number of orders.

| Day | $x$ (ads, \$) | $y$ (orders) | $x-\bar x$ | $y-\bar y$ | product |
|---|---:|---:|---:|---:|---:|
| 1 | 242 | 32 | −153.2 | −14.3 | 2,195.4 |
| 2 | 358 | 45 | −37.2 | −1.3 | 49.6 |
| 3 | 374 | 32 | −21.2 | −14.3 | 303.4 |
| 4 | 583 | 41 | 187.8 | −5.3 | −1,001.8 |
| 5 | 325 | 58 | −70.2 | 11.7 | −818.6 |
| 6 | 489 | 70 | 93.8 | 23.7 | 2,220.7 |
| **Sum** | | | 0 | 0 | **2,948.7** |

(The products are computed before the deviations are rounded.) With $\bar x=395.2$ dollars, $\bar y=46.3$, $\sum(x-\bar x)^2=74{,}298.8$, and $\sum(y-\bar y)^2=1{,}137.3$:

$$r=\frac{2{,}948.7}{\sqrt{74{,}298.8\times1{,}137.3}}=\frac{2{,}948.7}{9{,}192.4}\approx0.32.$$

A moderate positive correlation. But **six days is very little**. Over four six-day periods of 2025 (this one included), we get coefficients of −0.81, −0.24, 0.32, and 0.45: from strongly negative to moderately positive, for the **same** underlying relationship. A correlation coefficient computed on few observations is **very unstable**; the idea of a confidence interval, from section 1.3, applies to $r$ too (with another formula).


Pearson's coefficient measures a **linear** relationship. When the relationship is monotonic (always increasing, or always decreasing) without being linear, or when there are extreme values, we prefer **Spearman's** coefficient, which is simply Pearson's coefficient computed on the **ranks** (each value is replaced by its position in increasing order): it depends only on the order, not on the scale, and it resists outliers.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.11.

### 1.4.2 Always look at the scatter plot

A single number cannot sum up a relationship. The classic example comes from the statistician Francis Anscombe (1973): **four sets of eleven points** that have practically the same means, the same variances, and **the same correlation coefficient** ($r=0.816$), but very different shapes.


![Anscombe's four datasets: same means, same standard deviations, same regression line, and same correlation (0.816). A: a genuine linear relationship. B: a curved relationship, which the line describes poorly. C: a perfectly linear relationship, distorted by one isolated point. D: no relationship, except for one extreme point that creates the correlation all by itself.](figures/ch01-anscombe.png)

In set B, the relationship is **perfect but curved**; in C, a single isolated point lowers a perfect alignment; in D, there is **no** relationship, apart from one extreme point that manufactures the correlation on its own. The coefficient $r$ is **blind** to these differences. The rules that follow from this:

- **Always draw** the scatter plot before computing $r$.
- An $r$ close to 0 does not imply the **absence** of a relationship, only the absence of a *linear* one (a U-shaped relationship gives $r\approx0$).
- A high $r$ can be the work of a **single point**: remove it to see.
- The $r$ computed on **averages** (by month, by city) is generally stronger than the one computed on individuals, because averaging smooths out the noise: drawing conclusions about individuals from it is called the **ecological fallacy**.

### 1.4.3 Advertising and sales: a misleading correlation

Back to the owner. Over the shop's 1,096 days, the Pearson correlation between **the day's advertising spend** and **the day's revenue** is **0.42** (Spearman: 0.29). That is a clear positive relationship. Let us look at the scatter plot.


![Left, each point is a day: advertising spend (horizontal) and revenue (vertical), colored by time of year. The November-December points (orange) are at the top right: high spend and high sales. Right, the same data after subtracting each month's average: within the same month, the relationship almost disappears.](figures/ch01-advertising.png)

The cloud on the left has a structure: the days of **November-December** (orange) have both the highest spend (\$400 a day on average, against \$141 in the other months outside spring) and the highest sales (\$4,895 a day against \$3,006). The **season** pushes up the spend (the shop advertises more before the holidays) and the sales (customers buy more before the holidays) **at the same time**. Advertising and sales are correlated because they **have a common cause**, the season.

To test this explanation, we compare days **of the same month**: from each day we subtract the average of its month, for spend and for revenue, and we look at the correlation between the **deviations**. It falls from 0.42 to **0.05** (right-hand chart): within a given month, a high-spend day is not noticeably better than a low-spend day. The initial coefficient was mostly measuring the **effect of the calendar**.

> 💡 **The confounder.** When a third quantity $Z$ (here the season) influences both $X$ (the spend) and $Y$ (the sales), $X$ and $Y$ are correlated **even if $X$ has no effect on $Y$**. We say that $Z$ is a **confounder** (or confounding factor). This is the fundamental reason why an observed correlation does not prove causation.

Can we go further, and put a number on the **true** effect of advertising? We compare days that differ only by their spend, holding constant at the same time the month, the day of the week, the promotion, the rain, and the trend (a **multiple regression**, covered in detail in Volume III of this series). Here is the result for the spend accumulated over the last seven days, in thousands of dollars, and the relative change in the number of orders:

| Effect of \$1,000 of weekly spend on the number of orders | Estimate | 95% interval |
|---|---:|---:|
| **Naive**: nothing held constant | +32% | from +28% to +36% |
| **Adjusted**: same month, day, promotion, rain, and trend | +0.7% | from −3.7% to +5.4% |
| **Built-in truth** | +1.5% | |

The naive estimate claims that an extra \$1,000 a week increases orders by **32%**: a huge result, which is an artifact of the season. Its interval is narrow and far from the truth: an interval says nothing about a confounder. The adjusted estimate is around **0.7%**, with an interval that contains both **zero** and the truth (+1.5%). Honestly: with three years of data and such a small effect, we **cannot tell** useful advertising from useless advertising. It is a modest conclusion, and it is the right one: to settle the matter, we would have to **vary the spend on purpose** (an experiment), not wait for the calendar to vary it for us.


> 📒 **Practice.** Workbook, chapter 1: application 1.7.

### 1.4.4 Temperature and garden sales

A second, subtler example. In its `Garden` category, the shop sells watering cans, parasols, and deck chairs. Over the 1,096 days, the number of `Garden` lines sold in the day is correlated with the average temperature of the day (correlation coefficient of 0.69). Does the day's heat or cold drive garden purchases?

We repeat the previous test: comparing days **of the same month**. Within the same month, the correlation between the temperature deviation and the deviation in `Garden` lines is **0.00** to two decimals: nothing. Once again, it is **the season** that produces the relationship: in summer it is hot *and* people buy deck chairs; but a July day cooler than average does not sell fewer of them. (In this simulation, temperature affects the *choice of categories* through the typical climate of the month, never through the day's weather. In reality, the day's weather may have a real effect: the only way to know would be to measure it within the same season, as we have just done.)


### 1.4.5 Spurious correlations

Third pitfall: if you search long enough, you **find**. With 100 variables, there are $100\times99/2=4{,}950$ pairs. If each is tested at the usual 5% risk level, we expect to see about 5% of the pairs "significantly" correlated **by pure chance**, that is, some 250. Let us check with 100 series of 30 numbers drawn at random, **independent** by construction.

```python
import numpy as np
rng = np.random.default_rng(7)
series = rng.normal(size=(30, 100))                   # 100 unrelated variables, 30 observations
r = np.corrcoef(series.T)[np.triu_indices(100, 1)]    # the 4,950 correlations
print("pairs:", len(r), "| |r| > 0.36:", int((abs(r) > 0.36).sum()), "| largest |r|:", round(abs(r).max(), 2))
```
<!--output-->
```text
pairs: 4950 | |r| > 0.36: 271 | largest |r|: 0.63
```


With 30 observations, a coefficient exceeds 0.36 in absolute value in about 5% of cases **when the variables are independent**; here we find **271 out of 4,950** (5.5%), and the largest reaches **0.63**, a number that would make a lovely chart in a presentation. None of these relationships is real. The lesson is that of **data dredging** (*p-hacking*): the more relationships you test, the surer you are to find a "remarkable" one. The remedy is to **state the hypothesis before** looking at the data, to **correct** for the number of comparisons (Volume III comes back to this), and above all to **check on new data**: a real relationship survives, a spurious one disappears.

### 1.4.6 From correlation to causation

When we observe that $X$ and $Y$ are correlated, there are **four** possible explanations:

1. **$X$ causes $Y$** (advertising sells).
2. **$Y$ causes $X$**: **reverse causation**. The owner sets the December budget according to the sales they expect: sales "cause" the spend.
3. **A third factor $Z$ causes both**: the **confounder** (the season).
4. **Chance**: a spurious correlation, especially when you went looking for one or when $n$ is small.

These explanations can combine, and the data alone do not say which is the right one. Drawing the situation helps: one arrow per supposed influence.


![The confounder diagram for the shop. The season strongly influences both advertising spend and sales (gray arrows); the direct effect of spend on sales (dashed red arrow) is small. The observed correlation between spend and sales mixes the two paths.](figures/ch01-confounder.png)

How can we establish that a relationship is **causal**? The most solid method is the **randomized experiment**: we **decide at random** which customers (or which days) receive the "treatment" (the advertising, the promotion, the email) and we compare the groups. The random draw ensures that all confounders, known or unknown, are spread evenly between the groups on average; a difference larger than what chance can explain can then only come from the treatment. This is the **A/B test**, covered in detail in Volume III. When an experiment is impossible (we cannot draw the season at random), we **adjust** for measured factors, as we did; but the adjustment only neutralizes what we **thought** of measuring.

Because the shop's data are simulated, they allow a rare check: comparing what we estimate with what was **really** built in.

| Effect | Naive estimate | Adjusted estimate | Built-in truth |
|------------------------|---------:|------------------:|---------:|
| Promotion on the day's number of orders | +8% | +19% (from +14 to +24%) | +18% |
| Weekly spend (+\$1,000) on orders | +32% | +0.7% (from −3.7 to +5.4%) | +1.5% |
| Yearly trend in orders | | +6.5% | +6% |

For the **promotion**, the naive comparison (average number of orders on promotion days and on other days) gives +8%: most promotion days fall **in a seasonal dip** (the January and summer sales), which shrinks the apparent gap. Comparing at the same month, day of the week, and trend, we find +19%, very close to the +18% built in. Same method as for advertising, same confounder (the calendar), but **here** the effect is large enough to emerge from the noise, and **there** it is not. Adjusting for the measured factors therefore **recovered the effect of the promotion** and **deflated the effect of advertising**, without managing to measure it: two honest conclusions from the same tools.


> ⚠️ **Words matter.** "Advertising **increases** sales" is a causal claim; "sales are **higher** on days of heavy advertising" is an observation. In a report, write the observation, unless your method (experiment, careful adjustment, argument about the mechanism) justifies the claim, and **say which method it is**.

> ✅ **Key takeaways.** (1) $r$ measures a **linear** relationship, between −1 and +1; it is unstable on few data and blind to shape (Anscombe): **draw**. (2) A correlation has four explanations: cause, reverse cause, confounder, chance. (3) Comparing **within the same season** often makes a correlation disappear: the season, the calendar, and the size of customers are the usual confounders. (4) If you search long enough, you find: state the hypothesis first, check on new data. (5) The most solid causal evidence is the randomized experiment; failing that, adjust honestly and say what you could not measure.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.11 and 1.12.


## 1.5 ➕ Going further: everyday business math

> 🧭 **Supplementary section.** It requires no statistics, only calculations that **every analyst does every week** and yet regularly gets wrong: percentages, growth rates, weighted averages, margins, rounding. Each calculation is first done by hand on a short example, then checked on the shop's data. You can read this section at any time, or come back to it when a number "does not add up".

### 1.5.1 Percentages: share, change, points

A **percentage** is a fraction expressed out of one hundred. It is used for two very different things that you must be able to tell apart:

- a **share**: "the website accounts for 47% of orders" (a part compared with a whole);
- a **change**: "revenue increased by 11%" (a change compared with the starting value), $\dfrac{\text{final value}-\text{initial value}}{\text{initial value}}$.

The classic confusion is between **percentage points** and **percent**. The share of orders placed on the website went from 37.4% in 2023 to 46.9% in 2025. We can say:

- "the website's share rose by **9.5 percentage points**": this is the difference between two percentages;
- "the website's share rose by **25%**": this is the **relative** change ((46.9 − 37.4) / 37.4).

Both are correct, and they do not say the same thing. In a report, always write **the unit** ("percentage points" or "%"): writing "+9.5%" for 9.5 points is one of the most common dashboard mistakes.

Three calculation pitfalls come back again and again.

- **Changes do not add up.** A 10% increase followed by a 10% decrease does not bring you back to where you started: $100\times1.10\times0.90=99$, that is, **−1%**. Likewise, to get back to the starting point after a 20% decrease, you need a **25%** increase ($0.80\times1.25=1$), not 20%.
- **A discount is not undone with the same percentage.** A \$60 price reduced by 20% becomes \$48; to get back to \$60, you add \$12 to \$48, that is, 25%.
- **To recover the base, divide; do not subtract.** A price of \$120 with tax, with a sales tax of 20% (an example rate), corresponds to a price before tax of $120/1.20=100$ dollars, **not** $120-0.20\times120=96$ dollars. The percentage applies to the **base**, that is, to the price before tax, not to the price with tax.


### 1.5.2 Growth rates

The shop's revenue was **\$1,138,932** in 2023, **\$1,189,461** in 2024, and **\$1,324,764** in 2025. How can we sum up this change?

**The growth rate** between two periods is the relative change: +4.4% from 2023 to 2024 and +11.4% from 2024 to 2025. But over two years, the total increase is **not** the sum of the two rates. Rates **compound** (we multiply them):

$$(1+g_{24})\,(1+g_{25})=1+g_{23\to25}.$$

Here, the product of the two factors is 1.1632, that is, **+16.3%** over two years.

To compare periods of different lengths, we use the **compound annual growth rate** (CAGR): the constant rate that would produce the same total growth.

$$\text{CAGR}=\left(\frac{\text{final value}}{\text{initial value}}\right)^{1/\text{number of years}}-1.$$

**By hand.** A figure that goes from 100 to 121 in two years has a CAGR of $\sqrt{1.21}-1=10\%$ a year (and not 21/2 = 10.5%): $100\times1.10\times1.10=121$. For the shop: (1,324,764 / 1,138,932)^(1/2) − 1 = **7.85%** a year, while the arithmetic mean of the two yearly rates is 7.91%. The two are close here (the yearly rates are not far apart); they diverge when the rates are very different.

An **index** (base 100) makes reading easier: we set the starting value to 100. With 2023 as base 100, revenue is 104.4 in 2024 and 116.3 in 2025: we read the percentage changes since 2023 directly.

#### Comparing with the right month

Can we say "December sales are up 28%: an excellent month"? Only compared with November, and that is misleading: because of **seasonality**, December beats November every year. The figure shows the monthly revenue of each year (left), then, for 2025, the change **from the previous month** (blue bars) and **from the same month of the previous year** (orange bars).


![Left, the monthly revenue of each year: the season (summer dip, November-December peak) is the same from one year to the next, with a level that rises. Right, for 2025, the change from the previous month (blue) swings widely because of the season; the change from the same month of the previous year (orange) stays within a narrower range, around the yearly growth.](figures/ch01-growth.png)

The changes "from the previous month" go from −19% to +28%: they describe the **calendar**, not the health of the business. The changes "from the same month of 2024" go from −1% to +19%, a range less than half as wide, around the yearly growth of 11%: this is the comparison that **neutralizes the season**, and the one to prefer in a monthly report. December 2025, for example, is **16.9%** above December 2024.

### 1.5.3 Weighted averages and price-volume breakdown

#### The weighted average

When we average groups of **different sizes**, each group must count in proportion to its size. The **weighted average** is

$$\bar x_w=\frac{\sum_i w_i\,x_i}{\sum_i w_i},$$

where $w_i$ is the weight of group $i$ (the number of orders, the revenue…). **By hand.** Two channels: the website, with 300 orders averaging \$90, and the physical shop, with 100 orders averaging \$130. The simple average of the two is \$110, but the **weighted** average is $(300\times90+100\times130)/400=100$ dollars. That is the average order value of the whole.

In the shop's data for 2025, the three channels have the following average order values:

| Channel | Orders in 2025 | Average order value |
|---|---:|---:|
| Shop | 5,442 | \$103.08 |
| Social | 1,426 | \$102.44 |
| Website | 6,078 | \$101.63 |

The simple average of the three is \$102.38; the average weighted by the number of orders is **\$102.33**, which is exactly the average order value of 2025. The gap is tiny here because the three averages are almost equal, but the general rule stands: **to rebuild a total, weight**, and choose the **right** weight (here, the number of orders).


#### Price, volume, mix: why did revenue increase?

The owner asks: "Revenue for 2025 is up 11.4%: is it because we **sold more**, or because we **raised prices**?" Revenue is a **product**: $\text{revenue}=\text{units sold}\times\text{average revenue per unit}$. Its change therefore breaks down into two factors that **multiply**:

$$1+g_{\text{revenue}}=\underbrace{(1+g_{\text{volume}})}_{\text{units sold}}\times\underbrace{(1+g_{\text{price-mix}})}_{\text{average revenue per unit}}.$$

In 2025, the number of units sold rose by **7.4%** (from 33,323 to 35,801 units), and the average revenue per unit by **3.7%** (from \$35.69 to \$37.00). Check: 1.0744 × 1.0367 = 1.1138, which is indeed 1 + 11.4%. Catalog prices did go up by **3%** on January 1, 2025; the gap with the observed 3.7% comes from the **mix** (the share of each product in sales) and from **discounts** (the share of sales made under promotion). The moral: measured in logarithms, which turn the product into a sum, about **67%** of the growth of 2025 comes from **volume** and the rest from price and mix: a breakdown that neither number reveals on its own.


### 1.5.4 Margin, markup, and sales tax

In our shop, the price on the tag is **with tax**; accounting revenue, on the other hand, is **before tax**, because the sales tax is handed over to the government. To talk about profitability, we must therefore first go back to amounts before tax: price before tax = price with tax / (1 + tax rate). In this book, the sales tax is **20%**: this is an example rate; the real one depends on the country and the product.

Three ideas look alike and must not be confused:

- the **gross margin** (in dollars): selling price before tax − purchase cost before tax;
- the **margin rate**: gross margin / **selling price before tax** (the share of the price that remains);
- the **markup rate**: gross margin / **purchase cost** (the percentage added to the cost).

**By hand.** A product sold for \$30.00 with tax, bought for \$15.00 before tax. Price before tax: $30/1.2=25.00$ dollars. Gross margin: $25-15=10$ dollars. Margin rate: $10/25=\mathbf{40\%}$. Markup rate: $10/15\approx\mathbf{66.7\%}$. The two are linked by:

$$\text{margin rate}=\frac{\text{markup rate}}{1+\text{markup rate}}\qquad\Longleftrightarrow\qquad\text{markup rate}=\frac{\text{margin rate}}{1-\text{margin rate}}.$$

> ⚠️ **The markup mistake.** You want a margin rate of 40% on a product bought for \$15 before tax. Applying "+40%" to the cost gives a price before tax of $15\times1.4=21$ dollars, hence a margin rate of only $6/21\approx28.6\%$. The right price before tax is $15/(1-0.40)=25$ dollars. **Always specify** which rate you are quoting: depending on the company and the country, "margin" and "markup" are used for one another.

On the shop's data, let us compute the margin rate for 2025, by category (revenue before tax = amount / 1.2; cost = quantity × purchase cost before tax).

```python
ln25 = lines.merge(orders[["order_id", "order_date"]], on="order_id").query("order_date >= '2025-01-01'")
products = pd.read_csv("data/products.csv")
ln25 = ln25.merge(products[["product_id", "category", "purchase_cost"]], on="product_id")
ln25["revenue_bt"] = ln25["amount"] / 1.2                         # before tax
ln25["cost"] = ln25["quantity"] * ln25["purchase_cost"]
cat = ln25.groupby("category")[["revenue_bt", "cost"]].sum()
cat["margin_rate_%"] = ((cat["revenue_bt"] - cat["cost"]) / cat["revenue_bt"] * 100).round(1)
print(cat["margin_rate_%"].to_dict())
print("overall:", round((cat["revenue_bt"].sum() - cat["cost"].sum()) / cat["revenue_bt"].sum() * 100, 1), "%")
```
<!--output-->
```text
{'Bath': 35.1, 'Cookware': 37.3, 'Décor': 39.7, 'Garden': 38.3, 'Home': 37.9, 'Stationery': 36.9}
overall: 38.0 %
```


Margin rates go from **35.1%** (`Bath`) to **39.7%** (`Décor`); the **overall** rate is **38.0%** (that is, a markup rate of 61%), on revenue before tax of \$1,103,970. The **simple** average of the category rates (37.5%) does not match the overall rate: once again, it is an average of ratios, which must be weighted by revenue. (This margin is "gross": it ignores refunded returns, shipping, staff, and rent.)

### 1.5.5 Rounding: where and when

Rounding seems harmless, until a total does not add up. There are two difficulties.

**The sum of the rounded values is not the rounded sum.** Take an order of three items at \$1.04 before tax each. If we compute the sales tax line by line, each line gives $1.04\times0.20=0.208$ dollars, rounded to **\$0.21**, or **\$0.63** in total; if we compute it on the total, $3.12\times0.20=0.624$, rounded to **\$0.62**. A one-cent gap. Over many different lines, the gaps largely cancel out; but when the rounding always goes the same way (one very common price, for example), they can reach **thousands of dollars** over a few million lines. The rule: **round as late as possible** (when displaying), keep the decimals in the calculations, and when an accounting rule requires rounding line by line, **write it in the documentation**.

**Tools do not all round the same way.** Excel rounds ties (a 5 exactly) **away from zero** (2.5 → 3; −2.5 → −3). Python (the `round` function) and pandas round ties **to the nearest even digit** (2.5 → 2; 3.5 → 4), and on top of that comes the binary representation of decimal numbers (2.675 cannot be represented exactly). Let us compare, with formulas checked by LibreOffice Calc:


| Case | Excel (`ROUND`) | Python (`round`) |
|---|---:|---:|
| 2.5 to 0 decimals | 3 | 2 |
| 3.5 to 0 decimals | 4 | 4 |
| −2.5 to 0 decimals | −3 | −2 |
| 0.125 to 2 decimals | 0.13 | 0.12 |
| 2.675 to 2 decimals | 2.68 | 2.67 |

On the "0.125 to 2 decimals" row, Excel returns 0.13 ("commercial" rounding, away from zero); Python returns 0.12 because 0.125 can be represented exactly in binary and the tie is broken **to even**. For 2.675, Excel returns 2.68 (it reasons on the decimal number as you typed it) and Python 2.67 (the binary value actually stored is slightly below 2.675). The sales tax computed line by line or on the total can also be checked with formulas: `=SUMPRODUCT(ROUND(A9:A11*0.2,2))` gives **0.63** and `=ROUND(SUM(A9:A11)*0.2,2)` gives **0.62**.

> ⚠️ **Two tools, two roundings.** When an Excel total and a Python total differ by a cent, look for **the rounding rule** before you look for an error in the data. In a financial report, the rule (away from zero, to even, by line, on the total) is part of the method.

> ✅ **Key takeaways.** (1) Tell **percentage points** from **percent**, and a **share** from a **change**; recover a base by **dividing**. (2) Changes **multiply**; the CAGR is the $n$-th root of the final-to-initial ratio, minus 1; compare with the **same month** of last year. (3) To rebuild a total, **weight**; revenue = units × average revenue per unit, and growth breaks down into volume and price-mix. (4) Margin (on the price) and markup (on the cost) are not interchangeable: say which one you are quoting; go back to amounts before tax before talking about profitability. (5) Round as late as possible and write down the rule.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.13 and 1.14.


## Chapter 1 summary

You can now:

- **summarize** a variable by its **center** (mean, median, mode, trimmed mean), its **spread** (range, quartiles, interquartile range, standard deviation, coefficient of variation), and its **shape** (skewness, kurtosis, outliers by the 1.5 interquartile range rule), and **choose** the summary that answers the question asked;
- **avoid** two pitfalls of averages: the unweighted average of ratios (go back to the totals) and **Simpson's paradox** (compare comparable groups);
- **find the same summaries** in Excel, in R, and in pandas, knowing the conventions that set them apart (inclusive or exclusive quartiles, $n$ or $n-1$);
- **recognize** the distribution that describes a phenomenon: **binomial** for successes out of $n$ trials, **Poisson** for events in an interval (variance = mean, valid within a homogeneous group), **normal** for a bell-shaped quantity (68-95-99.7 rule, $z$-score), **log-normal** as a first approximation for amounts; and **check it** with a quantile-quantile plot;
- **measure sampling error**: standard error $\sigma/\sqrt n$, central limit theorem, **confidence interval** of a mean and of a proportion, required **sample size**; and tell apart the error due to chance, **selection bias** (which no size can fix), and measurement error;
- **measure a relationship** (Pearson's and Spearman's correlation), **draw** before computing (Anscombe's datasets), spot a **confounder** by comparing "within the same season", be wary of spurious correlations, and state the four explanations of a correlation (cause, reverse cause, confounding, chance);
- (optionally) do the **everyday calculations**: percentage points and percent, compounding changes, compound annual growth rate, comparison with the same month, weighted averages, price-volume breakdown, margin, markup, and sales tax, rounding.

The following table sums up **what we measured** on the shop's data, with the **built-in truth** when it is known:

| Question | Measured result | What to remember |
|------------------------|------------------------|------------------------|
| Mean and median order value | \$100.4 and \$79.8 | 61% of orders are below the mean: report both |
| Spread of order values | standard deviation \$81, CV 0.80; skewness 1.85 | the mean alone is a poor portrait |
| Return rate: average of the channels or overall rate | 6.24% against 5.96% | go back to the totals |
| Age of customers and the 68-95-99.7 rule | 66%, 97%, 99.8% | age is roughly normal; order values are not |
| Standard error of the mean of 100 orders | \$8.1 (formula: \$8.2) | quadrupling $n$ halves the error |
| 95% interval: actual coverage | 94.2% of the 1,000 intervals contain the truth | "95%" describes the method |
| Orders per customer: drawing customers or orders | 6.1 against 15.9 (truth: 6.1) | size does not fix a selection bias |
| Correlation between advertising spend and revenue | 0.42 overall, 0.05 within the same month | the season is a confounder |
| Effect of advertising spend (per \$1,000 a week) | +32% naive, +0.7% adjusted (truth +1.5%) | the effect is too small to be measured with these data |
| Effect of the promotion on orders | +8% naive, +19% adjusted (truth +18%) | adjusting for the calendar recovers the truth |
| Revenue growth 2023-2025 | CAGR 7.85% a year; in 2025, 67% driven by volume | separate price from volume |

The thread running through the chapter fits in one sentence: **a number is worth something only if you know what it summarizes, what it ignores, and how far off it can be**. An average without a spread, a percentage without a base, a correlation without an explanation or an interval are half-truths; fixing them is the most ordinary, and the most useful, part of the analyst's job.

> 🧭 **In practice: five questions before you publish a number.**
> 1. **Which summary?** (mean, median, percentile: which one answers the question?)
> 2. **What spread?** (standard deviation, quartiles: is the number representative?)
> 3. **What base?** (population, sample: how did the observations get into my file?)
> 4. **What precision?** (confidence interval, sample size)
> 5. **What explanation?** (correlation or causation: which confounders have I ruled out?)

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (summarizing order values, averages that mislead, Excel versus pandas, which distribution for what, simulating sampling, confidence intervals and bias, correlation and confounding, everyday math) and exercises 1.1 to 1.14.

Chapter 2 takes up the first everyday tool of the analyst: **Excel**. There you will find the summaries of this chapter again (averages, quartiles, percentages) in the form of formulas, then pivot tables and Power Query to import and transform data.
