# Chapter 4: Programming — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book (Python, R, algorithms, NumPy and pandas, charts, objects and tests, complexity). It contains **eight guided applications** (small, realistic programs, built step by step) and **fourteen solved exercises**. The data are the book's: `data/orders.csv` (400 orders). Try by hand first, then check with code, and only then read the solution.

## Setup

Almost all the applications and exercises use the orders table, extended with two **simulated** columns (a date and a customer number), exactly as in 4.4.5 of the book. Here is the setup, to be run once:

```python
import numpy as np
import pandas as pd

df = pd.read_csv("data/orders.csv")
rng = np.random.default_rng(7)
days = rng.integers(0, 140, size=len(df))                   # one day drawn out of 140 (= 20 weeks)
df["date"] = pd.Timestamp("2026-01-05") + pd.to_timedelta(days, unit="D")
df["customer_id"] = rng.integers(1, 121, size=len(df))      # customers numbered from 1 to 120
df = df.sort_values("date").reset_index(drop=True)
df.insert(0, "order_id", np.arange(1, len(df) + 1))
df["week"] = df["date"].dt.to_period("W").dt.start_time     # the Monday of each order's week
print(df.shape, f"| total revenue: ${df['amount'].sum():,.1f}")
```
<!--output-->
```text
(400, 8) | total revenue: $24,098.3
```

## Applications

### Application 4.1 — The complete receipt (section 4.1.10)

**Goal.** Write a program that prints a cash register receipt. The rules: catalog prices are before tax; a **10% loyalty discount** applies if the subtotal before tax exceeds \$100; the **19% tax** applies to the amount after the discount; the receipt shows each line, the subtotal, the discount, the tax and the total with tax.

**The calculation by hand first**, for the cart "2 bowls, 1 tray, 3 candles" (prices before tax: bowl 12.5; tray 45; candle 15.9): subtotal $25+45+47.7=117.70$ dollars; discount \$11.77; net \$105.93; tax \$20.13; total with tax \$126.06. These are the values the program will have to reproduce.

**Step 1: the calculation rules**, as small functions:

```python
CATALOG = {"bowl": 12.5, "cup": 8.0, "tray": 45.0, "candle": 15.9}
TAX, DISCOUNT_THRESHOLD, DISCOUNT_RATE = 0.19, 100, 0.10

def subtotal(cart):
    """cart: list of (product, quantity) pairs."""
    return sum(CATALOG[name] * qty for name, qty in cart)

def discount(before_tax):
    return before_tax * DISCOUNT_RATE if before_tax > DISCOUNT_THRESHOLD else 0.0
```

**Step 2: the receipt.** The `receipt` function computes the amounts with the two previous functions, then lays everything out with f-strings (`:<8` aligns to the left, `:>8.2f` aligns to the right with 2 decimals). It returns the text **and** the total, which makes it testable:

```python
def receipt(cart):
    before_tax = subtotal(cart)
    d = discount(before_tax)
    net = before_tax - d
    tax = net * TAX
    lines = ["=== THE SHOP ==="]
    for name, qty in cart:
        lines.append(f"{qty} x {name:<8} {CATALOG[name]:>6.2f}  {qty * CATALOG[name]:>8.2f}")
    lines.append(f"{'Subtotal before tax':<20}{before_tax:>8.2f}")
    lines.append(f"{'Loyalty discount':<20}{-d:>8.2f}")
    lines.append(f"{'Tax 19%':<20}{tax:>8.2f}")
    lines.append(f"{'TOTAL WITH TAX':<20}{net + tax:>8.2f}")
    return "\n".join(lines), round(net + tax, 2)

text, total = receipt([("bowl", 2), ("tray", 1), ("candle", 3)])
print(text)
```
<!--output-->
```text
=== THE SHOP ===
2 x bowl      12.50     25.00
1 x tray      45.00     45.00
3 x candle    15.90     47.70
Subtotal before tax   117.70
Loyalty discount      -11.77
Tax 19%                20.13
TOTAL WITH TAX        126.06
```

**Step 3: tests at the limits.** An `assert` says nothing when the condition is true and stops the program otherwise:

```python
assert discount(100) == 0.0                        # right at the threshold: no discount (the condition is ">")
assert receipt([("cup", 2)])[1] == 19.04           # 2 cups: 16.00 before tax, tax 3.04
assert receipt([])[1] == 0.0                       # empty cart
assert receipt([("bowl", 2), ("tray", 1), ("candle", 3)])[1] == 126.06
print("all tests pass")
```
<!--output-->
```text
all tests pass
```

**Reading the result.** The receipt matches the values worked out by hand: 117.70, 11.77, 20.13 and 126.06. The three questions that extend this application (a product missing from the catalog, a friendly message, a promo code) are exercises 4.2 and 4.3.

### Application 4.2 — The receipt in R (section 4.2)

**Goal.** Redo the subtotal and receipt calculation of application 4.1 **in R**, with a named vector playing the role of the dictionary, and check that both languages give the same numbers.

```r
catalog <- c(bowl = 12.5, cup = 8.0, tray = 45.0, candle = 15.9)
cart    <- c(bowl = 2, tray = 1, candle = 3)

subtotal <- sum(catalog[names(cart)] * cart)             # the prices of the products in the cart, times the quantities
discount <- if (subtotal > 100) 0.10 * subtotal else 0
net <- subtotal - discount
c(before_tax = subtotal, discount = discount, tax = 0.19 * net, with_tax = 1.19 * net)
```
<!--output-->
```text
before_tax   discount        tax   with_tax 
  117.7000    11.7700    20.1267   126.0567 
```

**Reading the result.** We find \$117.70 for the subtotal, \$11.77 for the discount, \$20.13 for the tax and \$126.06 for the total with tax (up to rounding): the same receipt as in Python, in four lines thanks to vectorization.

### Application 4.3 — A queue at the packing workshop (section 4.3.3)

**Goal.** Simulate the wait of orders in front of **a single** packer. Five orders arrive at minutes 0, 1, 2, 10 and 11; packing an order takes 4 minutes; orders are processed in order of arrival.

**By hand:**

| Order | Arrival | Packing starts | Wait |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | 1 | 4 (order 1 finishes at 4) | 3 |
| 3 | 2 | 8 | 6 |
| 4 | 10 | 12 (order 3 finishes at 12) | 2 |
| 5 | 11 | 16 | 5 |

Average wait: $(0+3+6+2+5)/5=3.2$ minutes. The program uses a **queue** (`deque`) and remembers the moment when the packer will be free:

```python
from collections import deque

def simulate_queue(arrivals, duration):
    free_at, waits = 0, []
    queue = deque(arrivals)                # the waiting orders, in sequence
    while queue:
        arrival = queue.popleft()          # first come, first served
        start = max(arrival, free_at)      # we start when the order is there AND the packer is free
        waits.append(start - arrival)
        free_at = start + duration
    return waits

waits = simulate_queue([0, 1, 2, 10, 11], duration=4)
print("waits:", waits, "| average:", sum(waits) / len(waits))
```
<!--output-->
```text
waits: [0, 3, 6, 2, 5] | average: 3.2
```

**Reading the result.** The program finds the waits `[0, 3, 6, 2, 5]` and the 3.2-minute average. This mini-simulation is the first step toward **queueing theory** (the Poisson process and the exponential distribution of chapter 2). Exercise 4.6 extends it with two packers.

### Application 4.4 — The free-delivery threshold (section 4.3.5)

**Goal.** The owner wants to offer free delivery above a threshold such that about **30%** of orders qualify. A sorted list and binary search answer the question "what share of orders is above $s$ dollars?". The `bisect` module contains a ready-made binary search: `bisect_left(sorted_list, s)` gives the number of amounts **strictly below** $s$.

