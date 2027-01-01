## 5.5 ➕ Going further: open sources, APIs, and web scraping

> 🧭 **Optional section.** It shows how to **collect** data that are not in your files: an open dataset, an API, a web page. Everything that is "collected" here comes from a **local mini-server** (`build/tools_ch05.py`, address `127.0.0.1`) that plays the part of a website: no outside network access is needed and nothing leaves your machine. The tools are the ones you would use on a real site; the rules of politeness and law apply in the same way.

```python hide
import json, time
import requests
from collections import Counter
server = O.MiniServer(prod, O.open_cities()).start()
url = server.url
```

### 5.5.1 Open data

**Open data** are datasets published, usually by a government agency, a statistics office, or a local authority, **that anyone may reuse**, under a license that says how. They usefully complete a business's own files: city populations, incomes, weather, calendars of public holidays, maps. Three precautions are in order before you use them.

1. **Read the description** of the dataset: who produced it, when it was last updated, on which population and period, under which **license**.
2. **Check the definition** of the variables: a "median income" may be before or after tax, per household or per person.
3. **Cite the source** and the download date in your report, as you would for any reference.

The demonstration server publishes a fictional dataset on the region's twenty cities, with its metadata, in three formats.

```python
meta = requests.get(url + "/open/cities.meta.json").json()
print(meta["license"], "|", meta["source"], "| last updated:", meta["last_updated"])
csv_ = pd.read_csv(url + "/open/cities.csv")
json_ = pd.DataFrame(requests.get(url + "/open/cities.json").json())
print(csv_.head(3).to_string(index=False)); print("same content in CSV and in JSON:", csv_.equals(json_))
```
<!--output-->
```text
Fictional open license v1 | Fictional statistics office | last updated: 2025-06-30
  city  population  median_income
City A       84500          19500
City B       82500          23000
City C       59600          21300
same content in CSV and in JSON: True
```

The three common formats differ as follows.

- **CSV** (values separated by commas or semicolons) is the simplest: one row per observation, readable by a spreadsheet. It carries neither the types nor any nested structure.
- **JSON** is a text format for **structured** data (objects, lists), very common in APIs; it lets you nest lists inside objects.
- **XML** is an older, wordier format based on tags, still common in public administration.

The same content can be read in all three ways, and the result must be identical; checking this equality is a good habit.

```python
import xml.etree.ElementTree as ET
root = ET.fromstring(requests.get(url + "/open/cities.xml").text)
xml_ = pd.DataFrame([{"city": e.get("name"), "population": int(e.findtext("population")), "median_income": int(e.findtext("median_income"))} for e in root])
print("same content in XML:", xml_.equals(csv_))
```
<!--output-->
```text
same content in XML: True
```

Now let us enrich the shop's customers with these data: how many customers does the shop have per thousand inhabitants in each city?

```python
by_city = cust.groupby("city").size().rename("customers").reset_index().merge(csv_, on="city")
by_city["customers_per_1000"] = (1000 * by_city["customers"] / by_city["population"]).round(1)
print(by_city.sort_values("customers_per_1000", ascending=False).iloc[[0, 1, 2, -3, -2, -1]][["city", "customers", "population", "customers_per_1000"]].to_string(index=False))
```
<!--output-->
```text
  city  customers  population  customers_per_1000
City E        483       36100                13.4
City D        557       45400                12.3
City F        381       32600                11.7
City R         71       11300                 6.3
City T         50        8000                 6.2
City S         59       10600                 5.6
```

The shop has between 5.6 and 13.4 customers per thousand inhabitants, depending on the city: its **penetration** varies by a factor of 2.4 between the best city and the worst. This is a piece of information that neither the sales nor the population gave on their own; it tells you where the shop is well established, where it is less so, and therefore where a campaign may have potential. The join is made on the **name of the city**: in practice, you have to check that both files write the names in the same way (accents, capitals, hyphens), a problem that Volume II covers in detail.

### 5.5.2 Querying an API

An **API** (*application programming interface*) is an entrance **designed for programs**: instead of laying out a page for a human, a site exposes data in a regular format. A **REST** API rests on a few conventions.

