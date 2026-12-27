## 7.4 From prototype to real use

A demo that people like almost always ends up receiving the question: *"Can we leave it online for the whole team?"* The honest answer is: **not as it is**. This section lists what separates a prototype from a usable tool (configuration, secrets, privacy, performance, logs, hosting, accessibility, licenses, maintenance) and points out the moment when you should stop polishing the application and change the architecture.

### 7.4.1 Configuration and secrets

An application that works on its author's computer almost always contains **hidden choices**: a file path, a database address, an access key. Two rules make them manageable.

1. **The configuration comes from outside the code**: environment variables or a configuration file, with a reasonable default value. The churn application reads its data file from the variable `APP_DATA`, and we change environments (test, production) without touching the code.
2. **A secret is never written in the code or in the repository.** Streamlit reads secrets from a `secrets.toml` file, which is excluded from the code repository, or from a vault of the hosting platform.

```toml noexec
# .streamlit/secrets.toml  (this file is in .gitignore: it is never put under version control)
API_KEY = "confidential-value"
```

What happens when the secret is missing? We announced it in 7.2.6; here is the measurement, with an application that reads `st.secrets["API_KEY"]` without any precaution, and another that checks first.

```python hide-code
write("app_secret_protected.py", '''
    import streamlit as st
    try:
        key = st.secrets["API_KEY"]
    except Exception:
        st.error("Missing configuration: the secret API_KEY is not defined.")
        st.stop()
    st.write("key received, length", len(key))
''')
import contextlib, io
with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
    raw = AppTest.from_file(os.path.join(TMP, "app_secret.py"), default_timeout=60).run()
prot = AppTest.from_file(os.path.join(TMP, "app_secret_protected.py"), default_timeout=60).run()
prot_ok = AppTest.from_file(os.path.join(TMP, "app_secret_protected.py"), default_timeout=60)
prot_ok.secrets["API_KEY"] = "abcdef"; prot_ok.run()
print("raw application, secret missing       :", len(raw.exception), "exception displayed")
print("protected application, secret missing :", len(prot.exception), "exceptions;", prot.error[0].value)
print("protected application, secret present :", len(prot_ok.exception), "exceptions;", prot_ok.markdown[0].value)
```
<!--output-->
```text
raw application, secret missing       : 1 exception displayed
protected application, secret missing : 0 exceptions; Missing configuration: the secret API_KEY is not defined.
protected application, secret present : 0 exceptions; key received, length `6`
```

The "raw" application displays an **error trace** on the screen, which can reveal file paths and installation details to whoever sees it; the "protected" application displays a clear message and stops (`st.stop()`) without revealing anything. The test sets the secrets with `at.secrets[...]`, which makes it possible to check **both cases** without touching a real secret.

> ⚠️ **A leaked secret is a lost secret.** If it is written even once in a repository, a log or a screenshot, it must be **revoked and replaced**, not simply deleted from the file: the repository's history keeps it.

### 7.4.2 Who sees what: privacy and authentication

```python hide
import streamlit as st_
assert hasattr(st_, "login") and hasattr(st_, "user")
print("st.login and st.user present in version", st_.__version__)
```
<!--output-->
```text
st.login and st.user present in version 1.65.0
```

Our application displays the churn probability of a **profile typed in**, not of an identified customer. This is a design choice that limits the risk: no personal data go in or come out. As soon as the application lets you **look up a real customer** ("show me the risk for customer 1,482"), three questions become mandatory.