```python
import bisect

sorted_amounts = sorted(df["amount"])

def share_above(threshold):
    return 1 - bisect.bisect_left(sorted_amounts, threshold) / len(sorted_amounts)

for threshold in (50, 60, 70, 80, 90, 100):
    print(f"threshold ${threshold:<3d}: {share_above(threshold):6.1%} of orders qualify")
print(f"70% quantile (numpy): ${np.quantile(df['amount'], 0.70):.1f}")
```
<!--output-->
```text
threshold $50 :  51.2% of orders qualify
threshold $60 :  41.0% of orders qualify
threshold $70 :  29.2% of orders qualify
threshold $80 :  21.8% of orders qualify
threshold $90 :  17.2% of orders qualify
threshold $100:  13.0% of orders qualify
70% quantile (numpy): $68.9
```

**Reading the result.** A threshold of **\$70** covers 29.2% of orders, close to the 30% target; the 70% quantile computed by NumPy (\$68.9) points to the same place, since by definition 30% of orders are above it. With a search algorithm, we have recovered what the quantiles of 3.1.3 gave directly: a good way to understand what "quantile" means, *the position in the sorted list*.

### Application 4.5 — The owner's weekly report (section 4.4.13)

**Goal.** Produce, for a given week, the report the owner reads every Monday. First, the **weekly dashboard**: one row per week, with a moving average over four weeks to smooth out the bumps.

```python
weekly = df.groupby("week").agg(
    orders=("amount", "count"),
    revenue=("amount", "sum"),
    average_order=("amount", "mean"),
    social_share=("channel", lambda s: (s == "Social").mean()),     # mean of a mask = proportion
).round(2)
weekly["smoothed"] = weekly["revenue"].rolling(4).mean().round(1)
print(weekly.head(4))
print(weekly.tail(2))
```
<!--output-->
```text
            orders  revenue  average_order  social_share  smoothed
week                                                              
2026-01-05      20   1082.4          54.12          0.25       NaN
2026-01-12      19   1083.0          57.00          0.53       NaN
2026-01-19      18   1403.0          77.94          0.22       NaN
2026-01-26      20    750.7          37.54          0.40    1079.8
            orders  revenue  average_order  social_share  smoothed
week                                                              
2026-05-11      23   1306.3          56.80          0.39    1225.5
2026-05-18      27   1585.4          58.72          0.37    1433.7
```

Next, a first function that **computes** a week's figures, and a second one that **formats** them (separating calculation from presentation makes each one easier to test):

```python
def week_figures(df, start):
    start = pd.Timestamp(start)
    this_week = df[df["week"] == start]
    previous = df[df["week"] == start - pd.Timedelta(weeks=1)]
    return {"start": start, "n": len(this_week),
            "revenue": this_week["amount"].sum(), "previous_revenue": previous["amount"].sum(),
            "average_order": this_week["amount"].mean(), "rating": this_week["satisfaction"].mean(),
            "by_channel": this_week.groupby("channel")["amount"].sum().sort_values(ascending=False),
            "top": this_week.groupby("customer_id")["amount"].sum().nlargest(3)}

```

Then the second one, which does the formatting (and the cross-check against the weekly table):

```python
def weekly_report(df, start):
    f = week_figures(df, start)
    if f["n"] == 0:
        return f"No orders in the week of {f['start']:%Y-%m-%d}."
    revenue_line = f"  revenue: ${f['revenue']:,.2f}"
    if f["previous_revenue"] > 0:
        revenue_line += f"  ({(f['revenue'] / f['previous_revenue'] - 1) * 100:+.1f}% vs previous week)"
    return "\n".join([f"Week of {f['start']:%Y-%m-%d}",
                      f"  orders: {f['n']}   |   average order value: ${f['average_order']:.2f}", revenue_line,
                      "  by channel: " + ", ".join(f"{k} ${v:.0f}" for k, v in f["by_channel"].items()),
                      "  best customers: " + ", ".join(f"no. {i} (${v:.0f})" for i, v in f["top"].items()),
                      f"  average satisfaction: {f['rating']:.2f}/5" + ("   ⚠ keep an eye on it" if f["rating"] < 3.5 else "")])

print(weekly_report(df, "2026-03-02"))
print(weekly_report(df, "2025-01-06"))         # a week with no data
print(weekly.loc["2026-03-02", ["orders", "revenue"]].tolist())     # cross-check against the weekly table
```
<!--output-->
```text
Week of 2026-03-02
  orders: 23   |   average order value: $72.96
  revenue: $1,678.00  (+59.4% vs previous week)
  by channel: Website $707, Shop $502, Social $469
  best customers: no. 42 ($189), no. 7 ($170), no. 83 ($160)
  average satisfaction: 3.78/5
No orders in the week of 2025-01-06.
[23.0, 1678.0]
```

**Reading the result.** The final cross-check confirms that the report and the weekly table say the same thing (23 orders and \$1,678 for the week of March 2). This small program uses almost the whole chapter: filtering, `groupby`, sorting, dates, formatting. Above all, it is **reusable**: the following week, you change the date and get the new report without redoing anything.

### Application 4.6 — The owner's dashboard (section 4.5.7)

**Goal.** A **function** that produces in one go the figure the owner attaches to her report: smoothed revenue line, share of each channel, breakdown of ratings. Each panel has a **title that states its conclusion, computed from the data**: if the figures change, the title stays true.

Graphic setup: a palette (the same family of colors throughout the book) and a quiet style.

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
COLORS = {"Social": BLUE, "Website": ORANGE, "Shop": AQUA}
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.titlesize": 11})
```

The figures for the three panels are computed first (pure analysis, no drawing):

```python
def summaries(df):
    revenue = df.groupby("week")["amount"].sum()
    return {"revenue": revenue, "smoothed": revenue.rolling(4).mean().dropna(),
            "by_channel": df.groupby("channel")["amount"].sum().sort_values(),
            "ratings": df["satisfaction"].value_counts().sort_index()}
```

Each panel is then drawn by a small function that receives the axes (`ax`) to draw in. Its **title states the conclusion**, computed from the data:

```python
def revenue_panel(ax, s):
    smoothed = s["smoothed"]
    direction = "rising" if smoothed.iloc[-1] > smoothed.iloc[0] else "falling"
    ax.plot(s["revenue"].index, s["revenue"].values, color=BLUE, alpha=0.35, marker="o", ms=3)
    ax.plot(smoothed.index, smoothed.values, color=BLUE, lw=2.5)
    # with two dollar signs, write \\$: otherwise matplotlib reads what lies between them as a formula
    ax.set_title(f"Weekly revenue is {direction}: from \\${smoothed.iloc[0]:,.0f} to \\${smoothed.iloc[-1]:,.0f} (moving average)")
    ax.set_ylabel("$ per week")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))

def channel_panel(ax, by_channel):
    ax.barh(by_channel.index, by_channel.values, color=[COLORS[c] for c in by_channel.index], alpha=0.85)
    ax.set_title(f"{by_channel.index[-1]}: {by_channel.iloc[-1] / by_channel.sum():.0%} of revenue")
    ax.set_xlabel("revenue ($)")
    ax.grid(axis="y", visible=False)

def ratings_panel(ax, ratings, satisfied_share):
    ax.bar(ratings.index, ratings.values, color=[ORANGE if n <= 2 else BLUE for n in ratings.index], alpha=0.85)
    ax.set_title(f"{satisfied_share:.0%} of customers give a 4 or a 5")
    ax.set_xlabel("satisfaction rating")
    ax.set_ylabel("orders")
    ax.grid(axis="x", visible=False)
```

Finally, the function that assembles the three panels (a large one on top, two below) and saves the figure:

```python
def dashboard(df, path):
    s = summaries(df)
    fig = plt.figure(figsize=(10.5, 6.6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], hspace=0.5, wspace=0.3)
    revenue_panel(fig.add_subplot(grid[0, :]), s)                         # top panel: the full width
    channel_panel(fig.add_subplot(grid[1, 0]), s["by_channel"])
    ratings_panel(fig.add_subplot(grid[1, 1]), s["ratings"], (df["satisfaction"] >= 4).mean())
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return s["by_channel"].index[-1], round(float(s["smoothed"].iloc[-1]), 1)

