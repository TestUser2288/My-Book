## 5.5 ➕ Going further: collecting data by scraping and through an API

> 🧭 **Optional section.** Until now, the data arrived in files. Sometimes we have to **go and get it**: from a web page, or from a service that exposes it. This section shows how to do this properly, with its technical and legal limits, on a small site **built on your own machine**: no example opens a connection to the outside.

### 5.5.1 Three ways to get data

Before writing a single line of collection code, ask yourself whether it is necessary. In order of preference:

1. **A file or direct access** provided by the owner of the data (export, shared database). This is the most reliable way, and it is almost always possible to ask for it.
2. **An API** (*Application Programming Interface*): the service exposes its data in a format meant for machines (JSON), with documentation, rules of use and quotas.
3. **Web scraping**: we **read the web page** as a browser would and extract the information from it. There is no contract: the page can change without notice, and this use may be forbidden.

Scraping is the last resort: it is **fragile** (5.5.6) and **legally uncertain** (5.5.2). When an API exists, use it.

### 5.5.2 The rules of the game: law, ethics, politeness

Collecting public data is not automatically allowed. Here is a list of checks to make **beforehand**:

| Question | Why |
|---|---|
| Do the site's **terms of use** allow automated extraction? | A site can forbid it, and breaking these terms can make you liable. |
| Does the **`robots.txt`** file declare the page off limits to robots? | This is the standard mechanism by which a site says where it accepts robots. Respecting it is a basic rule. |
| Is the data **personal**? | "Public" data is still subject to data protection (5.4.4): having access does not mean having the right to do anything with it. |
| Is the content **protected** (copyright, database rights)? | Extracting is not reusing: republication may be forbidden. |
| Does your collection **put a load** on the server? | A robot that goes too fast looks like an attack. We limit the rate and identify ourselves. |

> ⚠️ **This book does not give you legal advice.** The rules vary by country and by site. When in doubt, ask for official access: it is almost always faster than an improvised collection, and free of risk.

### 5.5.3 A local demo site

To practice without a real target, we start a small server **in a thread on our own machine**. It offers: a `robots.txt` file that forbids the `/private/` folder, a `/catalog` page that lists the 48 products in HTML, and an `/api/reviews` API that returns 400 customer reviews, **paginated** and **rate limited** (the server refuses one request in seven, as a real overloaded service would).

```python hide
reviews_demo = pd.read_csv("data/reviews.csv").head(400).fillna("")
_server = local_server(catalog, reviews_demo)
base = _server.__enter__()
NUM("local server on the loopback interface (127.0.0.1)", base.startswith("http://127.0.0.1:"))
```
<!--output-->
```text
NUM local server on the loopback interface (127.0.0.1) True
```

### 5.5.4 Scraping an HTML page

A respectful collector starts by reading `robots.txt`. The standard library knows how to interpret it.

```python
import requests
from urllib import robotparser

robots = robotparser.RobotFileParser(base + "/robots.txt")
robots.read()
print(robots.can_fetch("*", base + "/catalog"), robots.can_fetch("*", base + "/private/customers"), robots.crawl_delay("*"))
```
<!--output-->
```text
True False 1
```

The `/catalog` page is allowed, the `/private/` folder is not, and the site asks for **one second between two requests** (`Crawl-delay`). If we insist on a forbidden page, the server answers with a **403** code (access denied); a good robot does not even try.

The content of an HTML page is a **tree of tags**. The `BeautifulSoup` library lets us point to elements with **CSS selectors**: `div.product` means the `div` tags of class `product`, `.price` the elements of class `price`.

```python
from bs4 import BeautifulSoup

page = requests.get(base + "/catalog", timeout=5).text
soup = BeautifulSoup(page, "html.parser")
products = [{"product_id": d["data-id"], "label": d.select_one(".name").text,
             "price": float(d.select_one(".price").text.replace("$", ""))} for d in soup.select("div.product")]
```

```python hide-code
scraped = pd.DataFrame(products)
print(scraped.head(3).to_string(index=False))
print("products extracted, identical to the source catalog:", (len(scraped), bool((scraped["product_id"].to_numpy() == catalog["product_id"].to_numpy()).all() and np.allclose(scraped["price"], catalog["list_price"]))))
```
<!--output-->
```text
product_id           label  price
      P001  Dish in cotton  33.09
      P002   Dish in glass  31.61
      P003 Dish in ceramic  12.75
products extracted, identical to the source catalog: (48, True)
```

Three points need attention: the **raw text** contains symbols ("\$") to remove before converting to a number; we use **stable attributes** (`data-id`) rather than the order of appearance; and we **check** the result against what we know (here, the 48 products and their prices match the catalog).

