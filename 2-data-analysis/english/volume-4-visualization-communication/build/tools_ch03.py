"""Helpers of chapter 3 ("Visualization with Python") shared by the book and the workbook: loading, "backstage" figures, real screenshots of
free tools run here (plotly, Dash, Streamlit, Shiny), extraction of the apps written in the book, maps on a fictional plane.

The screenshots (headless Chromium) are expensive: they are redone only if the PNG does not exist or if REGENERATE_SCREENSHOTS=1.
Nothing is downloaded; no commercial software is photographed.
"""
import contextlib
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
FIG = os.path.join(ROOT, "figures")
CHANNELS = ["Shop", "Website", "Social"]
COLORS = {"Shop": S.BLUE, "Website": S.ORANGE, "Social": S.AQUA}


def fmt(x, nd=0):
    return f"{x:,.{nd}f}"


def read(name, **kw):
    return pd.read_csv(os.path.join(DATA, name), **kw)


def sales():
    """one row per order line: amount, date, channel, customer, category, year, month"""
    c = read("orders.csv", parse_dates=["order_date"])
    p = read("products.csv")[["product_id", "category"]]
    x = read("order_lines.csv").merge(c[["order_id", "order_date", "channel", "customer_id"]], on="order_id").merge(p, on="product_id")
    x["year"] = x["order_date"].dt.year
    x["month"] = x["order_date"].dt.to_period("M")
    return x


def days():
    j = read("daily_activity.csv", parse_dates=["date"])
    j["year"], j["month"] = j["date"].dt.year, j["date"].dt.month
    return j