print(dashboard(df, "figures/ch04-dashboard.png"))
```
<!--output-->
```text
('Website', 1433.7)
```

![The dashboard produced by the function: three panels, each with a title that states its conclusion.](figures/ch04-dashboard.png)

**Reading the result.** Revenue is trending up (\$1,080 → \$1,434 per week as a moving average), the Website and the Shop each account for more than a third of sales, and three customers out of four are satisfied (4 or 5). That is the complete path: from raw data to tables (pandas), then to figures ready to drop into a report, in a script you can run again every week.

### Application 4.7 — The shop's module and its tests (section 4.6)

**Goal.** Build a small object-oriented module and its test suite, as in a real project. We write files from a terminal (`cat > file <<'EOF' … EOF`) and run `pytest`.

Business rules, checked **by hand** before coding: 19% tax; 2 soaps at \$20 and 1 tray at \$30 come to \$70 before tax, that is, $70\times1.19=83.30$ dollars with tax; with a 10% discount on the price before tax: \$63 before tax, that is, \$74.97 with tax; on the website, delivery costs \$7, **free** from \$100 with tax; pickup at the shop is free.

**Step 1: the discount** (the file `discounts.py`, which the module will import):

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    """Price after a discount of `rate` (0.25 for 25%)."""
    if not 0 <= rate <= 1:
        raise ValueError(f"the rate must be between 0 and 1, got {rate}")
    return price * (1 - rate)
EOF
echo "discounts.py written"
```
<!--output-->
```text
discounts.py written
```

**Step 2: the classes** `Item` (immutable and validated) and `Cart`:

```bash
cat > shop.py <<'EOF'
"""Minimal object model of the shop."""
from dataclasses import dataclass, field

from discounts import discounted_price

TAX = 0.19
FREE_SHIPPING_THRESHOLD = 100.0     # $, cart with tax
WEBSITE_SHIPPING_FEE = 7.0          # $


@dataclass(frozen=True)             # frozen: an item can no longer be changed once created
class Item:
    """An item in the catalog: a name and a price before tax ($)."""
    name: str
    price_before_tax: float

    def __post_init__(self) -> None:
        if self.price_before_tax < 0:
            raise ValueError(f"negative price for {self.name!r}: {self.price_before_tax}")

EOF
echo "item written"
```
<!--output-->
```text
item written
```

Then the **cart** (we append to the file with `>>`):

```bash
cat >> shop.py <<'EOF'


@dataclass
class Cart:
    """A cart: lines of (item, quantity)."""
    lines: list = field(default_factory=list)

    def add(self, item: Item, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("the quantity must be strictly positive")
        self.lines.append((item, quantity))

    def __len__(self) -> int:           # len(cart) = total number of units
        return sum(quantity for _, quantity in self.lines)

    def total_before_tax(self) -> float:
        return sum(item.price_before_tax * quantity for item, quantity in self.lines)

    def total_with_tax(self, discount: float = 0.0) -> float:
        """Total with tax rounded to the cent, after a discount on the price before tax."""
        return round(discounted_price(self.total_before_tax(), discount) * (1 + TAX), 2)
EOF
```

**Step 3: the orders** (inheritance: the website order redefines only the shipping fee):

```bash
cat >> shop.py <<'EOF'


class Order:
    """An order placed at the shop: free pickup."""

    def __init__(self, cart: Cart) -> None:
        self.cart = cart

    def shipping_fee(self) -> float:
        return 0.0

    def amount_due(self) -> float:
        return round(self.cart.total_with_tax() + self.shipping_fee(), 2)


class WebsiteOrder(Order):
    """An order placed on the website: $7 delivery, free from $100 with tax."""

    def shipping_fee(self) -> float:
        if self.cart.total_with_tax() >= FREE_SHIPPING_THRESHOLD:
            return 0.0
        return WEBSITE_SHIPPING_FEE
EOF
echo "module written: $(wc -l < shop.py) lines"
```
<!--output-->
```text
module written: 63 lines
```

**Step 4: the tests.** Each business rule checked by hand becomes a test (the *Arrange – Act – Assert* pattern):

```bash
cat > test_shop.py <<'EOF'
import pytest

from shop import Cart, Item, Order, WebsiteOrder


@pytest.fixture
def cart():
    """The example cart: 2 soaps at $20 + 1 tray at $30."""
    c = Cart()
    c.add(Item("soap", 20.0), 2)
    c.add(Item("tray", 30.0))
    return c


def test_number_of_units(cart):
    assert len(cart) == 3


def test_total_before_tax(cart):
    assert cart.total_before_tax() == 70.0
EOF
```

```bash
cat >> test_shop.py <<'EOF'


def test_total_with_tax(cart):
    assert cart.total_with_tax() == pytest.approx(83.30)


def test_total_with_tax_and_discount(cart):
    assert cart.total_with_tax(discount=0.10) == pytest.approx(74.97)
EOF
```

```bash
cat >> test_shop.py <<'EOF'


@pytest.mark.parametrize("quantity", [0, -2])
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Cart().add(Item("soap", 20.0), quantity)


def test_negative_price_rejected():
    with pytest.raises(ValueError):
        Item("gift", -1.0)


EOF
```

Finally the order tests: free pickup, paid delivery below the threshold, free delivery above it.

```bash
cat >> test_shop.py <<'EOF'


def test_shop_pickup_is_free(cart):
    assert Order(cart).amount_due() == pytest.approx(83.30)


def test_delivery_charged_below_threshold(cart):
    assert WebsiteOrder(cart).amount_due() == pytest.approx(90.30)      # 83.30 + 7


def test_delivery_free_above_threshold(cart):
    cart.add(Item("gift set", 20.0))                  # $90 before tax -> $107.10 with tax
    assert WebsiteOrder(cart).amount_due() == pytest.approx(107.10)
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
..........                                                               [100%]
10 passed
```

**Step 5: break it to see.** Let us put one zero too many in the free-delivery threshold (a plausible typo) and run the tests again: only one should turn red, the one that protects precisely this rule. Then we put the right value back.

```bash
sed -i 's/FREE_SHIPPING_THRESHOLD = 100.0/FREE_SHIPPING_THRESHOLD = 1000.0/' shop.py
python -m pytest -q --color=no --tb=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -2
sed -i 's/FREE_SHIPPING_THRESHOLD = 1000.0/FREE_SHIPPING_THRESHOLD = 100.0/' shop.py
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -1
```
<!--output-->
```text
FAILED test_shop.py::test_delivery_free_above_threshold - assert 114.1 == 107...
1 failed, 9 passed
10 passed
```

**Step 6: test an analysis function.** The average order value by channel, tested on a small table whose answer we know by hand (Website: $(10+30)/2=20$; Shop: 50):

```bash
cat > analysis.py <<'EOF'
import pandas as pd


def average_order_by_channel(orders: pd.DataFrame) -> pd.Series:
    """Average order amount for each sales channel."""
    return orders.groupby("channel")["amount"].mean()
EOF
cat > test_analysis.py <<'EOF'
import pandas as pd
import pytest

from analysis import average_order_by_channel


def test_average_order_by_channel():
    small = pd.DataFrame({"channel": ["Website", "Website", "Shop"], "amount": [10.0, 30.0, 50.0]})
    result = average_order_by_channel(small)
    assert result["Website"] == pytest.approx(20.0)     # (10 + 30) / 2
    assert result["Shop"] == pytest.approx(50.0)        # a single order
EOF
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -1
```
<!--output-->
```text
11 passed
```

