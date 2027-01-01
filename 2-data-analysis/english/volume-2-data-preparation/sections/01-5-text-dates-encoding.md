```python hide
import os, io, re, sys, glob, unicodedata
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
```

## 1.5 ➕ Going further: text, dates and times, encoding, multilingual data

> 🧭 **Supplementary section.** It extends section 1.4 with the defects specific to **text**: spaces, case, accents, invisible characters, encoding, and Arabic turning up in a column of cities. The rest of the chapter does not assume it.

A table of numbers is cleaned with comparisons; a table of **text** is cleaned with conventions, because two strings that look identical on the screen may be different for the computer. This section gives the few rules that prevent most of the nasty surprises.

### 1.5.1 Spaces, case, and accents: comparing without going wrong

Two files talk about the same products: the shop's catalog and the supplier's. To know how many of the supplier's descriptions correspond to a product of the shop, we compare them. Let us see what a naive comparison gives, then a **normalized** comparison.

```python
cat = pd.read_csv(os.path.join(D, "supplier_catalog.csv"), dtype=str)
names = set(pd.read_csv(os.path.join(D, "products.csv"))["product_name"])
print("supplier descriptions:", len(cat), "| distinct names in the shop:", len(names))
print("exact match:", int(cat["description"].isin(names).sum()))
print(cat["description"].head(4).tolist())
```
<!--output-->
```text
supplier descriptions: 118 | distinct names in the shop: 60
exact match: 38
[' Folder compact ', 'CUTTING BOARD COMPACT', 'CUSHION MATTE', 'Diffu. modern']
```

Of the 118 descriptions, only 38 match a name of the shop exactly. The examples show why: unnecessary spaces (`' Folder compact '`), capitals (`'CUTTING BOARD COMPACT'`), abbreviations (`'Diffu. modern'`). The first two defects are corrected by **normalization**; the third calls for fuzzy matching (section 2.5).

We build a **comparison key**: remove the spaces at both ends, reduce multiple spaces to one, switch to lowercase, and remove the accents. This key does not replace the original text (you keep the original for display): it serves only to **compare**.

```python
from unidecode import unidecode
def key(text):
    return re.sub(r"\s+", " ", unidecode(text).strip().lower())
keys = {key(n) for n in names}
print("after strip and lowercase:", int(cat["description"].str.strip().str.lower().isin({n.lower() for n in names}).sum()), "| after the full key (accents and spaces):", int(cat["description"].map(key).isin(keys).sum()))
print("same key for 'Étagère compact' and ' ETAGERE  Compact ':", key("Étagère compact") == key(" ETAGERE  Compact "))
```
<!--output-->
```text
after strip and lowercase: 78 | after the full key (accents and spaces): 78
same key for 'Étagère compact' and ' ETAGERE  Compact ': True
```

We go from 38 matches to 78 by removing spaces and capitals. Removing the accents adds none **in this file**: the only accented name in the shop, `Étagère` (a shelf unit), was not retyped without its accents in any description that could match. The last line shows why the step stays in the key all the same: many keyboards and programs write `ETAGERE`, and without it the match would be lost. The 40 remaining descriptions are abbreviations, words in another order or in another language, or products that the shop does not carry: a matching problem, not a normalization problem.

> ⚠️ **Pitfall.** Removing accents is **a destructive operation**: `resume` and `résumé`, `rose` and `rosé` become identical. Do it to **compare**, never to **store**. The same care applies to case: `str.title()` turns "d'Alembert" into "D'Alembert" and "McDonald" into "Mcdonald". Normalize in a key column, and keep the original next to it.

### 1.5.2 Unicode: the same character in two ways, and mojibake

An accented character can be written in two ways in Unicode: as **a single sign** (`é`, the composed form, NFC) or as **two signs** (the letter `e` followed by a combining accent, the decomposed form, NFD). On the screen they are identical. For the computer, they are two different strings.

```python
a, b = "Zoé", "Zoé"                      # "Zoé": combining accent, then composed character
print(a == b, "| lengths:", len(a), len(b), "| equal after NFC normalization:", unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b))
```
<!--output-->
```text
False | lengths: 4 3 | equal after NFC normalization: True
```

Two strings that display alike but are not equal, and that have different lengths: this is the kind of defect that makes **a join fail for no apparent reason**. The remedy is to normalize to NFC as soon as you read the data (`unicodedata.normalize("NFC", text)`, or `.str.normalize("NFC")` in pandas).

