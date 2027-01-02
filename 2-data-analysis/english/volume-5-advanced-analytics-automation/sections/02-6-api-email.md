## 2.6 ➕ Going further: API integration and email report distribution

> 🧭 **Optional section.** The two ends of the chain: **reading** data that a service makes available, and **sending** the result. The API in this section is a small **local** service, started and then stopped within the chapter (port 20120), and the email server is a local **test** server (port 20130): nothing leaves the machine.

### 2.6.1 An API in three ideas

An **API** (*application programming interface*) is an entrance made for programs: instead of downloading a file by hand, we send a **request** to an address and receive a **response**, most often in JSON. Three ideas are enough to get started.

1. **A request has an address, parameters, and an identity.** Here: `GET /parcels`, with the parameters `cursor=c0` and `size=500`, and a **key** sent in a header (`Authorization: Bearer …`) that says who is asking.
2. **A response has a code that says how it went**, even before its content.
3. **An API limits what we can ask of it**: volume per page, number of requests per minute, access rights.

| Code | Meaning | What to do |
|---|---|---|
| **200** | success | read the response |
| **401** / **403** | not identified / not authorized | stop: the key is missing, expired, or insufficient |
| **404** | not found | stop: the address or the identifier is wrong |
| **429** | too many requests | wait (the `Retry-After` header says how long, in seconds or as a date), then retry |
| **500**, **502**, **503** | failure on the service's side | retry after a wait, only a few times |

Our fictional service is that of a **carrier**: it returns the parcels of 2025 (ship date, delivery date, promised time, late or not). To make the examples reproducible, it is **programmed** to fail: its seventh request gets an error 500 and the tenth an error 429. Here first is what the service answers to a request **without a key**, then with the demonstration key.

```python hide
os.environ["PARCEL_API_KEY"] = "demo-key-0000"      # dummy value, used only in this chapter
```

```python hide-code
import requests
from collections import Counter
with P.api_server(20120, os.environ["PARCEL_API_KEY"]) as url:
    print("without a key:", requests.get(url + "/parcels").status_code)
    r = requests.get(url + "/parcels", params={"size": 2}, headers={"Authorization": "Bearer " + os.environ["PARCEL_API_KEY"]})
    print("with a key:", r.status_code, "| next:", r.json()["next"], "| total:", r.json()["total"])
    print(pd.DataFrame(r.json()["data"]).drop(columns=["order_date", "damaged"]).to_string(index=False))
```
<!--output-->
```text
without a key: 401
with a key: 200 | next: c2 | total: 7504
 order_id   carrier  ship_date delivery_date  promised_days  late
    23450 Carrier A 2025-01-03    2025-01-07              6     0
    23452 Carrier A 2025-01-10    2025-01-13              6     0
```

The response contains the data, a **cursor** (`next`) that points to the following page, and the **total** announced: an equivalent of the manifest of section 2.1, not to be neglected.

### 2.6.2 Reading every page, patiently

An API does not return everything at once: it splits the data into **pages**. To read everything, we must follow the cursors until there are none left. We must also **withstand the transient failures** of section 2.3.6: retry on 429 and 500, respecting the `Retry-After` header when the service gives one, and stop for good on the other errors (401, 404).

```python
trace = []

def fetch(session, address, params, sleep=time.sleep):
    for attempt in range(5):
        r = session.get(address, params=params, timeout=10)
        trace.append((params["cursor"], r.status_code))
        if r.status_code not in (429, 500, 502, 503):
            r.raise_for_status()
            return r.json()
        sleep(float(r.headers.get("Retry-After", 2 ** attempt)))      # our service answers in seconds
    raise RuntimeError("too many failures on page " + params["cursor"])
```

The function that goes through the pages is then short.

```python
def read_all(url, key):
    session = requests.Session()
    session.headers["Authorization"] = "Bearer " + key
    rows, cursor = [], "c0"
    while cursor:
        page = fetch(session, url + "/parcels", {"cursor": cursor, "size": 500})
        rows += page["data"]
        cursor = page["next"]
    return pd.DataFrame(rows), page["total"]
```

