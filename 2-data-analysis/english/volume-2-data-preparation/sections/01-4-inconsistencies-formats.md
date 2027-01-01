```python hide
import os, io, re, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
```

## 1.4 Inconsistencies and format errors

Here is the last family of defects, and the most varied: everything that is *written* correctly... in a format other than the one you expected. A number that contains a currency symbol, a unit that changes without warning, a date that can be read in two ways, a city written in six ways, software that changes the format of its exports from one month to the next. These defects do not show in a table of counts; you have to go and **look at the values**.

### 1.4.1 Types: read as text first, convert explicitly

A CSV file contains nothing but text: it is the reading software that **guesses** the types. This guess is the first source of surprises. The website's export, for example, writes the order totals in three different ways. Let us read it **without guessing anything** (`dtype=str`), then ask pandas what it can convert directly.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
direct = pd.to_numeric(site["total"], errors="coerce")
print("amounts converted directly:", int(direct.notna().sum()), "out of", len(site))
print("examples of amounts that resist:", site.loc[direct.isna(), "total"].head(4).tolist())
```
<!--output-->
```text
amounts converted directly: 4004 out of 6259
examples of amounts that resist: ['34,92 $', '63,66 $', '195,40 $', '81,07 $']
```

Only 4,004 totals out of 6,259 convert as they are: the others carry a "\$" symbol, a decimal comma, or a space between thousands ("1 245,00", the European way of writing 1,245.00). They are not wrong, they are **written for humans**. Let us write a small conversion function, and **check** that no value escapes it. It treats every comma as a decimal comma: that is right for this file, and wrong for an American one, where "1,245" would silently become 1.245. Look at the values before choosing the rule.

```python
def number(text):
    """"1 245,00 $" -> 1245.0; "45.9" -> 45.9"""
    return float(text.replace("$", "").replace(" ", "").replace(",", ".").strip())