def save(fig, name, dpi=200):
    os.makedirs(FIG, exist_ok=True)
    fig.savefig(os.path.join(FIG, name), dpi=dpi, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("figure:", name)


def revenue_by_channel(x, year=2025):
    return x[x["year"] == year].groupby("channel")["amount"].sum().reindex(CHANNELS)


def figure_sales_by_channel(data, year=2025):
    """the final figure of section 3.1: a function that receives the data and returns the figure (testable)"""
    rev = revenue_by_channel(data, year) / 1000
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    bars = ax.bar(rev.index, rev.values, color=[COLORS[c] for c in rev.index], width=0.62)
    ax.bar_label(bars, labels=[f"${fmt(v)}k" for v in rev.values], padding=3, color=S.INK)
    ax.set(ylim=(0, rev.max() * 1.15), yticks=[])
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    share = rev[["Website", "Shop"]].sum() / rev.sum() * 100
    ax.set_title(f"The Website and the Shop bring in {share:.0f}% of {year} revenue", loc="left", fontweight="bold", color=S.INK)
    return fig


# --------------------------------------------------------------------------------------------- backstage figures
def anatomy():
    """annotated diagram of a matplotlib figure: Figure, Axes, Axis, Artist (drawn with matplotlib)"""
    fig = plt.figure(figsize=(7.2, 4.2))
    fig.patch.set_edgecolor(S.MUTED); fig.patch.set_linewidth(2)
    ax = fig.add_axes([0.11, 0.2, 0.46, 0.62])
    x = np.arange(12)
    ax.plot(x, [10, 11, 13, 14, 15, 14, 12, 11, 15, 17, 22, 28], color=S.BLUE, label="line")
    ax.set(xlabel="x-axis label", ylabel="y-axis label", title="title of the Axes")
    ax.legend(loc="upper left")
    fl = dict(arrowstyle="->", color=S.ORANGE, lw=1.3)
    ax.annotate("Axes: the drawing area,\nits two Axis objects and its title", xy=(0.99, 0.80), xycoords="axes fraction", xytext=(0.62, 0.92), textcoords="figure fraction",
                fontsize=9, color=S.INK, va="top", arrowprops=fl)
    ax.annotate("Artist: everything that is drawn\n(line, legend, text, bar)", xy=(10.5, 25), xycoords="data", xytext=(0.62, 0.70), textcoords="figure fraction",
                fontsize=9, color=S.INK, va="top", arrowprops=fl)
    ax.annotate("Axis: the axis, its ticks\nand its label", xy=(0.99, 0.0), xycoords="axes fraction", xytext=(0.62, 0.48), textcoords="figure fraction",
                fontsize=9, color=S.INK, va="top", arrowprops=fl)
    ax.annotate("Figure: the whole image\n(size, background, saving)", xy=(0.995, 0.02), xycoords="figure fraction", xytext=(0.62, 0.26), textcoords="figure fraction",
                fontsize=9, color=S.INK, va="top", arrowprops=fl)
    return fig


def three_layers():
    """diagram of the three layers: data, aesthetics, geometries (drawn)"""
    fig, ax = plt.subplots(figsize=(7.2, 2.3))
    ax.axis("off"); ax.set_xlim(0, 10.4); ax.set_ylim(0, 3)
    boxes = [("1. The data", "channel  revenue_2025\nShop  561\nWebsite  618\nSocial  146", S.BLUE), ("2. The aesthetics", "x = channel\nheight = revenue_2025\ncolor = channel", S.ORANGE),
             ("3. The geometry", "bars\n(one bar per row)", S.AQUA)]
    for i, (t, body, col) in enumerate(boxes):
        x0 = 0.2 + i * 3.4
        ax.add_patch(FancyBboxPatch((x0, 0.3), 3.0, 2.4, boxstyle="round,pad=0.05", fc="white", ec=col, lw=2))
        ax.text(x0 + 1.5, 2.35, t, ha="center", va="center", fontweight="bold", color=col)
        ax.text(x0 + 1.5, 1.25, body, ha="center", va="center", fontsize=9, color=S.INK)
        if i < 2:
            ax.annotate("", xy=(x0 + 3.35, 1.5), xytext=(x0 + 3.05, 1.5), arrowprops=dict(arrowstyle="->", color=S.MUTED, lw=1.5))
    return fig


def default_bars(x):
    rev = revenue_by_channel(x) / 1000
    fig, ax = plt.subplots()
    ax.bar(rev.index, rev.values)
    return fig


def monthly_series(x):
    m = x.groupby(["month", "channel"])["amount"].sum().unstack()[CHANNELS] / 1000
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    idx = m.index.to_timestamp()
    for c in CHANNELS:
        ax.plot(idx, m[c], color=COLORS[c], lw=2)
        ax.text(idx[-1] + pd.Timedelta(days=12), m[c].iloc[-1], c, color=COLORS[c], va="center", fontweight="bold")
    ax.set_ylabel("$ thousand per month")
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %Y"))
    ax.set_xlim(idx[0], idx[-1] + pd.Timedelta(days=95))
    peak = m.sum(axis=1).idxmax().to_timestamp()
    ax.annotate("December 2025:\nthe three-year high", xy=(peak, m.loc[m.sum(axis=1).idxmax(), "Website"]), xytext=(peak - pd.Timedelta(days=60), 84), ha="right",
                arrowprops=dict(arrowstyle="->", color=S.MUTED), color=S.INK2, fontsize=9)
    ax.set_title("In 2025, the Website overtakes the Shop", loc="left", color=S.INK, fontweight="bold")
    return fig


# --------------------------------------------------------------------------------------------- real screenshots
def must_capture(png):
    return os.environ.get("REGENERATE_SCREENSHOTS") == "1" or not os.path.exists(png)


def _point(page, x, y):
    """(x, y) in pixels; or, if both are at most 1, in fractions of the plotly plotting area (0, 0 = top left)"""
    if 0 <= x <= 1 and 0 <= y <= 1:
        b = page.locator(".nsewdrag").first.bounding_box()
        return b["x"] + x * b["width"], b["y"] + y * b["height"]
    return x, y


def capture_html(html_path, png, width=1000, height=520, hover=None, click=None, drag=None, wait_ms=700):
    """photographs a local HTML page with headless Chromium.
    `hover`: CSS selector (text) or (x, y); `click`: list of CSS selectors or (x, y) pairs;
    `drag`: list of (x1, y1, x2, y2). Coordinates are in pixels, or in fractions of the plotting area if they are at most 1."""
    if not must_capture(png):
        print("existing screenshot:", os.path.basename(png))
        return png
    from playwright.sync_api import sync_playwright
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", os.path.expanduser("~/.cache/ms-playwright"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        page.goto("file://" + html_path)
        page.wait_for_timeout(wait_ms)
        page.add_style_tag(content=".notifier-note {display: none !important}")      # hides the "double-click to zoom back out" tip that covers the legend
        for target in (click or []):
            if isinstance(target, str):
                page.locator(target).first.click(force=True)
            else:
                page.mouse.click(*_point(page, *target))
            page.wait_for_timeout(700)
        for x1, y1, x2, y2 in (drag or []):
            a, b = _point(page, x1, y1), _point(page, x2, y2)
            page.mouse.move(*a); page.mouse.down(); page.mouse.move(*b, steps=8); page.mouse.up()
            page.wait_for_timeout(500)
        if hover:
            if isinstance(hover, str):
                page.locator(hover).first.hover(force=True)
            else:
                page.mouse.move(*_point(page, *hover))
            page.wait_for_timeout(400)
        page.screenshot(path=png)
        browser.close()
    print("screenshot:", os.path.basename(png))
    return png


def capture_url(url, png, width=1100, height=700, wait_for_text=None, wait_ms=1500, interactions=None):
    """photographs a running local app; `wait_for_text`: text that must appear before the shot; `interactions`: function(page)"""
    if not must_capture(png):
        print("existing screenshot:", os.path.basename(png))
        return png
    from playwright.sync_api import sync_playwright
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", os.path.expanduser("~/.cache/ms-playwright"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        page.goto(url)
        if wait_for_text:
            page.get_by_text(wait_for_text).first.wait_for(timeout=30000)
        page.wait_for_timeout(wait_ms)
        if interactions:
            interactions(page)
            page.wait_for_timeout(wait_ms)
        page.screenshot(path=png)
        browser.close()
    print("screenshot:", os.path.basename(png))
    return png


def free_port():
    with contextlib.closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def server(command, port, env=None, timeout=60):
    """starts an app in a local subprocess, waits for the port to open, then stops it cleanly (no orphan process)"""
    proc = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, **(env or {})}, start_new_session=True)
    try:
        start = time.time()
        while time.time() - start < timeout:
            with contextlib.closing(socket.socket()) as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            if proc.poll() is not None:
                raise RuntimeError("the app stopped at startup")
            time.sleep(0.5)
        else:
            raise RuntimeError("timed out")
        yield proc
    finally:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, 15)
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(proc.pid, 9)