Let us run it on a fresh service, then **reconcile** the result with two references: the total announced by the API and the deliveries file of Volume III.

```python
with P.api_server(20120, os.environ["PARCEL_API_KEY"]) as url:
    parcels, announced_total = read_all(url, os.environ["PARCEL_API_KEY"])
deliveries = pd.read_csv(os.path.join(os.environ["DATA"], "deliveries.csv"))
print("pages:", len({c for c, _ in trace}), "| requests:", len(trace),
      "| codes received:", dict(Counter(k for _, k in trace)))
print("rows read:", fmt(len(parcels), 0), "| total announced:", fmt(announced_total, 0),
      "| 2025 deliveries in Volume III:", fmt((deliveries["order_date"] >= "2025-01-01").sum(), 0))
```
<!--output-->
```text
pages: 16 | requests: 18 | codes received: {200: 16, 500: 1, 429: 1}
rows read: 7,504 | total announced: 7,504 | 2025 deliveries in Volume III: 7,504
```

```python hide
P.fig_api_trace(trace, "ch02-api-trace.png")
```
<!--output-->
```text
figure: ch02-api-trace.png
```

![The eighteen requests needed to read the sixteen pages: the seventh (error 500) and the tenth (429, too many requests) are retried, and the reading ends without anyone having to step in. Chart drawn from the real requests made to the local service.](figures/ch02-api-trace.png)

The three numbers agree: everything has been read. The two transient failures were **absorbed** by the retries, without any intervention. Notice also what the function **does not do**: it does not retry a 401 (the key is wrong, a hundred attempts would change nothing), and it stops after five attempts.

To bring these data into the warehouse, we first write them **as they are** in the raw landing folder (one file per extraction, dated), then load them **by merge** on their key, like the files of section 2.1: an API that returns the same page twice must not double the parcels. For large extractions, when the API allows it, we also ask for "only what has changed since a given date" (services often call this a *modified since* parameter), with the same **reservation** as for the watermark of section 2.1.4: a service that corrects old data must then offer a **modification** date, not only a creation date.

> ⚠️ **Pitfall: reading an API as if it were free and unlimited.** Quotas, prices, terms of use, and data protection apply to APIs as they do to files. Read the documentation, **ask for the minimum** of fields and rows, cache what does not change, and do not store personal data you do not need.

### 2.6.3 Secrets: never in the code

The API key is a **secret**: whoever holds it can act in the company's name. Some elementary rules.

- **Not in the code.** A secret written in a script ends up in a Git repository, then in a history that anyone with access can read, **even after the line has been deleted**.
- **In the environment or in a vault.** The program reads an **environment variable** (or queries a secrets vault); the value is set by the person who deploys it. In development, an **unversioned** `.env` file (listed in `.gitignore`) stands in for the vault.
- **Never in the log or in an error message.** A log travels more than the database does.
- **One secret per use, replaceable.** If one of them leaks, we **revoke** it and generate a new one; that is why a secret is never shared among ten uses.

```python
def secret(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"environment variable {name} is missing: see the vault "
                           "(or the unversioned .env file)")
    return value

class MaskSecrets(logging.Filter):
    def filter(self, record):
        record.msg, record.args = re.sub(r"Bearer \S+", "Bearer ***", record.getMessage()), ()
        return True
```

The function `secret` fails **immediately and clearly** if the variable is missing (better than an obscure 401 error twenty minutes later). The filter, attached to the log, masks what looks like a key before the line is written: a second line of defense, because programming mistakes do happen.