The most visible defect of this kind is **mojibake**: text read with the wrong encoding. The CRM contains some. In UTF-8, the character `é` is written with **two bytes**; if a program reads them as two characters of the old Windows encoding (cp1252), it displays `Ã©`.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
mojibake = crm["last_name"].str.contains("Ã|Â", regex=True)
print("é in UTF-8:", "é".encode("utf-8"), "| read as cp1252:", "é".encode("utf-8").decode("cp1252"))
print("damaged names in the CRM:", int(mojibake.sum()), "|", crm.loc[mojibake, "last_name"].head(3).tolist())
```
<!--output-->
```text
é in UTF-8: b'\xc3\xa9' | read as cp1252: Ã©
damaged names in the CRM: 213 | ['TarvaneÃ©', 'SomariÃ©', 'RavtierÃ©']
```

A library, `ftfy` (*fixes text for you*), detects these typical sequences and **reverses the error**: it guesses that `Ã©` is a badly decoded `é`.

```python
import ftfy
fixed = crm.loc[mojibake, "last_name"].map(ftfy.fix_text)
print(list(zip(crm.loc[mojibake, "last_name"].head(3), fixed.head(3))))
print("intact names wrongly changed by ftfy:", int((crm.loc[~mojibake, "last_name"].map(ftfy.fix_text) != crm.loc[~mojibake, "last_name"]).sum()))
```
<!--output-->
```text
[('TarvaneÃ©', 'Tarvaneé'), ('SomariÃ©', 'Somarié'), ('RavtierÃ©', 'Ravtieré')]
intact names wrongly changed by ftfy: 0
```

The correction gives the text back **as it was typed** (the final `é` really is part of the damaged entry) and changes none of the correct names: this is what you expect from a good repair tool, which must be **conservative**. But the best repair is not to break the text in the first place: read the file with the **right encoding** from the start (section 1.5.5).

### 1.5.3 Invisible characters and regular expressions

Two defects escape the eye: the **non-breaking space** (the character `\xa0`, which looks like a space) and zero-width characters, which take up no room on the screen. They make comparisons and joins fail.

```python
v1, v2 = "City A", "City\u00a0A"
print(v1 == v2, "|", repr(v2), "| with \\s in a regular expression:", re.sub(r"\s+", " ", v2) == v1)
```
<!--output-->
```text
False | 'City\xa0A' | with \s in a regular expression: True
```

In a **regular expression**, `\s` stands for any space (including the non-breaking one): `re.sub(r"\s+", " ", text)` is therefore a good cleaning reflex. It does not catch zero-width characters, which are not spaces: remove them by name, for example with `text.replace("\u200b", "")`. Regular expressions are the natural tool for anything that has a **shape**: phone number, postal code, email address, product reference. Here are the most useful patterns.

| Need | Pattern | Example |
|------------------------|----------------------|------------------------------------------|
| a digit, several digits | `\d`, `\d+` | `\d{5}`: exactly five digits |
| anything but a digit | `\D` | `re.sub(r"\D", "", "02 19.86")` removes the separators |
| space(s) | `\s`, `\s+` | `re.sub(r"\s+", " ", t)` |
| a set of characters | `[a-z]`, `[\w.+-]` | `[\w.+-]+@`: the start of an email address |
| start, end of the string | `^`, `$` | `str.fullmatch` requires the whole text to match |

Let us apply them to the CRM's **phone numbers**, written in five different ways. First, let us classify the formats (without displaying the numbers themselves: you do not spread personal data to illustrate a cleaning).

```python
def shape(s):
    if s.startswith("+"):
        return "international prefix"
    return "parentheses" if s.startswith("(") else "dots" if "." in s else "spaces" if " " in s else "digits only"
print(crm["phone"].map(shape).value_counts().to_string())
```
<!--output-->
```text
phone
digits only             1516
dots                    1469
international prefix    1420
parentheses             1408
spaces                  1327
```

Five shapes, in roughly equal shares. In this fictional country, a local number has ten digits and starts with 0, and the country code is `+99`. The normalization keeps the **digits** and handles the international prefix separately (its country code is replaced with the initial zero, as in the local convention). The result is accepted if it has the expected shape (ten digits starting with 0), otherwise it is **rejected**: an invalid value is worth more than an invented one.

```python
def clean_phone(s):
    digits = re.sub(r"\D", "", s)
    if s.startswith("+"):                                    # international prefix: the country code (2 digits here) becomes 0
        digits = "0" + digits[2:]
    return digits if re.fullmatch(r"0\d{9}", digits) else None
