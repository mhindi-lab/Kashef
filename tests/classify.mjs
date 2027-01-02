// Category rules in sync-products.mjs, checked against real product names.
import fs from "fs";
const src = fs.readFileSync(new URL("../sync-products.mjs", import.meta.url), "utf8");
const consts = src.split("\n").filter((l) => /^const KASHEF_/.test(l)).join("\n");
const fn = src.slice(src.indexOf("function classifyByKeywords"), src.indexOf("// The product's own title wins"));
const classify = new Function(consts + "\n" + fn + "; return classifyByKeywords")();
const cases = {
  "Dune Beige V-neck Gilet": "Men's Fashion",
  "Pearl White Quarter Zip": "Men's Fashion",
  "Autentico Haven Turtleneck": "Men's Fashion",
  "Autentico Aero Set": "Men's Fashion",
  "Grey Basic Sweatpant": "Men's Fashion",
  "Lace Bodysuit -Pink": "Women's Fashion",
  "Suede Fringed Halter -Blue": "Women's Fashion",
  "Lace Tunic -Yellow": "Women's Fashion",
  "Mesh Ader PVC Keychain": "Accessories",
  "Crochet Scrunchie -Yellow x Pink": "Accessories",
  "LOCCO CARD HOLDER - BLUSH PINK": "Accessories",
};
let failed = 0;
for (const [name, want] of Object.entries(cases)) {
  const got = classify(name)?.name;
  if (got !== want) { failed++; console.log(`FAIL ${name}: ${got}, expected ${want}`); }
}
console.log(failed ? `${failed} category checks failed` : "PASS category rules");
process.exit(failed ? 1 : 0);