site["total_n"] = site["total"].map(number)
print(site["total_n"].describe().round(1).to_string())
```
<!--output-->
```text
count     6259.0
mean      3996.3
std       6926.6
min          1.0
25%         68.9
50%        170.6
75%       5954.0
max      62883.0
```

No conversion error, but **this summary is suspicious**: a median order of \$171, when the third quartile is \$5,954 and the maximum \$62,883? The shop does not sell \$60,000 orders. The conversion succeeded technically; what remains is a defect of **unit**, which the next section tracks down.

> ⚠️ **Pitfall.** Two type errors are especially costly. **Identifiers read as numbers**: the postal code `01601` becomes `1601.0` (the leading zero disappears, and the column turns into decimal numbers if it has holes). **Dates read as text**: alphabetical sorting puts "10/03/2025" before "2/03/2025", whichever way you read them. Identifiers are read as **text**; dates are **converted explicitly, with a format**.

```python
default_crm = pd.read_csv(os.path.join(D, "crm_customers.csv"))
zero = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)["postal_code"].str.startswith("0", na=False)
print("guessed type:", default_crm["postal_code"].dtype, "| codes starting with 0 read this way:", default_crm.loc[zero, "postal_code"].head(3).tolist())
```
<!--output-->
```text
guessed type: float64 | codes starting with 0 read this way: [5723.0, 9321.0, 5723.0]
```

### 1.4.2 Mixed units: the September change

Let us go back to the suspicious summary. A unit that changes **in the middle** of a file is detected by looking at the number **over time**. Let us compute, month by month, the median amount of a website order.

```python
site["dt"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed")
site["month"] = site["dt"].dt.strftime("%Y-%m")
print(site.groupby("month")["total_n"].median().round(0).rename_axis(None).to_string())
```
<!--output-->
```text
2025-01      74.0
2025-02      82.0
2025-03      84.0
2025-04      77.0
2025-05      80.0
2025-06      86.0
2025-07      90.0
2025-08      86.0
2025-09    1641.0
2025-10    8396.0
2025-11    7087.0
2025-12    7808.0
```

From January to August, the median order is between \$74 and \$90. In September it leaps to \$1,641, then moves between \$7,000 and \$8,400 until December: a factor of **nearly one hundred**. September is a "transition" month, with a median in between: this points to a change **in the middle of the month**. Let us look for the exact day.

```python
daily = site.set_index("dt")["total_n"].resample("D").median()
for day, value in daily["2025-09-12":"2025-09-17"].items():
    print(day.date(), round(value))
```
<!--output-->
```text
2025-09-12 97
2025-09-13 79
2025-09-14 49
2025-09-15 11676
2025-09-16 6979
2025-09-17 4419
```

The break is sharp: **on September 15**, the amount of an order is multiplied by roughly one hundred. The platform started exporting the totals **in cents**, without anyone announcing it. This kind of error is the most dangerous of all: no value is invalid in itself, a check such as "the amount is positive" stays silent, and the website's annual sum (more than 25 million) is wrong by a factor of forty.

![Median amount of a website order, by month, before and after correcting the unit (logarithmic scale).](figures/ch01-unit.png)

To correct it, we divide by one hundred **from the date of the break onward**, then we check. Three clues justify the correction: the break has a date, its ratio is one hundred, and it affects **all** the rows from September 15 on.

```python
site["corrected_total"] = np.where(site["dt"] >= "2025-09-15", site["total_n"] / 100, site["total_n"])
site_truth = pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref")
checked = site.merge(site_truth[site_truth["defect"] != "test"], on="order_ref")
print("rows compared with the truth:", len(checked), "| largest gap: $", round((checked["corrected_total"] - checked["true_total"]).abs().max(), 2))
```
<!--output-->
```text
rows compared with the truth: 6199 | largest gap: $ 0.0
```

Over the 6,199 comparable rows (everything except the test orders), the largest gap is **\$0.00**: the correction recovers the original amounts exactly. Now let us go back to the website's revenue, applying in order the corrections seen since 1.3: duplicates, tests, canceled orders, unit.

```python
clean = site.drop_duplicates("order_ref")
clean = clean[~clean["customer_email"].str.strip().str.lower().eq("test@example.com") & (clean["status"].str.lower() != "cancelled")]
valid = site_truth[site_truth["defect"].isna()]
print("clean revenue:", f"${clean['corrected_total'].sum():,.2f}", "over", f"{len(clean):,}", "orders | truth:", f"${valid['true_total'].sum():,.2f}", "over", f"{len(valid):,}")
```
<!--output-->
```text
clean revenue: $600,164.13 over 5,897 orders | truth: $600,164.13 over 5,897
```

After the four corrections, the website's revenue is **\$600,164.13 over 5,897 orders**, **identical** to the truth, whereas the raw sum exceeded 25 million: a factor of forty.

```python hide
C.fig_unit(site.assign(raw_total=site["total_n"]), "figures/ch01-unit.png")
```

> ✅ **Key takeaways.** To detect a change of unit or format: (1) **look at the distribution over time** (median by month or by day); (2) look for a **dated break** and a **simple ratio** (100, 1,000, or 1.2 for a 20% sales tax); (3) correct **from the date onward**, never "wherever the value is large"; (4) **check** with an independent source. And warn the team that runs the platform: the error will happen again.

### 1.4.3 Ambiguous dates: day/month or month/day?

Dates are the minefield of formats. In the CRM, birth dates are written in three forms: `1960-05-02` (year-month-day, no ambiguity), `2 May 1960` (the month in words, no ambiguity either), and `05/02/1960`, which is **ambiguous**. An American reader sees May 2 at once; but this CRM was set up with European settings, where the same characters mean February 5. Which one is it? Let us see what the values themselves can tell us.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
crm["crm_id"] = crm["crm_id"].astype(int)
crm = crm.merge(pd.read_csv(os.path.join(D, "truth_crm.csv")), on="crm_id")
crm = crm[crm["customer_id"] > 0].copy()                      # set aside the 140 test rows
slash = crm["birth_date"].str.fullmatch(r"\d\d/\d\d/\d{4}")
field1, field2 = (pd.to_numeric(crm.loc[slash, "birth_date"].str[a:b]) for a, b in ((0, 2), (3, 5)))
print("dates with a '/':", int(slash.sum()), "out of", len(crm))
print("day/month for certain (1st field > 12):", int((field1 > 12).sum()), "| month/day for certain (2nd field > 12):", int((field2 > 12).sum()), "| ambiguous:", int(((field1 <= 12) & (field2 <= 12)).sum()))
```
<!--output-->
```text
dates with a '/': 4534 out of 7000
day/month for certain (1st field > 12): 2083 | month/day for certain (2nd field > 12): 634 | ambiguous: 1829
```

Of the 4,534 dates with a "/", 2,083 can **only** be day/month (the first number is greater than 12), 634 **only** month/day (the second is greater than 12), and **1,829 are ambiguous**. (The three counts exceed the total by 12: the impossible date "15/13/1990", which appears 12 times, is in both of the first two.) So part of the CRM was typed American style, in a system set up the European way, and nothing in the file says so. Can another column help? Let us see whether the entry source (checkout, website, import) explains the format, **using the truth** to know which rows are really American.

```python
american = crm["defects"].fillna("").str.contains("us_format")
print((american.groupby(crm["entry_source"]).mean() * 100).round(1).to_string())
wrong_ambiguous = american[slash] & (field1 <= 12) & (field2 <= 12) & (field1 != field2)
print("American dates wrongly read as day/month, with no visible error:", int(wrong_ambiguous.sum()), "out of", len(crm), "rows")
```
<!--output-->
```text
entry_source
checkout    14.8
import      15.9
website     15.0
American dates wrongly read as day/month, with no visible error: 398 out of 7000 rows
```

The share of American-style dates is the same (about 15%) whatever the source: **no column settles the question**. If you assume "day/month" everywhere, the American dates whose second number is greater than 12 become impossible ("05/27/1970" gives a month 27) and are detected; those whose two numbers are both 12 or less are read **without an error... but wrongly**. There are **398** of them, or 5.7% of the 7,000 rows: about one birth date in eighteen is wrong, without the slightest error message. And an American analyst who assumed "month/day" everywhere, out of habit, would do worse still: day/month is the majority here.

> 💡 **Intuition.** An ambiguous date is not a defect of the data, it is a defect of **the information**: the format was not passed on. It is settled at the source (ask the department that typed the data, require the ISO format `YYYY-MM-DD` in exports), not by an algorithm. The algorithm can only **measure** the risk: how many rows cannot be decided?

A defensible choice is to read as day/month (the majority hypothesis: more than three quarters of the dates that are certain are written that way), to **switch** to month/day when the month would be impossible, and to **flag** the risk for the ambiguous dates.

```python
def read_birth(s):
    if re.fullmatch(r"\d\d/\d\d/\d{4}", s) and int(s[3:5]) > 12:       # 2nd field impossible as a month: it is mm/dd
        return C.mixed_date(s, american=True)
    return C.mixed_date(s)                                             # otherwise dd/mm (a bet, risky if ambiguous)
crm["birth"] = crm["birth_date"].map(read_birth)
print("unreadable dates (NaT):", int(crm["birth"].isna().sum()), "| read:", int(crm["birth"].notna().sum()))
```
<!--output-->
```text
unreadable dates (NaT): 44 | read: 6956
```

This leaves 44 **unreadable** dates (February 31, "00/00/0000", month 13): they cannot be corrected, they are **flagged**. These are real typing errors, which section 1.4.5 will handle with consistency rules.

> ⚠️ **Pitfall.** A reading that "works" is not a correct reading. By default, `pd.to_datetime("05/02/1960")` reads month/day; `dayfirst=True` reads day/month; in both cases, **no error is raised**. Always write the **expected format** (`format="%d/%m/%Y"` here, `format="%m/%d/%Y"` for an American file): it fails loudly on what it cannot understand, which is precisely what you want.

### 1.4.4 Categories written in six ways

A categorical column (the city, the channel, the consent) should contain only a handful of values. Free typing produces dozens. How many distinct spellings of the city name are there in the CRM?

```python
print("distinct spellings of the city:", crm["city"].nunique())
print(crm["city"].value_counts().head(6).to_string())
```
<!--output-->
```text
distinct spellings of the city: 119
city
City A    618
City B    507
City C    440
City D    391
City E    331
City F    261
```

There are 119 spellings for 20 cities. The most frequent ones are clean; the long tail contains **capitals** ("CITY A"), **lowercase** ("city a"), **typos** ("Cty A"), a **final period** ("City A."), and, for about 2.7% of the rows, **Arabic** ("المدينة أ": "city A"). Let us look at the spellings of City A.

```python
print(sorted(crm.loc[crm["city"].str.strip().str.lower().str.rstrip(".").isin(["city a", "cty a"]) | crm["city"].str.endswith("أ"), "city"].unique()))
```
<!--output-->
```text
['CITY A', 'City A', 'City A.', 'Cty A', 'city a', 'المدينة أ']
```

Six spellings for a single city. The method is always the same: a **normalization function** (remove the spaces and the period, fix the case, correct the known typo, translate the Arabic) and, above all, a **lookup table** kept with the process, so that you know where each value comes from.

```python
def clean_city(s):
    s = s.strip()
    if s.startswith("المدينة"):                                  # Arabic: "المدينة أ" = "city A"
        return "City " + chr(65 + C.AR.index(s.split()[-1]))
    return C.normalize_city(s)
crm["clean_city"] = crm["city"].map(clean_city)
lookup = crm.groupby(["clean_city", "city"]).size().rename("rows").reset_index()
print("distinct spellings after cleaning:", crm["clean_city"].nunique(), "| rows in the lookup table:", len(lookup))
```
<!--output-->
```text
distinct spellings after cleaning: 20 | rows in the lookup table: 119
```

We go from 119 values to 20, with a 119-row table that documents each substitution. What remains is to **check**: is the cleaned city really the customer's city?

```python
true_city = crm.merge(pd.read_csv(os.path.join(D, "customers.csv"))[["customer_id", "city"]].rename(columns={"city": "city_true"}), on="customer_id")
print("cleaned cities identical to the truth:", round((true_city["clean_city"] == true_city["city_true"]).mean() * 100, 1), "% of", len(true_city), "rows")
```
<!--output-->
```text
cleaned cities identical to the truth: 100.0 % of 7000 rows
```

Marketing consent is another example, and a more delicate one: seven ways of writing it (`yes`, `Yes`, `YES`, `Y`, `1`, `TRUE`, empty).

```python
consent = {"yes": True, "y": True, "1": True, "true": True, "no": False}
crm["clean_consent"] = crm["marketing_consent"].str.strip().str.lower().map(consent)
print(crm["clean_consent"].value_counts(dropna=False).to_string())
```
<!--output-->
```text
clean_consent
True    4839
NaN     2161
```

Among the 7,000 rows, 4,839 express consent; **2,161 are empty**. The important point: an empty cell is **not a "no"**. It is not a "yes" either. It is the absence of an answer, treated as a **missing value**, with a concrete consequence: without explicit consent, no promotional message is sent (chapter 5, on privacy). The value `False` does not appear in these rows: the only "no" values in the original file are in the test rows.

### 1.4.5 Consistency rules between columns

A value can be correct **on its own** and absurd **next to another one**, such as a signup date earlier than the birth date. Other rules concern the form of a single value: a postal code with four digits, an email address without an at sign. These **consistency rules** are written as small logical expressions; you count the rows that break them.

```python
signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
readable = crm["birth"].notna()
rules = {"readable birth date": readable,
         "birth between 1920 and 2010 (among the readable)": ~readable | crm["birth"].between("1920-01-01", "2010-12-31"),
         "signup after birth": ~readable | (signup >= crm["birth"]),
         "5-digit postal code (when filled in)": crm["postal_code"].isna() | crm["postal_code"].str.fullmatch(r"\d{5}"),
         "email of valid form (when filled in)": crm["email"].isna() | crm["email"].str.fullmatch(r"(?!.*\.\.)[\w.+-]+@[\w-]+\.[\w.]+")}
for name, ok in rules.items():
    print(f"{name:50s} {int((~ok).sum()):4d} rows break the rule")
```
<!--output-->
```text
readable birth date                                  44 rows break the rule
birth between 1920 and 2010 (among the readable)     24 rows break the rule
signup after birth                                   11 rows break the rule
5-digit postal code (when filled in)                199 rows break the rule
email of valid form (when filled in)                 95 rows break the rule
```

Each rule counts its violations, and each count can be **checked** against the truth: the 44 unreadable dates and the 24 dates outside 1920-2010 make **68 impossible dates**, exactly the number injected. The 199 postal codes with four digits are those that lost their leading zero (you **repair** them by padding on the left: `.str.zfill(5)`), and the 95 invalid addresses come from double at signs or consecutive dots (a regular expression that is too permissive lets the latter through: here they are explicitly forbidden with `(?!.*\.\.)`). As for the 11 violations of the rule "signup after birth", they are the birth dates set in 2030.

```python
repaired_code = crm["postal_code"].str.zfill(5)
print("5-digit postal codes after repair:", int(repaired_code.str.fullmatch(r"\d{5}").sum()), "out of", int(repaired_code.notna().sum()), "filled in")
```
<!--output-->
```text
5-digit postal codes after repair: 6576 out of 6576 filled in
```

> 🧭 **In practice.** Write your rules **in a table** (name, formula, number of violations, decision) and replay it with each new delivery of data. This is the beginning of a quality check (chapter 3). And tell apart **what can be repaired** (a lost zero), **what must be flagged** (an impossible date), and **what must be asked**: how many customers were under 18 when they signed up? Does the shop accept minors? A business rule that you **made up** is worth less than a question put to the owner.

### 1.4.6 When the schema changes from one file to the next

The cash register software sends one file a month. It looks the same from one month to the next; it is not. Let us look at the header and the first line of three months.

```python
for month in ("01", "07", "10"):
    raw = open(os.path.join(D, "register", f"register_2025-{month}.csv"), "rb").read()
    text = (raw.decode("cp1252") if month == "01" else raw.decode("utf-8-sig")).splitlines()
    print(month, "|", text[3][:78], "\n   |", text[4][:78])
```
<!--output-->
```text
01 | Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount 
   | T23468;01/01/2025;11:18;Skillet matte;Cookware;1;40,07;40,07
07 | Ticket no.;Date;Time;Item;Category;Quantity;Unit price;Amount 
   | T29050;01/07/25;10:59;Planter modern;Garden;1;51,40;51,40
10 | Ticket,Date,Time,Item,Category,Qty,Unit price,Discount (%),Amount 
   | "T31901","01/10/2025","10:05","Planter modern","Garden","3","51.40","0","154.2
```

The three months have **three formats**: `cp1252` encoding, then UTF-8 (an encoding is the code that turns bytes into characters, see 1.5.5); separator `;`, then `,`; decimal comma, then decimal point; "Qty", then "Quantity", then "Qty" again; a date such as `01/07/25` (July 1), with two digits for the year; an extra "Discount (%)" column; fields in quotation marks. You do not read twelve files with twelve scripts: you write **one reading function that detects** the format, in three small steps. The first **opens** the file, trying UTF-8 and then the old Windows encoding.

```python
def open_file(file):
    """lines of the file, trying UTF-8 and then the old Windows encoding"""
    raw = open(file, "rb").read()
    try:
        return raw.decode("utf-8-sig").splitlines(), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252").splitlines(), "cp1252"
```

The second **cuts up** the file: it skips the title lines, finds the header, deduces the separator, removes the headers repeated on each "page", and reads the **displayed total** on the last line.

```python
is_header = lambda l: re.match(r'^"?(Ticket no\.|Ticket)', l) is not None
def cut_up(lines):
    """(header, data lines, separator, displayed total)"""
    i0 = next(i for i, l in enumerate(lines) if is_header(l))
    sep = ";" if lines[i0].count(";") > lines[i0].count(",") else ","
    total = float(lines[-1].split(sep)[-1].strip('"').replace(",", "."))
    return lines[i0], [l for l in lines[i0 + 1:-1] if not is_header(l)], sep, total
```

The third **standardizes** the column names, converts the numbers and the dates, and puts everything together.

```python
RENAME = {"Ticket no.": "ticket", "Ticket": "ticket", "Qty": "quantity", "Quantity": "quantity", "Date": "date", "Time": "time", "Item": "item",
          "Category": "category", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}
def read_register(file):
    lines, enc = open_file(file)
    header, body, sep, total = cut_up(lines)
    t = pd.read_csv(io.StringIO("\n".join([header] + body)), sep=sep, dtype=str).rename(columns=RENAME)
    for c in ("unit_price", "amount"):
        t[c] = pd.to_numeric(t[c].str.replace(",", "."), errors="coerce")
    t["date"] = pd.to_datetime(t["date"], format="%d/%m/%y" if len(t["date"].iloc[0]) == 8 else "%d/%m/%Y")
    t["quantity"], t["order_id"] = t["quantity"].astype(int), t["ticket"].str[1:].astype(int)
    return t, total, f"{enc}, separator '{sep}'"
```

The most important part remains: **checking**. Each file ends with a displayed total. If our reading is faithful, the sum of the amounts read must match this total, or else the gap must be **explained**.

```python
files = sorted(glob.glob(os.path.join(D, "register", "*.csv")))
for f in files:
    t, total, desc = read_register(f)
    print(f"{os.path.basename(f)[9:16]} {desc:22s} {len(t):5d} lines {int(t['amount'].isna().sum()):3d} empty  sum {t['amount'].sum():9.2f}  total {total:9.2f}  gap {total - t['amount'].sum():8.2f}")
```
<!--output-->
```text
2025-01 cp1252, separator ';'    955 lines  36 empty  sum  37826.31  total  38882.41  gap  1056.10
2025-02 cp1252, separator ';'    770 lines  22 empty  sum  32273.46  total  33079.41  gap   805.95
2025-03 cp1252, separator ';'    916 lines  28 empty  sum  37863.67  total  39038.90  gap  1175.23
2025-04 cp1252, separator ';'   1013 lines  31 empty  sum  45426.14  total  45832.57  gap   406.43
2025-05 cp1252, separator ';'   1028 lines  31 empty  sum  43381.31  total  44905.92  gap  1524.61
2025-06 cp1252, separator ';'    973 lines  30 empty  sum  42277.42  total  43118.16  gap   840.74
2025-07 utf-8, separator ';'     877 lines  21 empty  sum  41035.68  total  41595.82  gap   560.14
2025-08 utf-8, separator ';'     814 lines  20 empty  sum  42350.83  total  42873.50  gap   522.67
2025-09 utf-8, separator ';'    1048 lines  31 empty  sum  45600.67  total  46354.25  gap   753.58
2025-10 utf-8, separator ','    1138 lines  38 empty  sum  49839.95  total  51321.48  gap  1481.53
2025-11 utf-8, separator ','    1452 lines  48 empty  sum  59096.64  total  60586.62  gap  1489.98
2025-12 utf-8, separator ','    1694 lines  63 empty  sum  70924.34  total  73384.87  gap  2460.53
```

The function reads all twelve files, whatever their format. Each month shows a **positive gap** (the displayed total exceeds the sum read) and a number of **empty** amounts: this is the signature of lost amounts. But the duplicated lines do the opposite (they add amounts that the total does not include). So is the gap **fully explained**? This is the moment to take up again the table `matched` from section 1.3.3, which matches each register line with a line of the database.

```python
sum_read = matched["amount"].sum()
empty_recovered = matched.loc[matched["amount"].isna() & ~extra, "base_amount"].sum()
doubles = matched.loc[extra, "amount"].sum()
displayed = sum(read_register(f)[1] for f in files)
print(f"sum read {sum_read:,.2f} − duplicated lines {doubles:,.2f} + empty amounts found in the database {empty_recovered:,.2f} = ${sum_read - doubles + empty_recovered:,.2f}")
print("total displayed by the register (sum of the twelve files):", f"${displayed:,.2f}")
```
<!--output-->
```text
sum read 547,896.42 − duplicated lines 3,126.29 + empty amounts found in the database 16,203.78 = $560,973.91
total displayed by the register (sum of the twelve files): $560,973.91
```

The overall gap (\$13,077.49) is explained **to the cent**: the empty amounts take \$16,203.78 away, and the duplicated lines add \$3,126.29. This is the most satisfying form of check: not "it looks right", but "the gap is explained, line by line".

> ✅ **Key takeaways.** A robust reading of a file that evolves follows four principles: **detect** (encoding, separator, header) rather than assume; **read everything as text**, then convert explicitly; **standardize** the column names with a lookup table; **check** each file against a fixed point (the displayed total) and explain the gaps. And keep the **original file** intact.

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.8 and 1.9.