crm["tel"] = crm["phone"].map(clean_phone)
print("invalid numbers:", int(crm["tel"].isna().sum()), "| distinct lengths after cleaning:", int(crm["tel"].str.len().nunique()))
```
<!--output-->
```text
invalid numbers: 0 | distinct lengths after cleaning: 1
```

The 7,140 numbers come down to a single shape. What remains is to **check** that the normalization invents nothing: if two rows describe the same customer, they must have **the same normalized number**.

```python
truth = pd.read_csv(os.path.join(D, "truth_crm.csv"))
crm["crm_id"] = crm["crm_id"].astype(int)
x = crm.merge(truth, on="crm_id")
x = x[x["customer_id"] > 0]
print("customers whose rows have several different normalized numbers:", int((x.groupby("customer_id")["tel"].nunique() > 1).sum()), "out of", x["customer_id"].nunique())
```
<!--output-->
```text
customers whose rows have several different normalized numbers: 0 out of 6000
```

> ✅ **Key takeaways.** Four moves to normalize a text: **trim** the spaces, **reduce** multiple spaces (`\s+`), **standardize** the case and, if you are comparing, the accents, then **check** the shape with `fullmatch`. And always **keep the original** next to the cleaned value.

### 1.5.4 Dates and times: time zones and daylight saving time

A time without a time zone is ambiguous. The website's export writes dates in two ways: `2025-03-04 14:22:05` until September 14 (a time with no further indication) and `2025-09-15T14:22:05Z` from September 15 on (the `Z` means "UTC time", the world's reference time). If the times had been local and had really switched to UTC on that day, the orders would be spread differently over the day: a shop located one or two hours away from UTC would see its order times **shifted by as much**. Let us look.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
site["utc"] = site["created_at"].str.endswith("Z")
site["hour"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed").dt.hour
print(site.groupby("utc")["hour"].agg(["size", "mean"]).round(2).rename(index={False: "no indication", True: "with Z"}).to_string())
```
<!--output-->
```text
               size   mean
utc                       
no indication  3741  15.45
with Z         2518  15.37
```

The mean hour of an order is 15.45 before September 15 and 15.37 after (in decimal hours, so the middle of the afternoon): **no shift** of one or two hours. So the `Z` did **not** come with a real change of time zone: either the platform labels local times "UTC", or the earlier times were already in UTC and nobody said so. A calculation does not settle this: you **ask the question** to the team that runs the platform. Remember the reasoning: **comparing a distribution before and after a change of format** is a good consistency test.

Daylight saving time adds a difficulty. When the clock moves forward (in spring), one local hour **does not exist**; when it moves back (in the fall), one local hour exists **twice**. The same text `02:30` then refers to two different instants, which only the offset from UTC tells apart. Here is the example of October 26, 2025, in central Europe; in most of the United States, the repeated hour was 1:00 to 2:00 a.m. on November 2.

```python
earlier = pd.Timestamp("2025-10-26 02:30:00+02:00").tz_convert("UTC")
later = pd.Timestamp("2025-10-26 02:30:00+01:00").tz_convert("UTC")
print("02:30 local time, first pass:", earlier, "| second pass:", later, "| gap:", later - earlier)
```
<!--output-->
```text
02:30 local time, first pass: 2025-10-26 00:30:00+00:00 | second pass: 2025-10-26 01:30:00+00:00 | gap: 0 days 01:00:00
```

> 🧭 **In practice.** For dates: store them in **ISO 8601** (`YYYY-MM-DDTHH:MM:SS`); **state the time zone** (or store in UTC) as soon as data come from several sources; always write the **format** when reading (`format="%d/%m/%Y"`); and beware of durations computed across a clock change.

### 1.5.5 Encoding: cp1252, UTF-8, and the byte order mark