**Reading the result.** The tests check the values worked out by hand (83.30, 74.97, 90.30 and 107.10). All eleven tests (ten for the module, one for the analysis) pass; when we break the threshold, only one turns red ("1 failed, 9 passed"), the one that protects precisely this rule, and once the right value is back, everything is green again. In a real project, you put the code in `src/` and the tests in `tests/`, and `pytest` then finds the `test_*.py` files on its own.

### Application 4.8 — Association rules: which products are bought together? (section 4.8.7)

**Goal.** The owner would like to know which products are **often bought together**, so she can offer bundles. The catalog has 40 products. Listing every *possible* basket is out of reach ($\binom{40}{10}=847{,}660{,}528$ for 10-product baskets alone); but we only need the baskets **actually bought**: we count, basket by basket, the pairs each one contains.

The data are simulated (20,000 baskets of 2 to 5 products, plus the pair 7 + 12 bought together by 15% of customers):

```python
from collections import Counter
from itertools import combinations

rng = np.random.default_rng(21)
baskets = []
for _ in range(20_000):
    size = int(rng.integers(2, 6))                            # between 2 and 5 products
    basket = set(rng.choice(40, size=size, replace=False).tolist())
    if rng.random() < 0.15:                                   # 15% of customers buy the pair 7 + 12
        basket |= {7, 12}
    baskets.append(sorted(basket))
print(len(baskets), "baskets; example:", baskets[0])
```
<!--output-->
```text
20000 baskets; example: [7, 12, 15, 24, 29]
```

**Step 1: count the pairs and the products.**

```python
pairs, products = Counter(), Counter()
for basket in baskets:
    products.update(basket)
    pairs.update(combinations(basket, 2))                     # all the pairs IN the basket
print("pairs counted:", sum(pairs.values()))
print(pairs.most_common(3))
```
<!--output-->
```text
pairs counted: 120761
[((7, 12), 3017), ((7, 8), 395), ((5, 12), 392)]
```

**Step 2: three measures.** For a pair $(a,b)$: the **support** is the share of baskets that contain *both*; the **confidence** of $a\Rightarrow b$ is the share of baskets containing $a$ that also contain $b$; the **lift** compares this confidence with the share of $b$ among all baskets (a lift of 1 means "no link", a large lift means that $a$ and $b$ go together far more than chance would have it).

```python
n = len(baskets)

def measures(a, b):
    support = pairs[(a, b)] / n
    confidence = pairs[(a, b)] / products[a]
    lift = confidence / (products[b] / n)
    return round(support, 3), round(confidence, 3), round(lift, 2)

print("pair (7, 12):", measures(7, 12))        # support, confidence, lift
print("pair (7, 8) :", measures(7, 8))
```
<!--output-->
```text
pair (7, 12): (0.151, 0.687, 3.11)
pair (7, 8) : (0.02, 0.09, 1.0)
```

**Reading the result.** The pair $(7,12)$ clearly stands out: it is present in 15.1% of baskets (support), 68.7% of the baskets that contain product 7 also contain product 12 (confidence), and the lift is 3.11: 7 and 12 go together three times more often than chance would have it. By contrast, a pair due to chance such as $(7,8)$ has a lift of 1.0 (no link). The method is **linear** in the number of baskets: each basket of $k$ products provides $\binom k2$ pairs. This is exactly the idea behind recommendation algorithms: we count what really happened, we do not explore what could have happened.

## Exercises

> 🧭 ⭐ = direct application, ⭐⭐ = reasoning, ⭐⭐⭐ = synthesis. Exercises 4.2 and 4.3 extend application 4.1; exercises 4.13 and 4.14 go back to the optional sections 4.6 and 4.8. The solutions are at the end of the chapter.

### Exercise 4.1 ⭐ — Dictionaries and loops (section 4.1)

Five orders `(channel, amount)`: `("Website", 40)`, `("Social", 25)`, `("Website", 60)`, `("Shop", 100)`, `("Social", 35)`. Work out by hand the revenue of each channel and its share of the total. Then write the program with a dictionary and a loop, without any library.

### Exercise 4.2 ⭐⭐ — A product missing from the catalog (section 4.1.10)

Go back to the cash register program. (a) What happens with the cart `[("bowl", 2), ("vase", 1)]`? (b) Display a **friendly** message (name of the offending product and list of available products) instead of crashing. (c) Variant: ignore unknown products, compute the total with tax of the rest of the cart and list what was ignored. What total with tax do you expect by hand?

### Exercise 4.3 ⭐⭐ — A promo code (section 4.1.10)

The owner creates the code `WELCOME15` (15% off the price before tax) and the code `SCHOOL5` (5%). The rule: the promo discount **does not add up** with the loyalty discount (10% above \$100); the **better of the two** applies. An unknown code is ignored, with a message. Work out by hand the total with tax of the cart "2 bowls, 1 tray, 3 candles" with `WELCOME15`, then that of "2 cups" with the same code, and check with code.

### Exercise 4.4 ⭐ — R (section 4.2)

What share of orders is "satisfied" (rating $\geq 4$) in each channel? (a) On the ratings `5, 4, 2, 3, 5` of the example, work out the share by hand. (b) Answer for `data/orders.csv` in base R (`tapply` on a logical test), then (c) with `dplyr`, and (d) check the result with pandas.

### Exercise 4.5 ⭐ — A stack (section 4.3.3)

Reverse Polish notation (RPN) writes the operator **after** its operands: `3 4 +` means $3+4$. It is evaluated with a stack and needs no parentheses. (a) Evaluate by hand `3 4 + 2 *`, then `5 1 2 + 4 * + 3 -`. (b) Write the evaluation function. (c) The price with tax of an item at \$80 before tax with a 10% discount is written `80 1 0.1 - * 1.19 *`: compute it. (d) What should the function do when given `3 +`?

### Exercise 4.6 ⭐⭐ — A queue with two packers (section 4.3.3)

Six orders arrive at minutes 0, 1, 2, 3, 10 and 11; packing an order takes 4 minutes. Work out by hand the wait of each order (a) with **one** packer, (b) with **two**, then write the simulation. Hint: for each packer, remember the moment when they will be free; the next order goes to whoever is free **earliest** (the `heapq` module knows how to find the smallest element).

### Exercise 4.7 ⭐⭐ — A variant of binary search (section 4.3.5)

`bisect_left(items, x)` returns the **first** position where $x$ could be inserted in a sorted list. (a) Work out this position by hand for $x=2$ in `[1, 2, 2, 2, 5]`. (b) Write your own version with binary search, stating its invariant. (c) Use it to find the number of orders with a rating of 5 in the sorted `satisfaction` column, and compare with `Counter`. (d) Check your function against `bisect_left` on 1,000 random lists.

### Exercise 4.8 ⭐ — Stable sort (section 4.3.6)

Arrange the orders `("Website", 40.1)`, `("Shop", 65.8)`, `("Website", 19.6)`, `("Shop", 17.4)`, `("Social", 30.1)`, `("Website", 75.0)` **by ascending channel and then, within each channel, by descending amount**, using only calls to `sorted`. In which order should you chain the two sorts? What happens if you swap them?

### Exercise 4.9 ⭐ — NumPy and broadcasting (section 4.4)

The quantities sold over three days for (bowl, cup, tray, candle) are the rows of $Q=\begin{pmatrix}2&0&1&3\\1&1&0&0\\0&4&2&1\end{pmatrix}$, and the prices before tax are `[12.5, 8, 45, 15.9]`. (a) Work out by hand the revenue of each day. (b) A promotion takes `[0, 10%, 0, 20%]` off the prices; recompute the daily revenue **in a single line** thanks to broadcasting. (c) Which product sold best in number of units?

### Exercise 4.10 ⭐⭐ — groupby and dates (section 4.4)

