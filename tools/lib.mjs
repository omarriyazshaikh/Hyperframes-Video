import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

export const root = path.resolve(import.meta.dirname, "..");
export const read = (p) => JSON.parse(fs.readFileSync(path.join(root, p), "utf8"));
const hash = (p) => crypto.createHash("sha256").update(fs.readFileSync(path.join(root, p))).digest("hex");

export function assets() {
  const files = [];
  for (const c of Object.values(read("characters/characters.json")))
    for (const f of Object.values(c.poses)) files.push("characters/" + f);
  for (const c of Object.values(read("characters/characters.json")))
    for (const f of c.lockedFiles ?? []) files.push("characters/" + f);
  for (const e of Object.values(read("environments/environments.json")))
    files.push("environments/" + e.image);
  return [...new Set(files)];
}

export function hashes() {
  return Object.fromEntries(assets().filter((f) => fs.existsSync(path.join(root, f))).map((f) => [f, hash(f)]));
}

export function problems() {
  const out = assets().filter((f) => !fs.existsSync(path.join(root, f))).map((f) => "Missing file: " + f);
  if (!fs.existsSync(path.join(root, "continuity/lock.json"))) return out;
  const now = hashes();
  for (const [f, h] of Object.entries(read("continuity/lock.json")))
    if (now[f] !== h) out.push("Locked file changed or removed: " + f);
  return out;
}