- **Who can open the application?** An application without authentication is accessible to anyone who knows the address. Authentication (the organization's accounts, an identity provider) is generally entrusted to the hosting platform or to a server placed in front of the application. The version of Streamlit installed here (1.65.0) also offers built-in sign-in functions (`st.login`, `st.user`); both do exist in this version, but we have **not** exercised them, because they require an external identity provider.
- **Who can see which data?** Signing in is not enough: the manager of one store has no reason to see the customers of another. Permissions are checked **on the server side**, never by hiding a button.
- **What do we keep?** The values typed in are data like any other: we do not put them in a shared cache (7.2.4), we do not write them in the logs (7.4.4), and we state on the screen, in a few words, what is kept.

> 💡 **No real data in a public demo.** The data in this book are simulated for precisely this reason: a demo can be shown to anyone. If it handles real data, it becomes an internal tool, with everything that this implies (access, retention, people's rights).

### 7.4.3 Performance: what we pay only once

At startup, the churn application reads the file and trains the model; after that, each interaction only makes a prediction. The measurement below compares the **first display** with an ordinary interaction, with and without `cache_resource`.

```python hide-code
import time
def duration(file):
    t = time.perf_counter()
    a = AppTest.from_file(os.path.join(TMP, file), default_timeout=120).run()
    cold = time.perf_counter() - t
    t = time.perf_counter()
    for v in (300, 150, 60):
        a.slider(key="recency").set_value(v).run()
    return cold, (time.perf_counter() - t) / 3
f_with, c_with = duration("app_churn.py")
f_without, c_without = duration("app_churn_no_cache.py")
print("with cache: an interaction is faster than the first display:", c_with < f_with)
print("without cache: an interaction costs at least 3 times more than with the cache:", c_without >= 3 * c_with)
```
<!--output-->
```text
with cache: an interaction is faster than the first display: True
without cache: an interaction costs at least 3 times more than with the cache: True
```

The first line is the behavior we expect of a well-built application: the **first** display is slow (it pays for the loading and the training), the next ones are fast. The second line measures what forgetting the cache would cost. The exact durations depend on the machine and are therefore not reproduced here; only the **ratio** matters.

A few settings, worth knowing without going into detail:

- **Train outside the application.** In real use, the model is not retrained at startup: it is **trained once** (chapter 4), saved, and the application **loads** it. Training inside the application was a shortcut for the demo.
- **Make the cache expire.** According to the documentation, `st.cache_data` accepts a lifetime (parameter `ttl`): a sales table reloaded every hour is not read again at every click, but does not stay out of date for a week either.
- **Several users.** The server shares its resources: two simultaneous users make two simultaneous reruns, and the load adds up. A ten-second computation, bearable for one person, becomes a queueing problem as soon as several users launch it at the same time; we have not measured this here.

### 7.4.4 Logging without betraying

An application in use must **leave traces**: without them, we do not know whether it is useful, whether it crashes, or who uses it for what. But a log is also a copy of the data: what we write in it stays in it. The rules are simple: one event per line, in a machine-readable format (JSON), a **hashed** session identifier, and **never** the values typed in as they are when a range is enough.

```python
import hashlib, time

def log_event(path, event, session, **fields):
    """One JSON line per event; the session is hashed, the values are already ranges."""
    row = {"ts": time.time(), "event": event,
           "session": hashlib.sha256(session.encode()).hexdigest()[:8], **fields}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def to_range(v, bounds):
    return next((f"<{b}" for b in bounds if v < b), f">={bounds[-1]}")
```

Let us use them as the application would: three simulations from two sessions, and one input error.

```python
path = os.path.join(TMP, "log.jsonl")
log_event(path, "simulation", "session-A", recency=to_range(300, [90, 180]), risk=to_range(0.574, [0.1, 0.3]))
log_event(path, "simulation", "session-A", recency=to_range(30, [90, 180]), risk=to_range(0.009, [0.1, 0.3]))
log_event(path, "simulation", "session-B", recency=to_range(120, [90, 180]), risk=to_range(0.25, [0.1, 0.3]))
log_event(path, "error", "session-B", type="input out of bounds")
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
for l in rows:
    print({k: v for k, v in l.items() if k != "ts"})
```
<!--output-->
```text
{'event': 'simulation', 'session': '1b9342d9', 'recency': '>=180', 'risk': '>=0.3'}
{'event': 'simulation', 'session': '1b9342d9', 'recency': '<90', 'risk': '<0.1'}
{'event': 'simulation', 'session': '8e57d96a', 'recency': '<180', 'risk': '<0.3'}
{'event': 'error', 'session': '8e57d96a', 'type': 'input out of bounds'}
```

The log contains neither the exact value of the recency, nor the session identifier in the clear, nor a precise probability: only what is needed to know **how many** simulations take place, **where** the tested profiles lie and **when** an error occurs. This is enough to answer "is the application useful?" without building up a sensitive file. The monitoring of a model in production, which is richer (error rate, drift, alerts), is covered in chapter 4, section 4.3.

### 7.4.5 Packaging and hosting

For an application to run anywhere other than on its author's computer, **everything** must come along: the code, the exact list of libraries, the model or the means to load it. The container is the usual solution: an image that holds the application and its environment, and that starts identically on any server. Here is the file that describes such an image for the churn application (**not run**: no container engine is available in the environment used to write this book; containers are covered in detail in chapter 4, section 4.6).

```dockerfile noexec
FROM python:3.12-slim
# LightGBM needs the system library libgomp, which is absent from the "slim" image
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
EXPOSE 8501
USER nobody
CMD ["streamlit", "run", "app/app_churn.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

The data are not in this image: the application reads them from the location given by the variable `APP_DATA` (7.4.1). What we add next is up to the hosting platform: an address (domain name), a certificate for HTTPS, authentication, automatic restart if the application crashes. The offers range from a managed service where you drop off your code to a server that you administer yourself; they differ in cost, level of control and operating effort (chapter 6 for the overview). **The choice of platform comes after** the choice of architecture (7.4.9), not before.

### 7.4.6 Accessibility

An interface is accessible when it can be used by people who see poorly, who do not distinguish certain colors, or who do not use a mouse. A few rules apply directly to a demo application:

- **Never encode information with color alone.** A "red" bar and a "blue" bar must also be told apart by a label, a sign (+ / −) or a position.
- **Sufficient contrast.** The web accessibility guidelines (WCAG, level AA) ask for a contrast ratio of at least **4.5:1** for body text and **3:1** for large text or graphical elements.
- **Alternative text** for every image that carries information, and explicit labels for every field.
- **Keyboard use**: every field must be reachable without a mouse.

The contrast criterion can be **computed**. The WCAG formula compares the relative luminance of two colors; it fits in a few lines.

```python
def luminance(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)
```

Let us apply it to this book's palette (colored text on the light background of the figures, and white text on each color).

```python
palette = dict(blue=BLUE, orange=ORANGE, aqua=AQUA, violet=VIOLET, red=RED, gray=MUTED)
rows = [(name, contrast(c, style.SURFACE), contrast("#ffffff", c)) for name, c in palette.items()]
tab = pd.DataFrame(rows, columns=["color", "on light background", "white text on it"]).set_index("color")
print(tab.round(2).to_string())
print("colors above 4.5 in both uses:", list(tab[(tab > 4.5).all(axis=1)].index))
```
<!--output-->
```text
        on light background  white text on it
color                                        
blue                   4.30              4.42
orange                 3.12              3.20
aqua                   2.74              2.82
violet                 8.33              8.56
red                    3.85              3.95
gray                   3.50              3.59
colors above 4.5 in both uses: ['violet']
```

The result is instructive: several colors of the palette, very good for telling curves apart, **do not reach 4.5:1** as soon as they carry text. Orange, for example, is a poor background for white text; this is why the figure of section 7.3.3 writes its labels in **black** on the orange boxes. A chart palette is not a text palette: check it before using it as one.

### 7.4.7 Licenses and dependencies

An application assembles libraries, each of which has a **license**. For internal use the risk is low; to distribute the application, or build it into a product, you must know what you have. The inventory starts with reading the installed metadata, which can be automated.

```python
from importlib import metadata as md

def license_of(name):
    m = md.metadata(name)
    classes = [c.split("::")[-1].strip() for c in (m.get_all("Classifier") or []) if c.startswith("License ::")]
    field = (m.get("License") or "").strip().splitlines()
    return m.get("License-Expression") or " ; ".join(classes) or (field[0][:40] if field else "not declared")

for name in ["streamlit", "lightgbm", "pandas", "numpy", "scikit-learn"]:
    print(f"{name:13s} {md.version(name):8s} {license_of(name)}")
```
<!--output-->
```text
streamlit     1.65.0   Apache-2.0
lightgbm      4.7.0    MIT
pandas        3.0.6    BSD License
numpy         2.5.3    BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0
scikit-learn  1.9.1    BSD-3-Clause
```

All these libraries have so-called **permissive** licenses (Apache, MIT, BSD), which allow use, including commercial use, provided that the notices are kept. This is not universal: the R package `shiny`, for example, is published under the **GPL-3** license in the version installed here (1.10.0), which is more demanding if you **distribute** the software (using GPL software on your own server is not the same thing as delivering it to a client). We draw no legal conclusion: the right reflex is to **list** the licenses, spot the ones that stand out, and have them validated if the context requires it. The **data** and the **model** also have their own terms of use, to be noted in the documentation.

### 7.4.8 Maintenance

An application is never finished: it **ages**. Libraries change (this book is a witness to it: the versions are pinned in `requirements.txt` so that the examples stay reproducible), data drift, users change their habits. Four practices keep it from becoming a burden.

1. **Pin the versions.** We generate the list of exact dependencies from the environment that works.
2. **Test at every change**, with the test of section 7.2.5 built into the automation pipeline (chapter 4, section 4.6).
3. **Monitor the model**, not only the application: an application that runs sometimes displays wrong probabilities (chapter 4, section 4.7).
4. **Name someone responsible.** An application without an owner is the first to stay online, out of date, for years.

```python
names = ["streamlit", "lightgbm", "scikit-learn", "pandas", "numpy"]
print("\n".join(f"{n}=={md.version(n)}" for n in names))
```
<!--output-->
```text
streamlit==1.65.0
lightgbm==4.7.0
scikit-learn==1.9.1
pandas==3.0.6
numpy==2.5.3
```

These five lines are the minimal content of the `requirements.txt` file for the container of section 7.4.5 (`scikit-learn` is there because the class `LGBMClassifier` needs it, although LightGBM does not install it by itself).

### 7.4.9 When to replace the application with an API

A demo application is an **interface for humans**, with the model **embedded** in the same process. This architecture stops being suitable when one of these signs appears.

| Sign | Why the application is no longer enough | What we do |
|---|---|---|
| **Another program** must query the model (the website, the customer relationship software) | an interface is not made to be called by a machine | expose the model through a scoring **API** (chapter 4, section 4.2) |
| **Several interfaces** or several teams use the same model | each application embeds its own copy, and the copies diverge | a single prediction service, several clients |
| The model must be **updated** without touching the screens | the model is tied to the interface's code | separate the **versioned model** from the interface (4.2, 4.6) |
| **Availability**, a guaranteed response time or an audit trail is required | a script rerun at every click offers no such guarantees | a dedicated, monitored service (4.3, 4.7) |

The API does not do away with the application: it **simplifies** it. The application becomes one **client** among others, which sends the values typed in to the API and displays the answer; it no longer needs to know the model, or to train it, or to load it.

```python hide
fig, (a, b) = plt.subplots(1, 2, figsize=(10.2, 3.6))
def box(ax, x, y, w, h, text, fc="#f0efec", ec=None, tc=None):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=ec or style.AXIS, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9, color=tc or INK)
def arrow(ax, x0, y0, x1, y1, c=MUTED):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", color=c, lw=1.4))
for ax in (a, b):
    ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
a.set_title("Demo: the model is inside the application", fontsize=9.5, loc="left")
box(a, 0.3, 3.2, 3.3, 1.0, "User", fc="#e1e0d9")
box(a, 0.3, 0.6, 9.2, 2.0, "", fc="#fcfcfb")
a.text(0.5, 2.3, "Application", fontsize=8.5, color=INK2)
box(a, 0.6, 0.9, 3.5, 1.0, "Interface", fc="#cde2fb")
box(a, 5.6, 0.9, 3.5, 1.0, "Embedded model", fc="#ffd9c8")
arrow(a, 2.0, 3.2, 2.0, 1.95); arrow(a, 4.15, 1.4, 5.55, 1.4)
b.set_title("Real use: a shared prediction service", fontsize=9.5, loc="left")
box(b, 0.2, 3.7, 2.6, 0.9, "Application", fc="#cde2fb")
box(b, 0.2, 2.4, 2.6, 0.9, "Website", fc="#cde2fb")
box(b, 0.2, 1.1, 2.6, 0.9, "CRM software", fc="#cde2fb")
box(b, 4.0, 2.2, 2.2, 1.3, "Scoring\nAPI", fc="#d6f0e6")
box(b, 7.4, 2.2, 2.4, 1.3, "Versioned\nmodel", fc="#ffd9c8")
for y in (4.15, 2.85, 1.55):
    arrow(b, 2.85, y, 3.95, 2.85)
arrow(b, 6.25, 2.85, 7.35, 2.85)
fig.tight_layout()
style.save(fig, "ch07-architecture.png")
```
<!--output-->
```text
figure: ch07-architecture.png
```

![Two architectures (diagram drawn with matplotlib). On the left, the demo: the user talks to an application that contains the model. On the right, real use: several clients (including the application) query a prediction service that loads a versioned model.](figures/ch07-architecture.png)

Moving to the API is therefore not a failure of the demo: it is the sign that it has **succeeded**, to the point that others want to use it. What carries over from one architecture to the other is the groundwork of this chapter: the model separated from the interface, the automated test, the log, the external configuration.

> ✅ **Key takeaways.**
> - A demo is not a product: **configuration** and **secrets** come from outside the code, and a missing secret must produce a clear message, not an error trace.
> - The values typed in are data: not in a shared cache, not in the clear in the logs, permissions checked **on the server side**.
> - We train **outside** the application, load once, and cache what is expensive.
> - **Accessibility** and **licenses** are checked with computations and inventories, not by intuition; a chart's palette is not a text's palette.
> - When another program, another team or an availability requirement appears, **the model leaves the application** and becomes an API (chapter 4).

> 📒 **Practice.** Workbook, chapter 7: applications 7.6 and 7.7, exercises 7.11 to 7.14.