- Each **resource** (products, orders) has an **address** (URL), for example `/api/v1/products`.
- You read it with the **GET** method. **Parameters** can be added at the end of the address: `?page=2&per_page=25`.
- The response is a **status code** and a **body**, usually JSON.
- The codes to know: **200** (success), **400** (malformed request), **401** (unauthorized: missing or invalid key), **404** (resource not found), **429** (too many requests), **500** (server error).
- An **API key**, sent in a header, identifies the caller; a **rate limit** protects the server by refusing requests that come too often; **pagination** cuts large results into pages.

The following figure sums up the conversation we are about to have.

```python hide
fig, ax = plt.subplots(figsize=(7.4, 3.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6.2)
ax.add_patch(plt.Rectangle((0.1, 5.3), 2.8, 0.7, fc="white", ec=BLUE, lw=2)); ax.text(1.5, 5.65, "your program", ha="center", va="center", fontsize=9, color=BLUE, weight="bold")
ax.add_patch(plt.Rectangle((7.1, 5.3), 2.8, 0.7, fc="white", ec=ORANGE, lw=2)); ax.text(8.5, 5.65, "the shop's API", ha="center", va="center", fontsize=9, color=ORANGE, weight="bold")
ax.plot([1.5, 1.5], [0.2, 5.3], color=MUTED, lw=1, ls=":"); ax.plot([8.5, 8.5], [0.2, 5.3], color=MUTED, lw=1, ls=":")
exchanges = [("GET /products (no key)", "401 invalid key", RED), ("GET /products?page=1 + key", "200 + 25 products + \"next\"", AQUA), ("GET …page=2, page=3", "200, 200", AQUA), ("GET …page=4", "429 + Retry-After: 1", ORANGE), ("(wait 1 s) GET …page=4", "200 …", AQUA)]
for i, (req, rep, col) in enumerate(exchanges):
    y = 4.7 - i * 0.95
    ax.annotate("", xy=(8.5, y), xytext=(1.5, y), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.3)); ax.text(5.0, y + 0.1, req, ha="center", fontsize=8.5, color=INK2)
    ax.annotate("", xy=(1.5, y - 0.42), xytext=(8.5, y - 0.42), arrowprops=dict(arrowstyle="->", color=col, lw=1.3, ls="--")); ax.text(5.0, y - 0.31, rep, ha="center", fontsize=8.5, color=col)
fig.savefig("figures/ch05-api.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![The conversation with the API: a request without a key is refused (401), a valid request returns a page of results, and a request that comes too fast receives a 429 and has to wait.](figures/ch05-api.png)

Let us start with a manual call, without a key, then with one.

```python
r1 = requests.get(url + "/api/v1/products")
print(r1.status_code, r1.json())
key = {"X-API-Key": "demo-key-123"}
r2 = requests.get(url + "/api/v1/products", headers=key, params={"page": 1, "per_page": 25})
body = r2.json()
print(r2.status_code, {k: body[k] for k in ("page", "per_page", "total", "pages", "next")}); print(body["data"][0])
```
<!--output-->
```text
401 {'error': 'missing or invalid API key'}
200 {'page': 1, 'per_page': 25, 'total': 120, 'pages': 5, 'next': '/api/v1/products?page=2&per_page=25'}
{'product_id': 1, 'name': 'Saucepan nordic', 'category': 'Cookware', 'selling_price': 42.9}
```

Without a key, the server answers **401** and an error message in JSON; with the key, **200** and a body that contains the first page: 25 products out of 120 in total, spread over 5 pages, with the address of the next page. To get everything, you have to **go through the pages**. The server limits the rate: it accepts three requests per second, then answers **429** with the `Retry-After` header (here, the number of seconds to wait; some servers put a date in it). A well-behaved client **obeys**; a client that insists or works around the limit risks being banned.

```python
def all_pages(path, headers, per_page=25):
    api_products, page, tries_429 = [], 1, 0
    while page:
        r = requests.get(url + path, headers=headers, params={"page": page, "per_page": per_page})
        if r.status_code == 429:
            tries_429 += 1; time.sleep(int(r.headers["Retry-After"])); continue
        r.raise_for_status()
        body = r.json(); api_products += body["data"]
        page = page + 1 if body["next"] else None
    return pd.DataFrame(api_products), tries_429
