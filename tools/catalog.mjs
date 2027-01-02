// The product catalog lives in data/: one script per brand, plus data/index.js
// listing them. Plain scripts (not fetch) so the page also works opened from disk.
import { readFile, writeFile, mkdir, readdir, unlink } from "fs/promises";

const DIR = "data";
const PREFIX = "kashefAdd(";
const SUFFIX = ");\n";

const slug = (brand) => brand.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "brand";

export async function writeCatalog(products) {
  await mkdir(DIR, { recursive: true });
  const byFile = new Map();
  for (const { emb, ...p } of products) {
    const file = `${slug(p.brand)}.js`;
    if (!byFile.has(file)) byFile.set(file, []);
    byFile.get(file).push(p);
  }
  for (const [file, list] of byFile) {
    await writeFile(`${DIR}/${file}`, `${PREFIX}[\n${list.map((p) => JSON.stringify(p)).join(",\n")}\n]${SUFFIX}`);
  }
  await writeFile(`${DIR}/index.js`, `window.KASHEF_FILES = ${JSON.stringify([...byFile.keys()])};\n`);
  for (const file of await readdir(DIR)) {
    if (file !== "index.js" && file.endsWith(".js") && !byFile.has(file)) await unlink(`${DIR}/${file}`);
  }
}

export async function readCatalog() {
  try {
    const out = [];
    for (const file of await readdir(DIR)) {
      if (file === "index.js" || !file.endsWith(".js")) continue;
      const text = await readFile(`${DIR}/${file}`, "utf8");
      out.push(...JSON.parse(text.slice(PREFIX.length, -SUFFIX.length)));
    }
    return out;
  } catch {
    return [];
  }
}