Six sales: (Jan 5, Website, 30), (Jan 20, Social, 50), (Feb 2, Website, 70), (Feb 10, Website, 20), (Feb 11, Shop, 100), (Mar 1, Social, 40). (a) Draw up by hand the **month × channel** table of amounts and the monthly totals. (b) Obtain it with `pivot_table`. (c) On the 400 orders (with the `date` and `customer_id` columns simulated in 4.4.5), which month brings in the most, and which day of the week has the most orders?

### Exercise 4.11 ⭐⭐ — Joins and dormant customers (section 4.4.10)

(a) Four orders carry the customer numbers `1, 1, 3, 5`; the customer table contains numbers 1 to 5. Who has never ordered? (b) On the book's data (the `customers` table of 4.4.10), how many customers have **no** orders? Answer in two ways: with `isin`, then with a `left` join and a count of the missing values. (c) What is the revenue by city?

### Exercise 4.12 ⭐⭐ — An honest chart (section 4.5)

Draw the average amount by channel as bars **sorted in descending order**, with an axis that starts at zero, a title that states the message, and axes named with their unit. Check with code that the bar heights really are the means, that the axis starts at 0 and that the file is saved. Name two defects that a version with a truncated axis and a 3D pie chart would have.

### Exercise 4.13 ⭐⭐ — A unit test (section 4.6)

The delivery rule: pickup at the shop is free; on the Website or Social, \$7, **free from \$100 with tax** (100 included); an unknown channel is an error. (a) List the cases to test, thinking about the **boundaries**. (b) Write the function **with the classic defect** (`>` instead of `>=`) and the tests with `pytest`; observe the failure. (c) Fix it and run again.

### Exercise 4.14 ⭐⭐⭐ — The cost of an algorithm (section 4.8)

We want to count the **pairs of orders placed by the same customer**. (a) How many pairs of orders are there in total among $n=400$? And among $n=800$? What is the factor? (b) Write the "double loop" version and count its iterations. (c) Write an $O(n)$ version with a dictionary of counters (a customer with $c$ orders produces $c(c-1)/2$ pairs). (d) Check that they give the same result. (e) Use the formula to estimate the number of iterations of the double loop for one million orders.

## Solutions

### Solution 4.1

Website: $40+60=100$; Social: $25+35=60$; Shop: $100$. Total: $260$. Shares: $100/260\approx38.5\%$ for the Website, $60/260\approx23.1\%$ for Social, $38.5\%$ for the Shop (the shares must add up to 100%, up to rounding).

```python
orders = [("Website", 40), ("Social", 25), ("Website", 60), ("Shop", 100), ("Social", 35)]
revenue = {}
for channel, amount in orders:
    revenue[channel] = revenue.get(channel, 0) + amount          # .get avoids the KeyError the first time
total = sum(revenue.values())
for channel, value in sorted(revenue.items()):
    print(f"{channel:<10} {f"${value}":>5}   {value / total:6.1%}")
print("total:", total, "| sum of shares:", round(sum(v / total for v in revenue.values()), 6))
```
<!--output-->
```text
Shop        $100    38.5%
Social       $60    23.1%
Website     $100    38.5%
total: 260 | sum of shares: 1.0
```

### Solution 4.2

(a) The program looks up `CATALOG["vase"]`, which does not exist: Python stops with `KeyError: 'vase'` (see 4.1.8 of the book). (b) We catch the error with `try / except KeyError`, and use the offending key that the exception carries. (c) We separate known products from unknown ones **before** calculating. By hand: 2 bowls $=25$ dollars before tax, below the discount threshold; tax $25\times0.19=4.75$; total with tax \$29.75.

```python
CATALOG = {"bowl": 12.5, "cup": 8.0, "tray": 45.0, "candle": 15.9}     # identical to 4.1.10
TAX, DISCOUNT_THRESHOLD, DISCOUNT_RATE = 0.19, 100, 0.10


def subtotal(cart):
    return sum(CATALOG[name] * qty for name, qty in cart)


def discount(before_tax):
    return before_tax * DISCOUNT_RATE if before_tax > DISCOUNT_THRESHOLD else 0.0


cart = [("bowl", 2), ("vase", 1)]
try:
    subtotal(cart)
except KeyError as e:
    print("(a) KeyError, offending key:", e)
    print(f"(b) Sorry, {e.args[0]!r} is not in the catalog. Available: {', '.join(sorted(CATALOG))}.")


```
<!--output-->
```text
(a) KeyError, offending key: 'vase'
(b) Sorry, 'vase' is not in the catalog. Available: bowl, candle, cup, tray.
```

For variant (c), we separate known products from unknown ones **before** calculating:

```python
def careful_total(cart):
    """Returns (total with tax, list of ignored products)."""
    known = [(name, qty) for name, qty in cart if name in CATALOG]
    ignored = [name for name, _ in cart if name not in CATALOG]
    before_tax = subtotal(known)
    net = before_tax - discount(before_tax)
    return round(net * (1 + TAX), 2), ignored


print("(c)", careful_total(cart))
```
<!--output-->
```text
(c) (29.75, ['vase'])
```

We find the \$29.75 worked out by hand, and `'vase'` is reported as ignored. The choice between "reject the cart" (b) and "ignore and report" (c) is a **business decision**, not a technical one: what matters is never to swallow an error in silence.

> ⚠️ **Pitfall.** A bare `except:` (with no error type) catches *everything*, including your own typos: catch only the error you **expect** (`KeyError`, `ValueError`…).

### Solution 4.3

The cart from 4.1.10: subtotal before tax $=117.70$. Loyalty discount: $10\%$, or \$11.77; promo discount: $15\%$, or \$17.655. We keep the better one, the promo: net $=117.70\times0.85=100.045$; with tax $=100.045\times1.19=119.05355\approx119.05$ dollars (against \$126.06 without a code). The cart of 2 cups: before tax $=16$, no loyalty discount (below \$100), 15% promo: net $=13.60$, with tax $=13.60\times1.19=16.184\approx16.18$ dollars.

```python
CODES = {"WELCOME15": 0.15, "SCHOOL5": 0.05}


def total_with_tax(cart, code=None):
    before_tax = subtotal(cart)
    rate = DISCOUNT_RATE if before_tax > DISCOUNT_THRESHOLD else 0.0       # loyalty discount
    if code is not None:
        if code in CODES:
            rate = max(rate, CODES[code])                  # the better of the two, never both
        else:
            print(f"  unknown code {code!r}: ignored")
    return round(before_tax * (1 - rate) * (1 + TAX), 2)


big = [("bowl", 2), ("tray", 1), ("candle", 3)]
print("big cart, no code   :", total_with_tax(big))
print("big cart, WELCOME15 :", total_with_tax(big, "WELCOME15"))
print("big cart, SCHOOL5   :", total_with_tax(big, "SCHOOL5"), "(the 10% loyalty discount is better)")
print("2 cups, WELCOME15   :", total_with_tax([("cup", 2)], "WELCOME15"))
print("2 cups, bogus code  :", total_with_tax([("cup", 2)], "PROMO99"))
assert total_with_tax(big, "WELCOME15") == 119.05 and total_with_tax([("cup", 2)], "WELCOME15") == 16.18
```
<!--output-->
```text
big cart, no code   : 126.06
big cart, WELCOME15 : 119.05
big cart, SCHOOL5   : 126.06 (the 10% loyalty discount is better)
2 cups, WELCOME15   : 16.18
  unknown code 'PROMO99': ignored
2 cups, bogus code  : 19.04
```

The values agree with the hand calculation. Notice the third case: `SCHOOL5` (5%) is **worse** than the loyalty discount (10%), so the total stays the same as without a code.

### Solution 4.4

(a) Ratings $5,4,2,3,5$: three out of five are $\ge4$, that is, $60\%$. (b) In R, a logical test is `TRUE` (1) or `FALSE` (0): the **mean** of a logical test is therefore the **proportion** of `TRUE`. (c) The `dplyr` version. (d) The check with pandas uses exactly the same idea.