before = len(server.log)
df_api, n429 = all_pages("/api/v1/products", key, per_page=10)
print(len(df_api), "products in", Counter(s for _, s in server.log[before:])[200], "successful requests; at least one 429 refusal met:", n429 > 0)
```
<!--output-->
```text
120 products in 12 successful requests; at least one 429 refusal met: True
```

With ten products per page, it takes 12 successful requests to retrieve the 120 products, and the server gave us **at least one 429 refusal** along the way (the exact number depends on when you start, since the limit is measured in seconds): at each refusal, the program waited for the time announced, then resumed at the same page. The loop also does two important things: it **stops** the pagination when the `next` field is empty, and it **raises an error** (`raise_for_status`) for any unexpected code, instead of carrying on silently with incomplete data.

We still have to **check** what we received. An unchecked collection is a source of invisible errors: we check the number of rows, the uniqueness of the key, and, here, the agreement with the catalog the business already has.

```python
check = df_api.merge(prod[["product_id", "selling_price"]], on="product_id", suffixes=("_api", "_file"))
print("rows:", len(df_api), "| unique identifiers:", df_api["product_id"].is_unique, "| prices identical to the file:", bool((check["selling_price_api"] == check["selling_price_file"]).all()))
```
<!--output-->
```text
rows: 120 | unique identifiers: True | prices identical to the file: True
```

> 🧭 **In practice.** Four habits prevent most incidents: **read the documentation** of the API (limits, authentication, versions); **never write the key in shared code** (read it from an environment variable); **record the date and version** of what you collected; **keep the raw responses** before transforming them, so that you can redo the analysis if the API changes.

### 5.5.3 Web scraping

When there is neither an API nor a file to download, you can sometimes **read the web page** that a human would see: this is **web scraping**. You download the page's **HTML** code, then locate the tags that hold the information you want. It is powerful, but fragile and subject to rules: before you write a line of code, you must ask whether you **have the right** to do it and whether you **can do it politely**.

#### The rules of the game

In a `robots.txt` file at its root, a site publishes the rules it asks robots to follow: the disallowed paths, and sometimes a minimum delay between two requests. This file is not a law, but it is the **convention**: ignoring it is impolite, and sometimes opens the door to a dispute. Python's `urllib.robotparser` module reads it.

```python
from urllib.robotparser import RobotFileParser
rp = RobotFileParser(url + "/robots.txt"); rp.read()
print("catalog allowed:", rp.can_fetch("*", url + "/catalog"), "| internal stock allowed:", rp.can_fetch("*", url + "/private/stock"), "| requested delay:", rp.crawl_delay("*"), "s")
```
<!--output-->
```text
catalog allowed: True | internal stock allowed: False | requested delay: 1 s
```

The catalog is allowed, the `/private/stock` path is disallowed, and the site asks for one second between two requests. We will follow these rules. A site's **terms of use** (which cannot be read in `robots.txt`) may forbid automated collection or commercial reuse: read them **beforehand**, and keep a record that you did.

#### Reading a page

Here is the code of one product card in the demonstration catalog, as returned by `requests`.

```python
html = requests.get(url + "/catalog?page=1").text
print(html.split("\n")[2])
```
<!--output-->
```text
<div class="product" data-id="1"><h2 class="name">Saucepan nordic</h2><span class="category">Cookware</span><span class="price">$42.90</span></div>
```

The **BeautifulSoup** library parses the HTML and lets you look up tags by their name or their **class**. Extracting the page takes a few lines.

```python
from bs4 import BeautifulSoup
def read_page(html):
    soup = BeautifulSoup(html, "html.parser")
    return [{"product_id": int(c["data-id"]), "name": c.select_one(".name").text, "category": c.select_one(".category").text,
             "selling_price": float(c.select_one(".price").text.replace("$", "").replace(",", "").strip())} for c in soup.select("div.product")]
print(read_page(html)[:2])
```
<!--output-->
```text
[{'product_id': 1, 'name': 'Saucepan nordic', 'category': 'Cookware', 'selling_price': 42.9}, {'product_id': 2, 'name': 'Skillet matte', 'category': 'Cookware', 'selling_price': 38.9}]
```

Next, we go through the pages **while identifying ourselves and respecting the requested delay**, then check the result against the API.

```python
who = {"User-Agent": "shop-analysis-bot (contact: data@shop.example)"}      # says who is asking, and how to reach you
def scrape(path, pages=12, delay=1.0):
    rows_ = []
    for p in range(1, pages + 1):
        rows_ += read_page(requests.get(url + path, params={"page": p}, headers=who).text); time.sleep(delay)
    return pd.DataFrame(rows_)
