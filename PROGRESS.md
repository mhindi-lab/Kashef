# Progress

## To do (top first)
- [x] Escape product and brand text everywhere it is put into HTML, and allow only http(s) links
- [x] Sold-out search: say "sold out" and offer to show those items instead of "no results"
- [ ] Remove duplicate product cards that point to the same item
- [ ] Wrong categories left after the sync (add test cases from real product names)
- [ ] Render results in pages instead of all at once
- [ ] Check phone layout at 375px and fix overflow
- [ ] Keyboard access and visible focus for cards, filters and modals
- [ ] Arabic and Franco search words
- [ ] Reduce page weight (embeddings the page never uses, duplicate catalog)

## Needs owner

## Done
- Sold-out search (2027-01-02): when a search or filter only matches sold-out items, the page says they are sold out and offers a button to show them. A new search or filter change hides them again; sorting keeps them.
  Verify: `python tests/smoke.py` (checks from "sold-out only search" to "a new search hides sold-out items again"). By hand: search for an item you know is sold out, without its brand name, then press "Show … sold-out item".
- Escaping (2027-01-02): product cards, modal, brand cards, filter options, the no-results message and the list-brand thank-you now escape text; non-http(s) links become `#`; the sync escapes `<` in the data it bakes into the page.
  Verify: `python tests/smoke.py` (checks from "store text is not turned into markup" to "sync escapes"). By hand: open `kashef_9.html`, tick a brand and a colour filter, open a product; `&` shows as `&`, not `&amp;`.