```python hide-code
try:
    secret("NONEXISTENT_PASSWORD")
except RuntimeError as e:
    print("clear error:", e)
secret_buffer = io.StringIO()
jc = logging.getLogger("demo_secret"); jc.setLevel(logging.INFO); jc.propagate = False
gc = logging.StreamHandler(secret_buffer); gc.addFilter(MaskSecrets()); jc.addHandler(gc)
jc.info("request with the header Authorization: Bearer %s", secret("PARCEL_API_KEY"))
print("in the log:", secret_buffer.getvalue().strip())
```
<!--output-->
```text
clear error: environment variable NONEXISTENT_PASSWORD is missing: see the vault (or the unversioned .env file)
in the log: request with the header Authorization: Bearer ***
```

### 2.6.4 Distributing the result by email

The report exists, now it has to reach its readers. An email is built in three layers: **headers** (sender, recipients, subject), a **body** (ideally in two versions, plain text and HTML, for mail programs that display only one of them), and **attachments**. The standard library `email` assembles them, and `smtplib` sends them to an SMTP server.

Let us prepare the content: November revenue by channel, compared with October, computed on the warehouse of section 2.3.

```python hide-code
rev = wh3.execute("""SELECT channel, round(sum(amount) FILTER (WHERE strftime(order_date, '%Y-%m') = '2025-11')) AS nov,
                            round(sum(amount) FILTER (WHERE strftime(order_date, '%Y-%m') = '2025-10')) AS octo
                     FROM fact_line GROUP BY channel ORDER BY channel""").df()
rev["change"] = (rev["nov"] / rev["octo"] - 1) * 100
total_nov, total_oct = rev["nov"].sum(), rev["octo"].sum()
report = pd.DataFrame({"Channel": rev["channel"], "November ($, with tax)": rev["nov"].map(lambda x: fmt(x, 0)), "October ($, with tax)": rev["octo"].map(lambda x: fmt(x, 0)), "Change": rev["change"].map(lambda x: fmt(x, 1, True) + "%")})
print(report.to_string(index=False))
print("total November: $" + fmt(total_nov, 0), "| October: $" + fmt(total_oct, 0))
```
<!--output-->
```text
Channel November ($, with tax) October ($, with tax) Change
   Shop                 60,587                51,321 +18.1%
 Social                 18,454                12,208 +51.2%
Website                 64,851                56,535 +14.7%
total November: $143,892 | October: $120,064
```

We turn it into a message: plain text, HTML version, and the detail as an attachment.

```python
import smtplib
from email.message import EmailMessage
note = "Computed on checked rows; 25 duplicate rows set aside in November (quarantine)."
msg = EmailMessage()
msg["From"], msg["To"] = "reports@shop.example", "owner@shop.example"
msg["Reply-To"] = "analyst@shop.example"
msg["Subject"] = f"November 2025 revenue: ${fmt(total_nov / 1000, 0)} thousand with tax"
msg.set_content(f"November: ${fmt(total_nov, 0)} with tax, against ${fmt(total_oct, 0)} in October.\n"
                f"{note}\nThe detail is attached.")
msg.add_alternative(P.report_html(report, "November 2025 revenue", note), subtype="html")
msg.add_attachment(rev.to_csv(index=False), subtype="csv", filename="revenue_november_2025.csv")
```

The addresses use the reserved domain `.example`, which points to no real mailbox. Sending takes one function, with a **dry run option** as for the pipeline (section 2.2.2): in a dry run, we display what would go out without sending anything.

```python
def send(message, host="127.0.0.1", port=20130, dry_run=False):
    if dry_run:
        return '[dry run] "' + message["Subject"] + '" to ' + message["To"]
    with smtplib.SMTP(host, port, timeout=10) as server:
        server.send_message(message)
    return "sent"
```

Let us try, in order: the dry run, the sending to the test server, then the sending when **nobody is listening** (the transient failure of section 2.3.6, with three attempts).

```python hide-code
print(send(msg, dry_run=True))
with P.smtp_server(20130) as inbox:
    print(send(msg))
try:
    P.with_retries(lambda: send(msg, port=20139), attempts=3, sleep=lambda s: None)
except ConnectionError as e:
    print("server unreachable after 3 attempts:", type(e).__name__)
```
<!--output-->
```text
[dry run] "November 2025 revenue: $144 thousand with tax" to owner@shop.example
sent
server unreachable after 3 attempts: ConnectionRefusedError
```