df_web = scrape("/catalog")
print(len(df_web), "products read from the pages |", "identical to the API:", bool(df_web.sort_values("product_id").reset_index(drop=True)[["product_id", "selling_price"]].equals(df_api.sort_values("product_id").reset_index(drop=True)[["product_id", "selling_price"]])))
```
<!--output-->
```text
120 products read from the pages | identical to the API: True
```

The 120 products read from the pages are identical to those of the API (same identifiers, same prices): the collection is **verified**. In this example, the API is simpler, faster, and more stable than reading the pages: **when an API exists, it is the one to use**.

#### Fragility

A scraper depends on the **structure** of the page, which a webmaster can change at any time, without warning. The demonstration server publishes a second version of the catalog, `catalog-v2`, which contains the same products with different tags.

```python
v2 = requests.get(url + "/catalog-v2", params={"page": 1}).text
print("products found by the same code on the new version:", len(read_page(v2)))
```
<!--output-->
```text
products found by the same code on the new version: 0
```

The program does not crash: it finds **0 products** and carries on. This is the worst case, a **silent** failure: an analysis built on this result would be empty, and nobody would notice. Hence the golden rule: **all scraping comes with checks** (expected number of rows, plausible values, comparison with the previous collection) that stop the program when something has changed.

```python
def read_page_safely(html, expected=10):
    rows_ = read_page(html)
    if len(rows_) != expected:
        raise ValueError(f"page structure changed? {len(rows_)} products found, {expected} expected")
    return rows_
try:
    read_page_safely(v2)
except ValueError as e:
    print("Alert:", e)
```
<!--output-->
```text
Alert: page structure changed? 0 products found, 10 expected
```

### 5.5.4 Ethics and law

Automated collection raises questions that code does not settle, and that you deal with **before** coding. The principles below are general; the exact rules depend on the country and the applicable law, and should be checked by the right person in the business.

- **Respect the terms of use and `robots.txt`.** An explicit ban on automated collection or commercial reuse is to be respected, even if you **can** technically get around it.
- **Do not overload** the server: a delay between requests, off-peak hours, no uncontrolled parallel collection. A robot that is too fast looks like an attack.
- **Avoid personal data.** Collecting names, signed reviews, or profiles falls under data protection rules, even if this information is public: it keeps its original purpose.
- **Identify yourself.** An honest robot says who it is (an explicit `User-Agent` header with a contact); the terms may require a key.
- **Cite the source and the date**, and do not redistribute data protected by copyright or by a database right.
- **Prefer the official route**: an API, an open file, a partnership. It is more stable, faster, and legitimate.

> ✅ **Key takeaways.**
> - Read **open data** along with their **description** (producer, date, license, definitions), and cite them; the same content can be read as **CSV, JSON, or XML**.
> - An **API** is called with a **key**, **parameters**, and **pagination**; handle the codes **200, 401, 404, 429, 500** explicitly; **obey** `Retry-After`.
> - **Check** every collection (number of rows, unique keys, agreement with another source) and keep the **raw response**.
> - **Scraping** is the last resort: read `robots.txt` and the terms of use, space out your requests, and add **checks** that stop the program when the page changes.
> - **Always prefer the official route** (API, open file) to scraping pages.

> 📒 **Practice.** Workbook, chapter 5: applications 5.7 and 5.8, exercise 5.12.

```python hide
server.stop()
print("NUM pen_min", round(float(by_city["customers_per_1000"].min()), 3)); print("NUM pen_max", round(float(by_city["customers_per_1000"].max()), 3))
print("NUM pen_ratio", round(float(by_city["customers_per_1000"].max() / by_city["customers_per_1000"].min()), 3))
print("NUM per_page", body["per_page"]); print("NUM total", body["total"]); print("NUM pages", body["pages"])
print("NUM n_api", len(df_api)); print("NUM n_req", -(-len(df_api) // 10)); print("NUM n_web", len(df_web)); print("NUM n_v2", len(read_page(v2)))
```
<!--output-->
```text
NUM pen_min 5.6
NUM pen_max 13.4
NUM pen_ratio 2.393
NUM per_page 25
NUM total 120
NUM pages 5
NUM n_api 120
NUM n_req 12
NUM n_web 120
NUM n_v2 0
```
