import fs from "node:fs";
import path from "node:path";
import { root, assets, hashes } from "./lib.mjs";

const file = path.join(root, "continuity/lock.json");
const old = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : {};
const now = hashes();
const changed = Object.keys(old).filter((f) => old[f] !== now[f]);

if (!assets().length) {
  console.error("Nothing to lock yet. Add pictures first.");
  process.exit(1);
}
if (changed.length && !process.argv.includes("--approve-changes")) {
  console.error("These locked pictures changed:\n" + changed.join("\n"));
  console.error("Only if you meant it, run again with --approve-changes");
  process.exit(1);
}
fs.writeFileSync(file, JSON.stringify(now, null, 2) + "\n");
console.log(`Locked ${Object.keys(now).length} pictures.`);
