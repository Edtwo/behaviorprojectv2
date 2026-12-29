// Do the web page and the Python tool give the same answer? Run: node tests/test_web_place.js
const { execFileSync } = require("child_process"), fs = require("fs"), os = require("os"), path = require("path"), assert = require("assert");
(async () => {
  const root = path.join(__dirname, ".."), dir = fs.mkdtempSync(path.join(os.tmpdir(), "fw-")), f = path.join(dir, "k.json");
  execFileSync(path.join(root, ".venv/bin/python"), [path.join(__dirname, "web_parity.py"), f]);
  const d = JSON.parse(fs.readFileSync(f)); fs.rmSync(dir, { recursive: true });
  fs.writeFileSync(path.join(os.tmpdir(), "fw_place.mjs"), fs.readFileSync(path.join(root, "web/place.js")));
  const P = await import(path.join(os.tmpdir(), "fw_place.mjs")), p = P.setup(d.kids.slice(0, 60), { use: ["sentence", "variety", "checklist"] });
  assert.deepStrictEqual(p.lists, d.lists);
  const gap = Math.max(...d.kids.map((k, i) => Math.abs(P.score(k, p).score - d.scores[i])));
  assert(gap < 1e-9, "scores differ by " + gap);
  assert.deepStrictEqual(Object.keys(p.line).sort(), Object.keys(d.line).sort());
  for (const c in d.line) assert(Math.abs(p.line[c] - d.line[c]) < 1e-9, "flag line differs for " + c);
  assert.deepStrictEqual(d.kids.map(k => P.flagged(k, p)), d.flags);
  assert.deepStrictEqual(P.sentences("Мальчик, пошёл!\nel niño's dog"), [["мальчик", "пошёл"], ["el", "niño's", "dog"]]);
  assert(!JSON.stringify(p).includes("stories"));
  console.log("web page and Python agree on", d.kids.length, "children (largest gap", gap.toExponential(1) + ")");
})().catch(e => { console.error(e); process.exit(1); });
