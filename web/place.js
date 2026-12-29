// The version chosen by the locked rule (docs/PLAN_STORY_SCREEN.md) uses sentence length and word variety. The common-word
// list is still in the code but off: it helped on American children and hurt on Dutch ones.
// The self-setup story screen, same sums as src/story_screen.py (tests/test_web_place.js checks they agree).
// A child is {age: months, stories: {name: [[word, ...], ...]}}. A "place" is what setup() learns; it holds
// word lists, straight lines and the group's youngest and oldest age, never a child's story or name.
export const MIN_WORDS = 30, KEY = 4, ITEMS = 20, FOLDS = 10;
const FILL = new Set("uh um uhm ehm eh hm mm mhm uhu".split(" "));
const chars = w => [...w];

export function sentences(text) {           // typed or transcribed speech in any alphabet, one sentence per line
  return text.split(/\n+/).map(s => (s.toLowerCase().normalize("NFC").match(/[\p{L}\p{M}][\p{L}\p{M}'’-]*/gu) || [])
    .map(w => w.replace(/’/g, "'").replace(/^['-]+|['-]+$/g, "")).filter(w => w && !FILL.has(w))).filter(s => s.length);
}
export const words = st => (st || []).flat();
const keys = st => new Set(words(st).filter(w => chars(w).length >= KEY).map(w => chars(w).slice(0, KEY).join("")));
const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
function quantile(a, q) { const s = [...a].sort((x, y) => x - y), i = q * (s.length - 1), l = Math.floor(i); return s[l] + (i - l) * ((s[l + 1] ?? s[l]) - s[l]); }

function measure(st, list) {
  const w = words(st); if (w.length < MIN_WORDS) return null;
  const ks = keys(st); let v = 0;
  for (let i = 0; i + MIN_WORDS <= w.length; i++) v += new Set(w.slice(i, i + MIN_WORDS)).size / MIN_WORDS;
  return { sentence: w.length / st.length, variety: v / (w.length - MIN_WORDS + 1), checklist: list.filter(x => ks.has(x)).length };
}
function learn(kids, use) {
  const lists = {}, norm = {}, shown = {};
  for (const n of [...new Set(kids.flatMap(k => Object.keys(k.stories)))].sort()) {
    const told = kids.filter(k => words(k.stories[n]).length >= MIN_WORDS), c = {};
    for (const k of told) for (const x of keys(k.stories[n])) c[x] = (c[x] || 0) + 1;
    lists[n] = Object.keys(c).sort((a, b) => c[b] - c[a] || (a < b ? -1 : 1)).slice(0, ITEMS);
    const full = {};                        // the commonest whole word behind each word-start, for display only
    for (const k of told) for (const w of new Set(words(k.stories[n]))) { const x = chars(w).slice(0, KEY).join(""); (full[x] ||= {})[w] = (full[x][w] || 0) + 1; }
    shown[n] = lists[n].map(x => Object.keys(full[x]).sort((a, b) => full[x][b] - full[x][a] || (a < b ? -1 : 1))[0]);
    if (told.length < 10) continue;
    const a = told.map(k => k.age), am = mean(a), ss = a.reduce((s, x) => s + (x - am) ** 2, 0), m = told.map(k => measure(k.stories[n], lists[n]));
    if (ss < 1e-9) continue;
    norm[n] = {};
    for (const u of use) {
      const y = m.map(x => x[u]), ym = mean(y), b = a.reduce((s, x, i) => s + (x - am) * (y[i] - ym), 0) / ss, i0 = ym - b * am;
      const sd = Math.sqrt(y.reduce((s, v, i) => s + (v - b * a[i] - i0) ** 2, 0) / (y.length - 2));
      if (sd > 1e-9) norm[n][u] = [b, i0, sd];
    }
  }
  return { lists, norm, shown };
}
export function score(kid, p) {
  const z = {};
  for (const n in kid.stories) {
    if (!p.norm[n]) continue;
    const m = measure(kid.stories[n], p.lists[n]); if (!m) continue;
    for (const u in p.norm[n]) { const [b, c, sd] = p.norm[n][u]; (z[u] ||= []).push((m[u] - b * kid.age - c) / sd); }
  }
  const parts = Object.fromEntries(Object.entries(z).map(([u, v]) => [u, mean(v)])), all = Object.values(parts);
  return all.length ? { score: mean(all), parts } : null;
}
const told = kid => Object.keys(kid.stories).filter(n => words(kid.stories[n]).length >= MIN_WORDS).sort();
const subsets = names => names.reduce((a, n) => a.concat(a.map(x => [...x, n])), [[]]).slice(1);
// share = the part of typical local children sent for a closer look. There is one flag line for every set of stories, so
// a child who told one story is held to one-story scores. Setup children are scored by a setup that left them out.
export function setup(kids, { share = 0.2, use = ["sentence", "variety"] } = {}) {
  const held = {};
  for (let f = 0; f < FOLDS; f++) {
    const p = learn(kids.filter((_, i) => i % FOLDS !== f), use);
    kids.forEach((k, i) => { if (i % FOLDS === f) for (const c of subsets(told(k))) {
      const s = c.every(n => p.norm[n]) && score({ ...k, stories: Object.fromEntries(c.map(n => [n, k.stories[n]])) }, p); if (s) (held[c.join("+")] ||= []).push(s.score);
    } });
  }
  const ages = kids.map(k => k.age), line = Object.fromEntries(Object.entries(held).filter(([, v]) => v.length >= 10).map(([c, v]) => [c, quantile(v, share)]));
  return { ...learn(kids, use), line, share, n: kids.length, ages: [Math.min(...ages), Math.max(...ages)] };
}
// true = below the flag line, false = not, null = this set of stories has no line yet.
export function flagged(kid, p) { const l = p.line[told(kid).join("+")], s = score(kid, p); return s && l !== undefined ? s.score < l : null; }
