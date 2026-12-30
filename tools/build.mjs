import fs from "node:fs";
import path from "node:path";
import { root, read, problems } from "./lib.mjs";

const ep = process.argv[2];
const stop = (msg) => { console.error(msg); process.exit(1); };
if (!/^episode-0[1-6]$/.test(ep ?? "")) stop("Use: node tools/build.mjs episode-01");
if (problems().length) stop(problems().join("\n"));

const scene = read(`episodes/${ep}/scene.json`);
const chars = read("characters/characters.json");
const places = read("environments/environments.json");
if (!scene.shots.length) stop(`${ep} has no shots yet.`);

const out = path.join(root, "build", ep);
fs.rmSync(out, { recursive: true, force: true });
const copy = (from) => {
  const to = path.join(out, "assets", from);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.copyFileSync(path.join(root, from), to);
  return "assets/" + from;
};
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

let start = 0;
const fades = [];
const html = scene.shots.map((shot, i) => {
  const place = places[shot.background] ?? stop(`Shot ${i + 1}: unknown background "${shot.background}"`);
  if (!(shot.duration > 0)) stop(`Shot ${i + 1}: duration must be above 0`);
  const people = (shot.characters ?? []).map((p) => {
    const c = chars[p.id] ?? stop(`Shot ${i + 1}: unknown character "${p.id}"`);
    const pose = c.poses[p.pose] ?? stop(`Shot ${i + 1}: ${p.id} has no pose "${p.pose}"`);
    return `<img class="who" src="${copy("characters/" + pose)}" style="left:${Number(p.x)}%;height:${c.heightPercent}%">`;
  });
  const line = shot.line
    ? `<p class="line">${esc(chars[shot.line.speaker]?.name ?? shot.line.speaker)}: ${esc(shot.line.text)}</p>`
    : "";
  const div = `<div id="shot${i + 1}" class="clip shot" data-start="${start}" data-duration="${shot.duration}" data-track-index="0">
<img class="bg" src="${copy("environments/" + place.image)}">
${people.join("\n")}
${line}
</div>`;
  fades.push(`tl.fromTo("#shot${i + 1}", { opacity: 0 }, { opacity: 1, duration: 0.3 }, ${start});`);
  start += shot.duration;
  return div;
});

const page = fs.readFileSync(path.join(root, "tools/template.html"), "utf8")
  .replaceAll("{{DURATION}}", () => start)
  .replace("{{SHOTS}}", () => html.join("\n"))
  .replace("{{ANIMATION}}", () => fades.join("\n"));
fs.writeFileSync(path.join(out, "index.html"), page);
console.log(`Built build/${ep} (${start} seconds). Preview: npx hyperframes@0.10.82 preview build/${ep}`);
