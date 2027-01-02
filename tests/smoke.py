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
    page.wait_for_function("window.kashefCatalogReady === true", timeout=30000)
    page.wait_for_timeout(1000)
    check(page.evaluate("new Set(PRODUCTS.filter(p => p.source).map(p => p.brand)).size >= 10"), "catalog loads from data/ for all ten stores")

    def search(q):
        page.evaluate("q => { document.getElementById('heroSearch').value = q; runSearch(); }", q)
        page.wait_for_timeout(1200)
        return page.evaluate("""() => { const g = document.getElementById('productGrid');
          return {n: currentProductList.length, cards: g.children.length, opacity: getComputedStyle(g).opacity}; }""")

    for q in ("hoodie", "shirt", "jeans", "dress"):
        r = search(q)
        check(r["n"] > 0 and r["cards"] > 0 and r["opacity"] == "1", f"'{q}' shows visible results ({r['n']})")
    check(search("zzqqxx")["n"] == 0, "nonsense search returns nothing")
    # a search that only matches sold-out items says so and offers to show them
    page.evaluate("""() => PRODUCTS.push({name:'Qvxjw Kaftan', brand:'Wmbrq', cat:"Women's Fashion", price:'500 EGP',
      link:'https://example.com/q', platform:'website', icon:'dress', c1:'#000', c2:'#000', inStock:false})""")
    r = search("qvxjw")
    text = page.inner_text("#noResults")
    check(r["n"] == 0 and "is sold out" in text and "No products" not in text, "sold-out only search says sold out")
    offer = page.locator("#noResults button")
    if offer.count():
        offer.click()
    check(page.evaluate("currentProductList.map(p => p.name).join()") == "Qvxjw Kaftan", "sold-out items can be shown on request")
    search("zzqqxx")
    check(offer.count() == 0, "no sold-out offer when nothing matches")
    search("qvxjw")
    check(offer.count() == 1, "a new search hides sold-out items again")
    page.evaluate("PRODUCTS.pop()")
    check(page.evaluate("tokenScore('zzqqxx', 'z')") == 0, "one-letter words do not match longer queries")
    check(page.evaluate("LISTING_INBOX.endsWith('.example') === false"), "listing email is not a placeholder")
    # store text is untrusted: it must show as text, never become markup or a script link
    bad = page.evaluate("""() => {
      const evil = `"'><i class=xss></i>`;
      const p = {name:'A &amp; B ' + evil, brand:evil, cat:evil, price:'1 EGP ' + evil, desc:evil, color:evil,
        sizes:[evil], link:'javascript:alert(1)', image:'x' + evil, platform:'website', icon:'dress',
        c1:evil, c2:'#000', inStock:true};
      PRODUCTS.push(p);
      BRANDS.push({name:evil, cat:evil, desc:evil, init:evil, c1:'#000', c2:'#000', link:'javascript:alert(1)'});
      renderBrands(); renderProducts([p]); openProductModal(0); renderFilterBar();
      const out = {
        injected: document.querySelectorAll('i.xss').length,
        scriptLinks: document.querySelectorAll('a[href^="javascript:"]').length,
        entity: document.querySelector('#productGrid .p-name').textContent.startsWith('A & B "'),
      };
      [...document.querySelectorAll('#filterBar input[data-value]')].find(i => i.dataset.value === evil).click();
      out.filterValue = filterState.brands.has(evil);
      filterState.query = evil; applyFilters();
      filterState.query = evil + ' zzqqxx'; applyFilters();
      out.injected += document.querySelectorAll('i.xss').length;
      return out;
    }""")
    check(bad["injected"] == 0, f"store text is not turned into markup ({bad['injected']} injected)")
    check(bad["scriptLinks"] == 0, "only http(s) links are rendered")
    check(bad["entity"], "entities in store text still display as characters")
    check(bad["filterValue"], "filter values with quotes still work")
    sync = (pathlib.Path(__file__).resolve().parent.parent / "sync-products.mjs").read_text(encoding="utf-8")
    page.evaluate('() => { clearAllFilters(); filterState.query = String(); applyFilters(); }')
    check(page.evaluate("""() => { const a={name:'Zz Twin',brand:'Qq',cat:'Bags',price:'1 EGP',color:'Teal',platform:'website',icon:'bag',inStock:true};
      PRODUCTS.push(a,{...a,color:'Red'}); const ok = productCard(a,0).includes('· Teal'); PRODUCTS.length -= 2; return ok; }"""), "same-name colour variants show their colour")
    page.evaluate('() => { clearAllFilters(); filterState.query = String(); applyFilters(); }')
    pg = page.evaluate("""() => { filterState.query=''; applyFilters(); const g=document.getElementById('productGrid');
      const first=g.children.length; showMore(); return {first, second:g.children.length, total:currentProductList.length}; }""")
    check(pg["first"] == 48 and pg["second"] == 96 and pg["total"] > 96, f"results load in pages {pg}")
    page.evaluate('() => { clearAllFilters(); filterState.query = String(); applyFilters(); }')
    search("hoodie")
    page.focus("#productGrid .p-card"); page.keyboard.press("Enter"); page.wait_for_timeout(400)
    opened = page.evaluate("document.activeElement.classList.contains('modal-close')")
    page.keyboard.press("Escape"); page.wait_for_timeout(400)
    check(opened and page.evaluate("document.activeElement.classList.contains('p-card')"), "cards open by keyboard and focus returns")
    page.evaluate('() => { clearAllFilters(); filterState.query = String(); applyFilters(); }')
    for q in ("هودي", "هودي اسود", "تي شيرت", "bantalon iswed", "الجاكيت تحت ١٥٠٠"):
        r = search(q)
        check(r["n"] > 0, f"'{q}' finds products ({r['n']})")
    check(search("ززقق")["n"] == 0, "unknown Arabic word returns nothing")
    page.set_viewport_size({"width": 375, "height": 740}); page.wait_for_timeout(600)
    page.evaluate("() => { filterState.query = String(); clearAllFilters(); togglePanel('brand'); }"); page.wait_for_timeout(600)
    box = page.evaluate("""() => { const r = document.querySelector('.fpill.open .fpill-panel').getBoundingClientRect();
      const b = document.querySelector('.search-btn').getBoundingClientRect();
      return {page: document.documentElement.scrollWidth, left: r.left, right: r.right, top: r.top, bottom: r.bottom, button: b.right}; }""")
    check(box["page"] <= 375 and box["button"] <= 375, f"phone: no sideways scroll and Search button on screen {box}")
    check(box["left"] >= 0 and box["right"] <= 375 and box["top"] >= 0 and box["bottom"] <= 740, "phone: open filter list is on screen")
    page.evaluate("togglePanel('brand')")
    check("emb: emb" not in sync, "sync no longer writes unused embeddings into the catalog")
    check(not errors, f"no JavaScript errors {errors[:3]}")
    browser.close()

sys.exit(1 if failures else 0)