```r
ratings <- c(5, 4, 2, 3, 5)
mean(ratings >= 4)                                       # (a): 0.6

df <- read.csv("data/orders.csv")
round(tapply(df$satisfaction >= 4, df$channel, mean), 3) # (b) base R

suppressPackageStartupMessages(library(dplyr))
df |>                                                    # (c) dplyr
  group_by(channel) |>
  summarise(n = n(), satisfied_share = round(mean(satisfaction >= 4), 3))
```
<!--output-->
```text
[1] 0.6
   Shop  Social Website 
  0.956   0.630   0.696 
# A tibble: 3 × 3
  channel     n satisfied_share
  <chr>   <int>           <dbl>
1 Shop      114           0.956
2 Social    138           0.63 
3 Website   148           0.696
```

```python
orders = pd.read_csv("data/orders.csv")
print((orders["satisfaction"] >= 4).groupby(orders["channel"]).mean().round(3))       # (d) pandas
```
<!--output-->
```text
channel
Shop       0.956
Social     0.630
Website    0.696
Name: satisfaction, dtype: float64
```

The three methods give the same proportions: 95.6% of orders satisfied at the **Shop**, 69.6% on the **Website** and 63.0% on **Social**. The Shop is far ahead: pickup is immediate, and satisfaction drops by about 0.18 point per day of delivery time (4.2.5). This is a description of the sample: to know whether a gap is *significant* would require a test, as in 3.4.

### Solution 4.5

(a) `3 4 + 2 *`: push 3 then 4; `+` pops 4 and 3 and pushes 7; push 2; `*` pops 2 and 7 and pushes 14. Result: $(3+4)\times2=14$. For `5 1 2 + 4 * + 3 -`: stack `[5]`, `[5,1]`, `[5,1,2]`; `+` → `[5,3]`; `4` → `[5,3,4]`; `*` → `[5,12]`; `+` → `[17]`; `3` → `[17,3]`; `-` → `[14]`. That is $5+(1+2)\times4-3=14$. **Watch the order**: for `-` and `/`, the **first** value popped is the **right-hand** operand. (c) $80\times(1-0.1)\times1.19=85.68$ dollars.

```python
def evaluate_rpn(expression):
    operations = {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
                  "*": lambda a, b: a * b, "/": lambda a, b: a / b}
    stack = []
    for token in expression.split():
        if token in operations:
            if len(stack) < 2:
                raise ValueError(f"invalid expression: an operand is missing for {token!r}")
            right = stack.pop()                    # the last value pushed is the right-hand operand
            left = stack.pop()
            stack.append(operations[token](left, right))
        else:
            stack.append(float(token))
    if len(stack) != 1:
        raise ValueError("invalid expression: several values are left on the stack")
    return stack[0]


print(evaluate_rpn("3 4 + 2 *"))
print(evaluate_rpn("5 1 2 + 4 * + 3 -"))
print(round(evaluate_rpn("80 1 0.1 - * 1.19 *"), 2))
try:
    evaluate_rpn("3 +")
except ValueError as e:
    print("(d) ValueError:", e)
```
<!--output-->
```text
14.0
14.0
85.68
(d) ValueError: invalid expression: an operand is missing for '+'
```

(d) With `3 +`, the stack holds only one value when `+` arrives: the function must **report the error** rather than crash obscurely on a `pop` from an empty stack.

### Solution 4.6

(a) One packer (free at 0, 4, 8, 12, …): starts 0, 4, 8, 12, 16, 20; waits $0,3,6,9,6,9$; average $33/6=5.5$ min. (b) Two packers, with the orders numbered from 0: order 0 starts at 0 (packer A, free at 4); order 1 starts at 1 (B, free at 5), wait 0; order 2 waits for A until 4: wait 2 (A free at 8); order 3 waits for B until 5: wait 2 (B free at 9); order 4 (arrival 10) finds everyone free: wait 0; order 5 (arrival 11) finds B free since 9: wait 0. Waits $0,0,2,2,0,0$; average $4/6\approx0.67$ min.

```python
import heapq
from collections import deque


def simulate(arrivals, duration, packers):
    free = [0] * packers                       # when each packer will be free (a "heap")
    heapq.heapify(free)
    queue = deque(arrivals)
    waits = []
    while queue:
        arrival = queue.popleft()              # first come, first served
        free_at = heapq.heappop(free)          # the packer who is free earliest
        start = max(arrival, free_at)
        waits.append(start - arrival)
        heapq.heappush(free, start + duration)
    return waits


arrivals = [0, 1, 2, 3, 10, 11]
for k in (1, 2):
    w = simulate(arrivals, 4, k)
    print(f"{k} packer(s): waits {w} | average {sum(w) / len(w):.2f} min")
```
<!--output-->
```text
1 packer(s): waits [0, 3, 6, 9, 6, 9] | average 5.50 min
2 packer(s): waits [0, 0, 2, 2, 0, 0] | average 0.67 min
```

Doubling the staff divides the average wait **by more than eight** (from 5.5 to 0.67 minutes): queues are nonlinear, and that is what the theory mentioned in chapter 2 studies.

### Solution 4.7

(a) In `[1, 2, 2, 2, 5]`, the first position where 2 can be inserted without breaking the order is index 1 (just before the first 2). (b) We look for the **smallest index $p$ such that `items[p] >= x`** (or $n$ if there is none). *Invariant:* all the elements at indices $<lo$ are $<x$ and all those at indices $\ge hi$ are $\ge x$. *Initialization:* $lo=0$, $hi=n$ (empty zones). *Maintenance:* if `items[m] < x`, all the elements at indices $\le m$ are $<x$ (sorted list), so $lo=m+1$; otherwise all those at indices $\ge m$ are $\ge x$, so $hi=m$. *Termination:* the zone $[lo,hi)$ loses at least half its size at each step. On exit $lo=hi$, and the invariant says that $lo$ is the answer. By hand for $x=2$: $[lo,hi)=[0,5)$, $m=2$, `items[2]=2` is not $<2$, so $hi=2$; $m=1$, same thing, $hi=1$; $m=0$, `items[0]=1<2`, so $lo=1$; $lo=hi=1$: the answer is 1. (c) Ratings are whole numbers: the number of 5s is `first_position(items, 6) − first_position(items, 5)`; the code finds 104 ratings of 5 out of 400, as does `Counter`.

```python
import bisect
import random
from collections import Counter


def first_position(items, x):
    lo, hi = 0, len(items)
    while lo < hi:
        m = (lo + hi) // 2
        if items[m] < x:
            lo = m + 1
        else:
            hi = m
    return lo


```

Let us check (a) and (c), then compare the function with `bisect_left` on 1,000 random lists:

```python
print("(a)", first_position([1, 2, 2, 2, 5], 2), "| occurrences of 2:",
      first_position([1, 2, 2, 2, 5], 3) - first_position([1, 2, 2, 2, 5], 2))

ratings = sorted(pd.read_csv("data/orders.csv")["satisfaction"])
fives = first_position(ratings, 6) - first_position(ratings, 5)
print("(c) ratings of 5:", fives, "| Counter:", Counter(ratings)[5])

random.seed(1)
for _ in range(1000):
    items = sorted(random.choices(range(20), k=random.randint(0, 30)))
    x = random.randint(-1, 21)
    assert first_position(items, x) == bisect.bisect_left(items, x)
print("(d) 1000 random lists: same answer as bisect_left")
```
<!--output-->
```text
(a) 1 | occurrences of 2: 3
(c) ratings of 5: 104 | Counter: 104
(d) 1000 random lists: same answer as bisect_left
```

### Solution 4.8

Both sorts are **stable**: the second preserves the order produced by the first for tied elements. So you must sort first by the **secondary** criterion (descending amount), then by the **main** one (channel).

