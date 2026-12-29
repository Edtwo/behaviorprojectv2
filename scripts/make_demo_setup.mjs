// Makes web/demo_setup.json: what the setup page learns from the 60 example children, for each choice of flag share.
// It holds age lines, flag lines and common words only, so the web page never has to publish a child's story.
// Run: node scripts/make_demo_setup.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { sentences, setup, words } from "../web/place.js";
const root = new URL("../web/", import.meta.url), d = JSON.parse(readFileSync(new URL("demo_children.json", root)));
const kids = d.map(k => ({ age: k.age, stories: Object.fromEntries(k.texts.map((t, i) => [String(i + 1), sentences(t)])) }));
const out = {}; for (const s of ["0.1", "0.2", "0.35"]) out[s] = setup(kids, { share: +s });
writeFileSync(new URL("demo_setup.json", root), JSON.stringify(out));
// Safety check: every word kept must have been said by at least 5 different children.
let fewest = 99;
for (const p of Object.values(out)) for (const n in p.lists) for (const x of p.lists[n])
  fewest = Math.min(fewest, kids.filter(k => words(k.stories[n]).some(w => [...w].slice(0, 4).join("") === x)).length);
if (fewest < 5) throw Error("a word in the setup came from fewer than 5 children");
console.log("fields:", Object.keys(out["0.2"]).join(", "), "| fewest children behind any word:", fewest);
