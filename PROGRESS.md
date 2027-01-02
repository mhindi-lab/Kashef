# Progress

## To do (top first)
- [ ] Inspect for the next real bug and add it here

## Needs owner
- Review `dev`, then open a pull request to `main` to publish. Category and page-weight fixes reach the catalog at the first sync after that.
- Decide whether non-fashion items (Be-Indie snacks) belong on Kashef; some still get odd categories.
- Mzaco "W27 Round Striped" and similar names do not say what the item is; check them and say which category.
- Before publishing: main's sync keeps editing the old page layout, so merge main into dev, rebuild data/ and resolve the conflict first.

## Done
- Sold-out search (2027-01-02): when a search or filter only matches sold-out items, the page says they are sold out and offers a button to show them. A new search or filter change hides them again; sorting keeps them.
  Verify: `python tests/smoke.py` (checks from "sold-out only search" to "a new search hides sold-out items again"). By hand: search for an item you know is sold out, without its brand name, then press "Show … sold-out item".
- Escaping (2027-01-02): product cards, modal, brand cards, filter options, the no-results message and the list-brand thank-you now escape text; non-http(s) links become `#`; the sync escapes `<` in the data it bakes into the page.
  Verify: `python tests/smoke.py` (checks from "store text is not turned into markup" to "sync escapes"). By hand: open `kashef_9.html`, tick a brand and a colour filter, open a product; `&` shows as `&`, not `&amp;`.
- Same-name products (2027-01-02): they are colour variants with different links, so the colour is now shown instead of removing any.
- Results load 48 at a time with a "Show more" button.
- Keyboard: cards open with Enter or Space, focus is visible and returns after the product window closes.
- Arabic and Franco search words, including "تحت 1500".
- Phone (375px): Search button and filter lists stay on screen.
- Sync no longer writes unused embeddings (about half of the catalog size).
- More category rules, checked by `node tests/classify.mjs`.
- Catalog split (owner approved 2027-01-02): products moved out of the page into data/, one file per brand.
- Added 15 brands (25 in total) and synced them on dev. Fixed one-letter words in product names matching unrelated searches.