```python
some_orders = [("Website", 40.1), ("Shop", 65.8), ("Website", 19.6), ("Shop", 17.4), ("Social", 30.1), ("Website", 75.0)]
right = sorted(sorted(some_orders, key=lambda o: o[1], reverse=True), key=lambda o: o[0])
print("secondary, then main:")
for o in right:
    print("  ", o)
wrong = sorted(sorted(some_orders, key=lambda o: o[0]), key=lambda o: o[1], reverse=True)
print("the other way round (wrong):")
for o in wrong:
    print("  ", o)
```
<!--output-->
```text
secondary, then main:
   ('Shop', 65.8)
   ('Shop', 17.4)
   ('Social', 30.1)
   ('Website', 75.0)
   ('Website', 40.1)
   ('Website', 19.6)
the other way round (wrong):
   ('Website', 75.0)
   ('Shop', 65.8)
   ('Website', 40.1)
   ('Social', 30.1)
   ('Website', 19.6)
   ('Shop', 17.4)
```

The right result is Shop (65.8 then 17.4), Social (30.1), Website (75.0, 40.1, 19.6). In the swapped version, the last sort is the one on amounts: the channels are mixed up, and their order is preserved only for equal amounts, which does not happen here. An equivalent shortcut: `sorted(some_orders, key=lambda o: (o[0], -o[1]))`.

### Solution 4.9

(a) Day 1: $2\times12.5+0\times8+1\times45+3\times15.9=25+45+47.7=117.7$. Day 2: $12.5+8=20.5$. Day 3: $4\times8+2\times45+15.9=32+90+15.9=137.9$. (b) Discounted prices: $12.5,\;7.2,\;45,\;12.72$. Day 1: $25+45+3\times12.72=108.16$; day 2: $12.5+7.2=19.7$; day 3: $4\times7.2+90+12.72=131.52$. (c) Units per product (sum of the columns): $3,\,5,\,3,\,4$: the cup.

```python
import numpy as np

Q = np.array([[2, 0, 1, 3], [1, 1, 0, 0], [0, 4, 2, 1]])
prices = np.array([12.5, 8, 45, 15.9])
promo = np.array([0, 0.10, 0, 0.20])

print("(a) revenue per day       :", Q @ prices)
print("(b) revenue with promotion:", (Q * (prices * (1 - promo))).sum(axis=1))
print("    shapes:", Q.shape, "*", prices.shape, "->", (Q * prices).shape, "(the vector is repeated on each row)")
products = ["bowl", "cup", "tray", "candle"]
print("(c) units per product:", {p: int(q) for p, q in zip(products, Q.sum(axis=0))}, "-> best:", products[Q.sum(axis=0).argmax()])
```
<!--output-->
```text
(a) revenue per day       : [117.7  20.5 137.9]
(b) revenue with promotion: [108.16  19.7  131.52]
    shapes: (3, 4) * (4,) -> (3, 4) (the vector is repeated on each row)
(c) units per product: {'bowl': 3, 'cup': 5, 'tray': 3, 'candle': 4} -> best: cup
```

`Q * prices` works because the shapes $(3,4)$ and $(4,)$ are **compatible**: NumPy "stretches" the vector over the three rows (broadcasting, 4.4.3). `axis=1` sums **across the columns**, that is, it produces one total per row (per day).

### Solution 4.10

(a) January: Social 50, Website 30, Shop 0 (total 80). February: Website $70+20=90$, Shop 100 (total 190). March: Social 40 (total 40). (b) and (c):

```python
mini = pd.DataFrame({
    "date": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-02-02", "2026-02-10", "2026-02-11", "2026-03-01"]),
    "channel": ["Website", "Social", "Website", "Website", "Shop", "Social"],
    "amount": [30, 50, 70, 20, 100, 40],
})
mini["month"] = mini["date"].dt.month
tab = mini.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum", fill_value=0)
tab["total"] = tab.sum(axis=1)
print(tab)

```
<!--output-->
```text
channel  Shop  Social  Website  total
month                                
1           0      50       30     80
2         100       0       90    190
3           0      40        0     40
```

On the 400 orders (the `df` table from the setup, with its `date` and `customer_id` columns):

```python
# --- the 400 orders (the `df` table from the setup)
df["month"] = df["date"].dt.month

by_month = df.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum", fill_value=0).round(0)
by_month["total"] = by_month.sum(axis=1)
print()
print(by_month)
print("month with the highest revenue:", by_month["total"].idxmax(), f"(${by_month['total'].max():,.0f})")

names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df["date"].dt.dayofweek.value_counts().sort_index()
print()
print({names[j]: int(n) for j, n in by_day.items()})
print("busiest day:", names[by_day.idxmax()])
```
<!--output-->
```text

channel    Shop  Social  Website   total
month                                   
1        1861.0   853.0   1483.0  4197.0
2        1316.0  1366.0   1863.0  4545.0
3        1948.0  2073.0   2037.0  6058.0
4        1648.0   998.0   1752.0  4398.0
5        1755.0  1473.0   1672.0  4900.0
month with the highest revenue: 3 ($6,058)

{'Monday': 53, 'Tuesday': 63, 'Wednesday': 65, 'Thursday': 53, 'Friday': 51, 'Saturday': 52, 'Sunday': 63}
busiest day: Wednesday
```

The table drawn up by hand is reproduced exactly by `pivot_table` (`fill_value=0` replaces the empty cells with 0 instead of `NaN`). On the 400 orders, **March** is the month with the highest revenue (\$6,058). Be careful, though, when comparing months that are **unequally covered**: our data run from January 5 to May 24, so January (27 days) and May (24 days) are incomplete, whereas March is complete: an incomplete month is a classic trap when reading results. As for the day of the week, the 140 days of the period contain exactly 20 Mondays, 20 Tuesdays, and so on; since the dates were drawn **at random and uniformly**, the gaps (from 51 orders on Friday to 65 on Wednesday) are nothing but sampling chance. With real sales, such differences would guide opening hours; here, you must be careful not to "interpret" them.

### Solution 4.11

(a) Numbers 2 and 4 do not appear in any order: these are the **dormant** customers. (b) and (c):

```python
few_customers = pd.DataFrame({"customer_id": [1, 2, 3, 4, 5]})
few_orders = pd.DataFrame({"customer_id": [1, 1, 3, 5]})
print("(a) no orders:", few_customers[~few_customers["customer_id"].isin(few_orders["customer_id"])]["customer_id"].tolist())

rng_c = np.random.default_rng(11)                                   # same recipe as in 4.4.10
customers = pd.DataFrame({
    "customer_id": np.arange(1, 126),
    "city": rng_c.choice(["City H", "City F", "City G", "City E", "City B"], size=125, p=[0.4, 0.2, 0.2, 0.1, 0.1]),
})

# method 1: isin
dormant1 = customers[~customers["customer_id"].isin(df["customer_id"])]
# method 2: "left" join from the customers to the number of orders per customer
order_counts = df.groupby("customer_id").size().rename("order_count").reset_index()
joined = customers.merge(order_counts, on="customer_id", how="left")
dormant2 = joined[joined["order_count"].isna()]
print("(b) dormant customers:", len(dormant1), "=", len(dormant2), "| identical:",
      dormant1["customer_id"].tolist() == dormant2["customer_id"].tolist())
print("    including customers 121 to 125:", sorted(set(range(121, 126)) & set(dormant1["customer_id"])))

city_revenue = df.merge(customers, on="customer_id", how="left").groupby("city")["amount"].sum().round(0).sort_values(ascending=False)
print("(c) revenue by city:")
print(city_revenue)
print("sum:", city_revenue.sum(), "| total of the orders:", round(df["amount"].sum()))
```
<!--output-->
```text
(a) no orders: [2, 4]
(b) dormant customers: 11 = 11 | identical: True
    including customers 121 to 125: [121, 122, 123, 124, 125]
(c) revenue by city:
city
City H    10491.0
City G     5492.0
City F     4518.0
City E     2352.0
City B     1245.0
Name: amount, dtype: float64
sum: 24098.0 | total of the orders: 24098
```