A text file is nothing but a sequence of bytes; the **encoding** says how to turn them into characters. The two that you will meet: **cp1252** (the old Windows encoding for English and the languages of Western Europe) and **UTF-8** (today's standard, which can write everything, from accents to Arabic characters). A UTF-8 file may start with three invisible bytes, the **byte order mark** (*BOM*), added by some programs. The twelve register files provide a demonstration.

```python
january = open(os.path.join(D, "register", "register_2025-01.csv"), "rb").read()
july = open(os.path.join(D, "register", "register_2025-07.csv"), "rb").read()
print("start of January:", january[:3], "| start of July:", july[:3])
print("July read as cp1252:", repr(july.decode("cp1252")[:25]))
try:
    january.decode("utf-8")
except UnicodeDecodeError as error:
    print("January read as UTF-8:", str(error))
    print("the word around that byte:", january[error.start - 1:error.start + 4])
```
<!--output-->
```text
start of January: b'Reg' | start of July: b'\xef\xbb\xbf'
July read as cp1252: 'ï»¿Register export - Shop'
January read as UTF-8: 'utf-8' codec can't decode byte 0xe9 in position 522: invalid continuation byte
the word around that byte: b'D\xe9cor'
```

The July file starts with the three bytes `ef bb bf` of the BOM: read as cp1252, they display as `ï»¿` in front of the first word (this is the "ï»¿" that you sometimes see at the head of a badly read column). The January file is **not** UTF-8: its first `é`, in the category `Décor`, is coded with a single byte (`0xe9`). In UTF-8, that byte announces a character of three bytes, and the letters that follow do not fit: hence the error. The reading rule is that of the function written in 1.4.6: **try UTF-8 first** (it fails loudly on a file that is not UTF-8), then cp1252; with `utf-8-sig`, the BOM is swallowed.

> ⚠️ **Pitfall.** Reading a cp1252 file as UTF-8 crashes at the first accent (loud, and so much the better); reading a UTF-8 file as cp1252 **almost never** crashes and produces mojibake (silent, therefore dangerous). When you see `Ã©` in your data, it is UTF-8 read as cp1252: read the file again with the right encoding rather than repairing the text afterward.

### 1.5.6 Multilingual data: Arabic in a column of cities

The shop has Arabic-speaking customers, and some of them typed their city in their own language: City A is written `المدينة أ` (literally "the city A"). Out of 7,000 rows, 191 (2.7%) are in this case. Three things are worth understanding before you process this text, without being a specialist of the language.

**Logical order and display order.** Arabic is written from right to left. But the file stores the characters **in the order in which they are read** (logical order); it is the display that arranges them from right to left. The last character of the string is therefore indeed the last letter read, whatever its position on the screen.

```python
city = "المدينة أ"
print("length:", len(city), "| last character:", city[-1], unicodedata.name(city[-1]), "| writing direction:", unicodedata.bidirectional(city[-1]), "(AL = Arabic, L = Latin)")
```
<!--output-->
```text
length: 9 | last character: أ ARABIC LETTER ALEF WITH HAMZA ABOVE | writing direction: AL (AL = Arabic, L = Latin)
```

**The signs that vary.** Arabic is written with or without **short vowels** (combining signs placed above or below the letters, in a vocalized text for example), and it can stretch letters with a decorative horizontal stroke (the *tatweel*). Two spellings that read the same are then two different strings, which you **normalize** by removing these signs.

```python
vocalized = "الْمَدِينَة"
plain = re.sub("[\u064b-\u065f\u0640]", "", vocalized)         # short vowels and tatweel
print("characters before:", len(vocalized), "| after:", len(plain), "| result:", plain)
```
<!--output-->
```text
characters before: 11 | after: 7 | result: المدينة
```

**A normalization that destroys.** Here the trap is subtle: the letter that distinguishes the cities (`أ`, alef with hamza) has close variants (`ا`, `إ`, `آ`) that many normalization recipes **merge**. Applied to `المدينة أ`, such a recipe would give `المدينة ا`: City A would no longer be recognized, and cities told apart by two of these letters would be confused, which would break our lookup table. Our function `clean_city` (section 1.4.4) relies on the **exact** letter, and the **lookup table** keeps a trace of each substitution.

> 🧪 **Remark.** There is no universal recipe for multilingual text. Three simple habits: **keep the original** and add a normalized column; **normalize only what you are sure of** (removing short vowels is safe for comparing city names, merging letters is not); **have a reader of the language validate** the matches that count. Moving a name from Arabic to the Latin alphabet, or the other way around, is not a simple substitution of characters.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercise 1.10.
