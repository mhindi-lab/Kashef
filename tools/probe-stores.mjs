// Checks which candidate domains are Shopify stores the sync can read.
// One line per domain. Run by .github/workflows/probe-stores.yml.
import fs from "fs";
const domains = fs.readFileSync("tools/candidates.txt", "utf8").split("\n").map((s) => s.trim()).filter(Boolean);
const get = async (url) => {
  const r = await fetch(url, { signal: AbortSignal.timeout(20000), headers: { "User-Agent": "KashefBot/1.0" } });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
};
const out = [];
for (const d of domains) {
  try {
    const { products } = await get(`https://${d}/products.json?limit=250`);
    const meta = await get(`https://${d}/meta.json`).catch(() => ({}));
    const inStock = products.filter((p) => p.variants?.some((v) => v.available)).length;
    out.push(`OK ${d} | ${meta.name || "?"} | ${meta.country || "?"} ${meta.currency || "?"} | ${meta.published_products_count ?? products.length} products, ${inStock} in stock in first page`);
  } catch (e) {
    out.push(`NO ${d} | ${e.message.slice(0, 60)}`);
  }
}
console.log(out.join("\n"));
fs.writeFileSync("probe-result.txt", out.join("\n") + "\n");