### 5.5.5 Querying a paginated, rate-limited API

An API returns **structured** data: no more decoding HTML. But it does not deliver everything at once: it splits the result into **pages**, and each response says whether there is a next one. It also **limits** the number of requests per minute: beyond that, it answers **429 Too Many Requests**, often with a `Retry-After` header that says when to try again.

A naive collector ignores this code and loses pages **without knowing it**. Let us see it first.

```python hide-code
from tools_ch05 import _Handler
_Handler.counter = 0
responses = [requests.get(f"{base}/api/reviews?page={p}&size=25", timeout=5) for p in range(1, 17)]
ok = [r.status_code == 200 for r in responses]
received = sum(len(r.json()["results"]) for r in responses if r.status_code == 200)
print("naive collector: pages received out of 16, reviews received out of 400:", (sum(ok), received))
print("pages lost with no visible error:", [p for p, o in enumerate(ok, 1) if not o])
```
<!--output-->
```text
naive collector: pages received out of 16, reviews received out of 400: (14, 350)
pages lost with no visible error: [7, 14]
```

Only 14 pages out of 16 arrived (350 reviews out of 400); pages 7 and 14 are missing, and nothing said so: the review dataset is **silently truncated**. The correct collector handles the 429 explicitly, with an **increasing wait** (*exponential backoff*) so as not to make the overload worse, and a **limited number of attempts**.

```python
import time

def read_page(session, url, attempts=5):
    for k in range(attempts):
        r = session.get(url, timeout=5)
        if r.status_code == 429:                                    # too many requests: wait, then try again
            time.sleep(float(r.headers.get("Retry-After", 0)) + 0.01 * 2 ** k)
            continue
        r.raise_for_status()                                        # any other error is a real error
        return r.json()
    raise RuntimeError(f"gave up after {attempts} attempts: {url}")
```

```python
session, collected_reviews, page = requests.Session(), [], 1
while page:                                                         # the response says whether there is a next page
    response = read_page(session, f"{base}/api/reviews?page={page}&size=25")
    collected_reviews += response["results"]
    page = response["next"]
```

```python hide-code
collected = pd.DataFrame(collected_reviews)
print("robust collector: reviews collected, unique identifiers, identical to the source:", (len(collected), int(collected["review_id"].nunique()), collected["text"].tolist() == reviews_demo["text"].tolist()))
```
<!--output-->
```text
robust collector: reviews collected, unique identifiers, identical to the source: (400, 400, True)
```

All 400 reviews are there, **without duplicates**, identical to the source. For data engineering, the principle is that of 5.1: we **keep the raw response** (in the staging layer, with the collection date), then transform it; and a rerun must be **idempotent**, which is why a review identifier is useful, to merge rather than append.

### 5.5.6 Fragility and monitoring

A scraper relies on the **structure of the page**, which nobody promises to keep. The demo site has a second layout, `/catalog-v2`, which contains the same products with **other tags**: the `div.product` selector no longer finds anything.

```python hide-code
page2 = BeautifulSoup(requests.get(base + "/catalog-v2", timeout=5).text, "html.parser")
print("products found by the original selector (old page, new page):", (len(soup.select("div.product")), len(page2.select("div.product"))))
print("products found by a selector suited to the new page, article[id]:", len(page2.select("article[id]")))
```
<!--output-->
```text
products found by the original selector (old page, new page): (48, 0)
products found by a selector suited to the new page, article[id]: 48
```

The worst scenario is not an error, it is an **empty result that goes unnoticed**: the pipeline carries on and the day's table is empty. The defense is that of 5.2: a **check on arrival** ("we expect 48 products, at least 40"), which stops the load and raises an alert rather than publishing nothing.

```python hide
_server.__exit__(None, None, None)
```

> ✅ **Key takeaways (collection).**
> - In order of preference: **direct access**, then an **API**, then **scraping** as a last resort.
> - Before collecting: terms of use, **`robots.txt`**, personal data, rights to the content. The collector **identifies itself** and **limits its rate**.
> - Go through a **paginated** API until the last page; handle a **429** response with an increasing wait and a bounded number of attempts. Ignoring a 429 **silently truncates the data**.
> - A scraper depends on the structure of the page: **stable selectors**, a **volume check** on arrival, an alert if the result is empty.
> - Keep the **raw response** with its collection date, and load it in an **idempotent** way.

> 📒 **Practice.** Workbook, chapter 5: application 5.9 (collecting from the local site) and exercise 5.12.
