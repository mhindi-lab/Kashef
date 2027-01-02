"""Offline smoke test for kashef_9.html. Run: python tests/smoke.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright

page_url = (pathlib.Path(__file__).resolve().parent.parent / "kashef_9.html").as_uri()
failures = []

def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1137, "height": 731})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
    page.goto(page_url)
    page.wait_for_timeout(1500)

    def search(q):
        page.evaluate("q => { document.getElementById('heroSearch').value = q; runSearch(); }", q)
        page.wait_for_timeout(1200)
        return page.evaluate("""() => { const g = document.getElementById('productGrid');
          return {n: currentProductList.length, cards: g.children.length, opacity: getComputedStyle(g).opacity}; }""")

    for q in ("hoodie", "shirt", "jeans", "dress"):
        r = search(q)
        check(r["n"] > 0 and r["cards"] > 0 and r["opacity"] == "1", f"'{q}' shows visible results ({r['n']})")
    check(search("zzqqxx")["n"] == 0, "nonsense search returns nothing")
    check(page.evaluate("LISTING_INBOX.endsWith('.example') === false"), "listing email is not a placeholder")
    check(not errors, f"no JavaScript errors {errors[:3]}")
    browser.close()

sys.exit(1 if failures else 0)