# --------------------------------------------------------------------------------------------- apps written in the book
def extract_apps(md, folder):
    """reads the book's Markdown file, gathers the `noexec` blocks whose first line is "# app_xxx.ext (k/n)" and writes the files into `folder`.
    The code shown to the reader is therefore exactly the code that is tested."""
    text = open(md, encoding="utf-8").read()
    parts = {}
    for m in re.finditer(r"```(?:python|r) noexec\n(# app_[a-z_]+\.(?:py|R)) ?(?:\((\d+)/(\d+)\))?\n(.*?)```", text, flags=re.S):
        name = m.group(1)[2:]
        parts.setdefault(name, []).append((int(m.group(2) or 1), m.group(4)))
    os.makedirs(folder, exist_ok=True)
    for name, pieces in parts.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write("".join(body for _, body in sorted(pieces)))
    return sorted(parts)


def photograph_app(command, png, text, env=None, width=1100, height=760, interactions=None):
    """starts the app (`{port}` is replaced with a free port), photographs it once `text` is displayed, stops it; does nothing if the PNG already exists"""
    if not must_capture(png):
        print("existing screenshot:", os.path.basename(png))
        return png
    port = free_port()
    cmd = [c.replace("{port}", str(port)) for c in command]
    env = {k: v.replace("{port}", str(port)) for k, v in (env or {}).items()}
    with server(cmd, port, env):
        capture_url(f"http://127.0.0.1:{port}", png, width=width, height=height, wait_for_text=text, interactions=interactions)
    return png


def apps_folder():
    """fixed folder (under TMPDIR) where the apps extracted from the book are written; R can read it too"""
    d = os.path.join(os.environ.get("TMPDIR", tempfile.gettempdir()), "ch03-apps")
    os.makedirs(d, exist_ok=True)
    return d


def delete_folder(path):
    """deletes a temporary folder under TMPDIR, only if it carries this chapter's prefix"""
    path = os.path.abspath(path)
    if os.path.basename(path).startswith("ch03-") and os.path.isdir(path):
        shutil.rmtree(path, ignore_errors=True)


def temp_folder():
    return tempfile.mkdtemp(prefix="ch03-", dir=os.environ.get("TMPDIR"))


# --------------------------------------------------------------------------------------------- maps on a fictional plane
def city_sales(x, year=2025):
    cl = read("customers.csv")[["customer_id", "city"]]
    v = read("cities.csv").set_index("city")
    rev = x[x["year"] == year].merge(cl, on="customer_id").groupby("city")["amount"].sum().rename("revenue")
    d = v.join(rev)
    d["per_inhabitant"] = d["revenue"] / d["population"]
    return d


def voronoi_polygons(pts, bounds=(-10, 130, -10, 100)):
    """bounded Voronoi polygons (half-plane method) for points of a fictional plane: returns a list of (n, 2) arrays"""
    x0, x1, y0, y1 = bounds
    polys = []
    for i, p in enumerate(pts):
        poly = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)
        for j, q in enumerate(pts):
            if i == j:
                continue
            n = q - p
            c = (q @ q - p @ p) / 2
            new = []
            for k in range(len(poly)):
                a, b = poly[k], poly[(k + 1) % len(poly)]
                da, db = a @ n - c, b @ n - c
                if da <= 0:
                    new.append(a)
                if da * db < 0:
                    t = da / (da - db)
                    new.append(a + t * (b - a))
            poly = np.array(new)
            if len(poly) == 0:
                break
        polys.append(poly)
    return polys
