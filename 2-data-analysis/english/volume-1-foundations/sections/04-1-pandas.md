## 4.1 pandas fundamentals

**pandas** is the Python library that works with tables: reading a file, sorting, filtering, computing new columns, grouping. This section covers its basic operations, one by one, on the shop's orders. It starts with a few words of Python, just enough to read the examples without getting lost.

### 4.1.1 Python in ten minutes

Python is a language in which you **give names to values** (*variables*), then compute with those names. The `=` sign is not a mathematical equality: it stores a value under a name. Everything after a `#` is a comment, which the computer ignores.

```python
price = 19.9                # a decimal number
quantity = 3                # a whole number
total = price * quantity
print(total)
print(round(total, 2))
```
<!--output-->
```text
59.699999999999996
59.7
```

The first result is surprising: the computer calculates in binary, and most decimal numbers cannot be written exactly in binary, hence a tiny residue. To **display** an amount, we round it with `round`. This detail explains why, throughout the chapter, our amounts are rounded to two decimals before they are displayed or compared.

Two structures come up all the time. A **list** holds items in order, between square brackets; you pick one by its position, **starting from zero**. A **dictionary** holds "key: value" pairs between curly braces; you look up a value by its key. A **function** is a recipe with a name: `def` defines it, `return` sends back the result, and the indentation (four spaces) marks off its body.

```python
channels = ["Shop", "Website", "Social"]
discounts = {"SALE": 0.20, "HELLO": 0.10, "LOYALTY": 0.05}

def discounted_price(price, code):
    return price * (1 - discounts.get(code, 0))     # no known code: discount 0

print(channels[0], len(channels), discounts["SALE"])
print(round(discounted_price(49.9, "LOYALTY"), 2), round(discounted_price(49.9, "NONE"), 2))
```
<!--output-->
```text
Shop 3 0.2
47.4 49.9
```

Finally, Python starts out knowing only a small part of what it can do: for the rest, you **import** libraries. The line `import pandas as pd` loads pandas and gives it the nickname `pd`, which everyone uses. Each function in the library is then called as `pd.function_name`.

> 🧭 **In practice.** You do not need to master any more Python than this for what follows: we mostly use pandas, and you learn its operations by practicing them. When an error message appears, read its **last line**: it almost always says what is wrong (a misspelled name, a missing parenthesis).

### 4.1.2 The DataFrame and the Series

In pandas, a table is called a **DataFrame**: rows (the observations), columns (the variables), and each column has **a single type**. A column taken on its own is a **Series**. Reading always follows the same pattern: `pd.read_csv("file.csv")` returns a DataFrame.

```python
orders = pd.read_csv("data/orders.csv")
print(orders.shape)
print(orders.head(3))
```
<!--output-->
```text
(36395, 7)
   order_id  order_date order_time  customer_id  channel  delivery_mode promo_code
0         1  2023-01-01      15:35         2637  Website  Home delivery        NaN
1         2  2023-01-01      16:32           96     Shop   Store pickup        NaN
2         3  2023-01-01      18:07         3490     Shop   Store pickup        NaN
```

`shape` gives the number of rows and columns; `head(3)` shows the first three rows (five if you give no argument). Always look at your data after reading them: this quick glance catches half of the problems. The **type** of each column is given by `dtypes`.

```python
print(orders.dtypes)
```
<!--output-->
```text
order_id         int64
order_date         str
order_time         str
customer_id      int64
channel            str
delivery_mode      str
promo_code         str
dtype: object
```

Numeric columns have type `int64` (whole numbers) or `float64` (decimals). Text has type `str`, since version 3 of pandas; in older versions you would see `object`, and code written for one almost always works with the other. Notice that `order_date` is read as **text**: pandas does not guess that these are dates. We are going to tell it.

### 4.1.3 Reading a file: the arguments that matter

`read_csv` accepts dozens of arguments. A handful is almost always enough.

| Argument | What it is for | Example |
|---|---|---|
| `sep` | the column separator | `sep=";"` (files made with European settings) |
| `decimal` | the decimal mark | `decimal=","` |
| `encoding` | how accented characters are encoded | `encoding="cp1252"` (old Windows files) |
| `parse_dates` | the columns to read as dates | `parse_dates=["order_date"]` |
| `dtype` | force a column's type | `dtype={"customer_id": "str"}` |
| `usecols`, `nrows` | read only some columns, or only the first rows | `usecols=["line_id", "amount"]`, `nrows=1000` |
| `na_values` | the texts to treat as "missing" | `na_values=["n/a", "-"]` |

