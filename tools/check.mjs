import { problems, assets } from "./lib.mjs";

const found = problems();
if (found.length) {
  console.error(found.join("\n"));
  process.exit(1);
}
console.log(`OK: ${assets().length} pictures listed, no problems.`);