The final consistency check (the **sum by city equals the total**) is a reflex: a join that duplicated or lost rows (duplicate keys, or keys missing with `inner`) would silently distort the totals. That is why we specify `how="left"` when we want to keep all the orders. Eleven customers out of 125 have never ordered: the five customers 121 to 125 (dormant **by construction**, as the result confirms) and six others that chance left out. City H alone brings in nearly 44% of the revenue.

### Solution 4.12

The message is visible at a glance if the bars are sorted and the axis starts at zero (the length of the bar carries the information, see 4.5.6).

```python
import os
import tempfile
import matplotlib.pyplot as plt

means = df.groupby("channel")["amount"].mean().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(6, 3.4))
bars = ax.bar(means.index, means.values, color="#2a78d6")
ax.bar_label(bars, fmt="%.1f")                                   # value written above each bar
ax.set_ylim(bottom=0)
ax.set_title("The shop has the highest average order value")
ax.set_xlabel("sales channel")
ax.set_ylabel("average amount per order ($)")

path = os.path.join(tempfile.mkdtemp(), "average-order.png")
fig.savefig(path, dpi=150, bbox_inches="tight")

print("order of the bars:", [t.get_text() for t in ax.get_xticklabels()])
print("heights = means:", np.allclose([b.get_height() for b in bars], means.values))
print("vertical axis starts at:", ax.get_ylim()[0])
print("file saved:", os.path.getsize(path) > 0)
plt.close(fig)
```
<!--output-->
```text
order of the bars: ['Shop', 'Website', 'Social']
heights = means: True
vertical axis starts at: 0.0
file saved: True
```

The means by channel are the ones obtained in 4.1.9 (the Shop ahead of the Website, then Social). **Defects of a rigged version:** (1) a truncated axis (for example from \$45 to \$75) would make the Shop's bar look several times taller than Social's, although the real gap is around 50%; (2) a 3D pie chart distorts areas through perspective and forces the eye to compare angles, which it does very badly; for three categories, sorted bars are always easier to read.

### Solution 4.13

(a) Cases to test: shop at any amount (0); Website at 99.99 (7); Website **at exactly 100.00** (0, the boundary); Website at 150 (0); Social at 50 (7); unknown channel (error). The **boundaries** are where bugs hide. (b) The faulty version uses `>`: a cart at exactly \$100.00 would pay \$7.

```bash
cat > shipping_fees.py <<'EOF'
def shipping_fee(channel, total_with_tax):
    """Shipping fee in $: 0 at the shop; otherwise $7, free from $100 with tax."""
    if channel == "Shop":
        return 0.0
    if channel in ("Website", "Social"):
        return 0.0 if total_with_tax > 100 else 7.0      # <-- deliberate defect: should be >=
    raise ValueError(f"unknown channel: {channel!r}")
EOF

```

Next we write the tests, with `pytest.mark.parametrize` to replay the same test on several cases, then we run them:

```bash
cat > test_shipping_fees.py <<'EOF'
import pytest
from shipping_fees import shipping_fee

@pytest.mark.parametrize("channel, total, expected", [
    ("Shop", 20.0, 0.0),
    ("Website", 99.99, 7.0),
    ("Website", 100.0, 0.0),        # the boundary: 100 included
    ("Website", 150.0, 0.0),
    ("Social", 50.0, 7.0),
])
def test_fee(channel, total, expected):
    assert shipping_fee(channel, total) == expected

def test_unknown_channel():
    with pytest.raises(ValueError):
        shipping_fee("Phone", 10.0)
EOF

python -m pytest -q --color=no --tb=short -p no:cacheprovider test_shipping_fees.py 2>&1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
..F...                                                                   [100%]
=================================== FAILURES ===================================
_________________________ test_fee[Website-100.0-0.0] __________________________
test_shipping_fees.py:12: in test_fee
    assert shipping_fee(channel, total) == expected
E   AssertionError: assert 7.0 == 0.0
E    +  where 7.0 = shipping_fee('Website', 100.0)
=========================== short test summary info ============================
FAILED test_shipping_fees.py::test_fee[Website-100.0-0.0] - AssertionError: a...
1 failed, 5 passed
```

The boundary test found the defect: for \$100.00, the function returns 7 instead of 0; the other five tests pass, proof that a "middle" test would have seen nothing. (c) We fix it (`>=`) and run again:

```bash
sed -i 's/total_with_tax > 100 else/total_with_tax >= 100 else/; s/ *# <-- deliberate defect.*//' shipping_fees.py
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_shipping_fees.py 2>&1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
......                                                                   [100%]
6 passed
```

> 🛠️ **Key takeaway.** Test the **boundaries** (just below, exactly at, just above) and the **error cases**. Written once, these tests will protect the \$100 rule from any future regression.

### Solution 4.14

(a) The number of pairs among $n$ elements is $\binom n2=n(n-1)/2$: for $n=400$, $400\times399/2=79{,}800$; for $n=800$, $800\times799/2=319{,}600$. The factor is $319{,}600/79{,}800\approx4.005$: **doubling $n$ quadruples** the work, the signature of an $O(n^2)$ cost. (b)–(d):

```python
from math import comb
import time

ids = df["customer_id"].tolist()                         # the 400 customer numbers (4.4.5)


def pairs_double_loop(ids):
    iterations, pairs = 0, 0
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            iterations += 1
            if ids[i] == ids[j]:
                pairs += 1
    return pairs, iterations


def pairs_dictionary(ids):
    counters = {}
    for c in ids:                                       # a single pass: O(n)
        counters[c] = counters.get(c, 0) + 1
    return sum(k * (k - 1) // 2 for k in counters.values()), len(ids)


```

We compare the two versions on the first 200 orders, then on all 400, and we time them:

```python
for n in (200, 400):
    p1, iterations = pairs_double_loop(ids[:n])
    p2, steps = pairs_dictionary(ids[:n])
    print(f"n = {n}: double loop {iterations:>6} iterations | dictionary {steps:>3} steps | "
          f"same-customer pairs: {p1} = {p2}")

t0 = time.perf_counter(); pairs_double_loop(ids); t1 = time.perf_counter()
pairs_dictionary(ids); t2 = time.perf_counter()
print("the dictionary version is faster:", (t2 - t1) < (t1 - t0))
print("ratio of iterations when n doubles (200 -> 400):", round(79800 / 19900, 2), "for the double loop, 2.0 for the dictionary")
print("(e) for n = 1,000,000:", f"{comb(1_000_000, 2):,}", "iterations of the double loop")
```
<!--output-->
```text
n = 200: double loop  19900 iterations | dictionary 200 steps | same-customer pairs: 212 = 212
n = 400: double loop  79800 iterations | dictionary 400 steps | same-customer pairs: 702 = 702
the dictionary version is faster: True
ratio of iterations when n doubles (200 -> 400): 4.01 for the double loop, 2.0 for the dictionary
(e) for n = 1,000,000: 499,999,500,000 iterations of the double loop
```

Both versions count **the same number of pairs** (702 among the 400 orders, 212 among the first 200), but one makes 79,800 iterations and the other 400 steps. When $n$ goes from 200 to 400, the double loop takes $\approx4$ times longer (19,900 → 79,800), the dictionary only 2 times. For a million orders the double loop would make about $5\times10^{11}$ iterations, that is, hours or even days of computation against a fraction of a second for the dictionary: **same result, two worlds of cost**. Only the time measurement depends on the machine; the boolean "the dictionary is faster" is `True` everywhere, and the iteration counts are exact.