So we give dates the right type as soon as we read them. Here is the code that loads all the tables we will need in this chapter.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
returns = pd.read_csv("data/returns.csv", parse_dates=["return_date"])
days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
print({name: len(t) for name, t in [("orders", orders), ("lines", lines), ("customers", customers), ("returns", returns)]})
print(orders["order_date"].dtype)
```
<!--output-->
```text
{'orders': 36395, 'lines': 83905, 'customers': 6000, 'returns': 5002}
datetime64[us]
```

The type shown for the date, `datetime64`, is the type for **dates and times**: we can now extract the year, the month, or the day of the week, or compare dates. A well-chosen type at reading time saves hours of work later.

> ⚠️ **Pitfall: an identifier is not a number.** A customer number or an order number is read as a whole number, but you do not add it up or average it: "the average customer number" makes no sense. When an identifier starts with zeros (`00123`), reading it as a whole number removes them: in that case, force `dtype="str"`. Section 5.1 will come back to this distinction between data types.

### 4.1.4 Selecting: columns, rows, cells

There are three ways to point to part of a table. **Square brackets** select **columns**: one name gives a Series, a list of names gives a DataFrame.

```python
channel = orders["channel"]                    # one column: a Series
extract = orders[["order_id", "channel"]]      # two columns: a DataFrame
print(type(channel).__name__, extract.shape)
```
<!--output-->
```text
Series (36395, 2)
```

`.loc` selects by **label** (the names of the rows and columns); `.iloc` selects by **position** (the rank, starting from zero). The two look alike but behave **differently** on one point: with `.loc`, the end bound is **included**; with `.iloc`, it is **excluded**.

```python
print(orders.loc[0:2, ["order_id", "channel"]])
print(orders.iloc[0:2, [0, 4]])
```
<!--output-->
```text
   order_id  channel
0         1  Website
1         2     Shop
2         3     Shop
   order_id  channel
0         1  Website
1         2     Shop
```

The first command returns three rows (labels 0, 1, and 2), the second returns two (positions 0 and 1). This is one of the most common sources of beginners' errors: when in doubt, count the rows you get.

### 4.1.5 Filtering: keeping the rows that meet a condition

Filtering means keeping the rows for which a condition is true. You write the condition as a calculation, which produces a column of true and false values, and you pass it between square brackets. To combine several conditions, use `&` (and), `|` (or), and `~` (not), **with parentheses around each condition** when you write them in a single expression.

How many orders were placed on the website in 2025 with the code `SALE`?

```python
is_website = orders["channel"] == "Website"
in_2025 = orders["order_date"].dt.year == 2025
with_sale = orders["promo_code"] == "SALE"
print(len(orders[is_website & in_2025 & with_sale]))
```
<!--output-->
```text
495
```

Three conditions, each with its own name, are easier to reread than one endless line. The `query` method lets you write the same filter as text, which is often more readable; `isin` tests whether a value belongs to a list; `between` tests whether it falls in an interval (bounds included).

```python
n_query = len(orders.query("channel == 'Website' and order_date >= '2025-01-01' and promo_code == 'SALE'"))
n_isin = orders["channel"].isin(["Shop", "Social"]).sum()
n_nov = orders["order_date"].between("2025-11-01", "2025-11-30").sum()
print(n_query, n_isin, n_nov)
```
<!--output-->
```text
495 20932 1509
```

We find the 495 orders of the first filter again (written another way), then 20,932 orders placed in the shop or on social media, and 1,509 orders in November 2025. Section 4.2 makes the same counts in R.

### 4.1.6 Computed columns and sorting

To create a column, you give it a name and a calculation on other columns, row by row. The `assign` method does this without changing the original table: it returns a **new** table. On the order lines, let us compute the amount before discount and the discount in dollars, then check that the file is consistent.

```python
l2 = lines.assign(
    gross=lambda d: d["quantity"] * d["unit_price"],
    discount_usd=lambda d: d["gross"] * d["discount_pct"] / 100,
)
print((l2["gross"] - l2["discount_usd"] - l2["amount"]).abs().max().round(2))
```
<!--output-->
```text
0.01
```

The notation `lambda d: …` reads "for a table `d`, compute …": it lets the second column use the first one, which has only just been created. The largest gap is no more than one cent (in fact half a cent, shown as `0.01` after rounding): `amount = quantity × price × (1 − discount)` holds for **every** row, up to the rounding of the amount to the cent. The file is consistent, and we can rely on `amount`.

To sort, use `sort_values` and specify the column and the direction. The five most expensive lines:

```python
print(l2.sort_values("amount", ascending=False).head(5)[["line_id", "quantity", "unit_price", "discount_pct", "amount"]])
```
<!--output-->
```text
       line_id  quantity  unit_price  discount_pct  amount