The test server has kept the message. Let us reread it **as its recipient would**, to check what really went out: the subject, the recipients, the attachments and their content.

```python
import email, email.policy
got = email.message_from_bytes(inbox[0]["bytes"], policy=email.policy.default)
att = next(got.iter_attachments())
print("subject:", got["Subject"], "| to:", got["To"])
print("parts:", [p.get_content_type() for p in got.walk() if not p.is_multipart()])
print("attachment:", att.get_filename(), "| same content as the original:",
      att.get_content().splitlines() == rev.to_csv(index=False).splitlines())
```
<!--output-->
```text
subject: November 2025 revenue: $144 thousand with tax | to: owner@shop.example
parts: ['text/plain', 'text/html', 'text/csv']
attachment: revenue_november_2025.csv | same content as the original: True
```

```python hide
if os.environ.get("REGENERATE_SCREENSHOTS") == "1":
    from tools_capture import capture
    html_got = got.get_body(preferencelist=("html",)).get_content()
    capture(P.email_page(got["From"], got["To"], got["Subject"], [att.get_filename()], html_got), "figures/ch02-email.png", width=760, height=330, html=True)
```

![The message as the test server received it: subject, sender, recipient, attachment, and the table of the HTML body. Real screenshot of an HTML page built from the message as reread; the layout is generic and reproduces no existing mail program.](figures/ch02-email.png)

To send **for real**, we must also connect to a company SMTP server, encrypt the connection, and log in, with credentials that are **secrets** too, read from the environment. **Not run here**, the code looks like this:

```python noexec
import ssl
with smtplib.SMTP("smtp.company.example", 587) as server:
    # encrypts the connection, and checks the server's certificate
    server.starttls(context=ssl.create_default_context())
    server.login(secret("SMTP_USER"), secret("SMTP_PASSWORD"))
    server.send_message(msg)
```

### 2.6.5 Thinking about distribution

Sending is easy; sending **well** takes a few decisions, made once and in writing.

| Question | Good practice |
|---|---|
| **To whom?** | a **mailing list** managed separately, not an address typed into the code; one person responsible for the list |
| **When?** | **after** the checks and never before: a report that goes out in spite of a failed check is worse than a late report |
| **What?** | a readable summary in the body, the detail as an attachment **or, better, a link** to the dashboard, which stays up to date |
| **Which data?** | the **minimum**: no customer addresses or personal data in an attachment that will travel from inbox to inbox |
| **Which version?** | the **calculation date** and the period in the subject, and the note on the rows set aside in the body |
| **Who answers?** | a **human** reply address (`Reply-To`): a report that nobody can ask questions about is read with suspicion |
| **And if it fails?** | retries (section 2.3.6), then an alert to the analyst, never silence |
| **Who really reads it?** | **ask**: an automatic report that nobody reads any more is a cost, not a service |

> 🧭 **In practice: the first sending goes to yourself.** Before plugging in the management list, send the first three cycles to the analyst alone, compare them with what you would have produced by hand (this is the **cross-check** of this volume), then open up the distribution. Keep a permanent **test mode** too (the dry run of this chapter) for future changes.

> ✅ **Key takeaways.**
> - We read an API with an **address**, an **identity**, and **response codes**; we **follow the cursors** of the pagination and **reconcile** the number of rows read with the total announced.
> - We **retry** 429 and 500 (wait, limited attempts, respect for `Retry-After`), never 401 or 404.
> - A **secret** lives in the environment or in a vault: never in the code, never in the log; its absence must cause an **early, clear** failure.
> - An email is built from **headers, a body (plain text and HTML), and attachments**; we **reread** it to check what went out, and we offer a **dry run**.
> - Distribution is a decision: **who, when (after the checks), what (the minimum), which version, who answers, who reads**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.8 and 2.9, exercises 2.13 and 2.14.
