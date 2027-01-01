"""Real screenshots, with headless Chromium (Playwright), of what we run LOCALLY: an HTML report (for example the Data Docs of Great Expectations), a page served
by a local mini-server, a notebook converted to HTML. Commercial software (Excel, Power Query...) is NOT captured here: we use drawn mock-ups
(`tools_xl.mockup`) or freely licensed images whose source is recorded in `figures/credits.md`.

    from tools_capture import capture
    capture("file:///path/report.html", "figures/ch03-report.png", width=1100, height=700)
    capture("<h1>Title</h1>", "figures/x.png", html=True)

The browsers are installed once with `playwright install chromium` (folder PLAYWRIGHT_BROWSERS_PATH, by default ~/.cache/ms-playwright).
"""
import os


def capture(source, png, width=1100, height=700, html=False, full_page=False, wait_ms=300):
    from playwright.sync_api import sync_playwright
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", os.path.expanduser("~/.cache/ms-playwright"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        if html:
            page.set_content(source)
        else:
            page.goto(source)
        page.wait_for_timeout(wait_ms)
        page.screenshot(path=png, full_page=full_page)
        browser.close()
    return png