68711    68712         4      157.49             0  629.96
78316    78317         4      157.49             0  629.96
70637    70638         4      157.49             0  629.96
64160    64161         4      157.49             0  629.96
23327    23328         4      152.90             0  611.60
```

### 4.1.7 Missing values and counts

An empty cell is read as **`NaN`** ("not a number"), the pandas missing value. `isna()` detects it, and the sum of the true values gives the number of missing values per column.

```python
print(orders.isna().sum())
```
<!--output-->
```text
order_id             0
order_date           0
order_time           0
customer_id          0
channel              0
delivery_mode        0
promo_code       30652
dtype: int64
```

Only `promo_code` has missing values, for a **business** reason: an empty cell means "no promo code". It is not a lost piece of data. To count cleanly, we say so explicitly with `fillna`, then `value_counts` gives the frequency of each value; with `normalize=True`, it gives proportions.

```python
codes = orders["promo_code"].fillna("none")
print((codes.value_counts(normalize=True) * 100).round(1))
```
<!--output-->
```text
promo_code
none       84.2
SALE        8.3
LOYALTY     6.7
HELLO       0.9
Name: proportion, dtype: float64
```

> ⚠️ **Pitfall: `NaN` is equal to nothing, not even to itself.** `orders["promo_code"] == np.nan` returns only false values: to test for a missing value, always use `isna()` (or `notna()`). Also, most calculations (sum, mean) **ignore** `NaN`: a mean on a half-empty column is a mean over half of the rows, and nothing tells you so. Always ask how many values are missing **before** you calculate.

### 4.1.8 Method chaining

Each pandas method returns a table, to which you can apply the next method: so you can **chain** the steps, one per line, inside parentheses. The result reads from top to bottom like a recipe. For each channel, what share of the 2025 orders was placed with a promo code?

```python
promo_share = (
    orders
    .loc[orders["order_date"].dt.year == 2025]
    .assign(with_code=lambda d: d["promo_code"].notna())
    .groupby("channel")["with_code"].mean()
    .mul(100).round(1)
)
print(promo_share)
```
<!--output-->
```text
channel
Shop       15.1
Social     15.0
Website    15.8
Name: with_code, dtype: float64
```

The share is about 15% in all three channels: promo codes do not belong to any channel in particular. Each line of the program is a step: keep 2025, add a "has a code" indicator, group by channel, take the mean of the indicator (the mean of true and false values is the proportion of true ones), express it as a percentage. This is precisely the style that the tidyverse makes even more natural, as we will see in 4.2.

One last property is worth knowing: in pandas 3, an extract from a table always behaves as **an independent copy**. Changing the extract never touches the original table, which removes a whole class of errors that haunted earlier versions.

```python
extract = orders.loc[orders["channel"] == "Website"]      # no need for .copy() with pandas 3
extract["channel"] = "X"
print(orders["channel"].unique().tolist())
```
<!--output-->
```text
['Website', 'Shop', 'Social']
```

> ✅ **Key takeaways.** A pandas table is a *DataFrame*. You **read** it by specifying the separator, decimal mark, encoding, and date columns; you **select** with `[]`, `.loc` (labels, end included), and `.iloc` (positions, end excluded); you **filter** with conditions combined by `&`, `|`, `~`; you **compute** with `assign`; you **count** with `value_counts`; you **chain** the steps inside parentheses. A missing value is detected with `isna()`, never with `==`.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.5.
