// The setup page. All the maths is in place.js; nothing is sent anywhere.
import { flagged, sentences, setup, score, words, MIN_WORDS } from "./place.js";
import { loadASR, onSpeech, recordButton, transcribe } from "./speech.js";
const $ = id => document.getElementById(id), NEED = 60, FEWEST = 40, KIND = "firstwords-setup-2";
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const NAMES = { sentence: "words per sentence", variety: "different words used", checklist: "story words used" };
let kids = [], place = null, stories = 3, demo = null;   // demo: the ready-made example setup, one per flag share
const count = () => +$("count").value, ids = n => Array.from({ length: n }, (_, i) => String(i + 1)), title = i => $("name" + i).value.trim() || "Story " + i;

// One name per story, and one box per story in each card. Each box can be typed in or recorded into.
$("names").innerHTML = `<div class="names">${ids(3).map(i => `<div data-story="${i}"><label for="name${i}">Name of story ${i}</label><input id="name${i}" type="text" autocomplete="off" placeholder="${["the lost frog", "the balloon", "the picnic"][i - 1]}"></div>`).join("")}</div>`;
for (const c of ["k", "c"]) $(c + "box").innerHTML = ids(3).map(i => `<div class="story" data-story="${i}"><div class="row"><label for="${c}text${i}">Story ${i}</label><button class="btn alt" id="${c}rec${i}" aria-label="Record story ${i}">Record</button></div>
  <textarea id="${c}text${i}"></textarea><div class="hint" id="${c}msg${i}" role="status"></div></div>`).join("");
function boxes() {
  document.querySelectorAll("[data-story]").forEach(d => d.classList.toggle("hidden", +d.dataset.story > count()));
  for (const c of ["k", "c"]) for (const i of ids(3)) document.querySelector(`label[for=${c}text${i}]`).textContent = title(i);
}
const told = c => Object.fromEntries(ids(count()).map(i => [i, sentences($(c + "text" + i).value)]).filter(([, s]) => words(s).length));
const short = st => Object.keys(st).filter(i => words(st[i]).length < MIN_WORDS).map(i => `${title(i)} has ${words(st[i]).length} words and needs at least ${MIN_WORDS}.`).join(" ");
boxes();
const age = (y, m) => +$(y).value * 12 + +$(m).value;
const say = t => { $("tally").textContent = t; };

function refresh(msg) {
  $("fill").style.width = Math.min(100, 100 * kids.length / NEED) + "%";
  if (kids.length >= FEWEST) {
    place = { ...setup(kids, { share: +$("share").value }), name: $("place").value, stories: ids(count()).map(title), lang: $("lang").value };
  } else place = null;
  say((msg ? msg + " " : "") + `${kids.length} of ${NEED} children added.` + (kids.length < FEWEST ? ` The setup appears at ${FEWEST}.` : kids.length < NEED ? " It works now, and gets steadier with more children." : ""));
  show();
}
const measures = () => Object.keys(Object.values(place.norm)[0] || {});
const line = u => [0, 1, 2].map(j => { const v = Object.values(place.norm).map(n => n[u][j]); return v.reduce((x, y) => x + y, 0) / v.length; });   // for the drawing only: the average over the stories
function chart(u, dot) {
  const [b, c, sd] = line(u), [a0, a1] = place.ages, W = 340, H = 190, x = a => 44 + (a - a0) / Math.max(1, a1 - a0) * (W - 60);
  const at = a => b * a + c, lo = Math.min(at(a0), at(a1)) - 2.6 * sd, hi = Math.max(at(a0), at(a1)) + 2.6 * sd, y = v => H - 34 - (Math.min(Math.max(v, lo), hi) - lo) / (hi - lo) * (H - 50);
  let s = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${NAMES[u]} by age"><polygon points="${x(a0)},${y(at(a0) + sd)} ${x(a1)},${y(at(a1) + sd)} ${x(a1)},${y(at(a1) - sd)} ${x(a0)},${y(at(a0) - sd)}" fill="#ddd"/><line x1="${x(a0)}" y1="${y(at(a0))}" x2="${x(a1)}" y2="${y(at(a1))}" stroke="#222" stroke-width="2"/>`;
  if (dot) s += `<circle cx="${x(Math.min(Math.max(dot.age, a0), a1))}" cy="${y(at(dot.age) + dot.z * sd)}" r="7" fill="#D55E00" stroke="#fff" stroke-width="2"/>`;
  for (const a of [a0, a1]) s += `<text x="${x(a)}" y="${H - 14}" font-size="12" text-anchor="middle">${(a / 12).toFixed(1)}</text>`;
  for (const v of [lo + .15 * (hi - lo), (lo + hi) / 2, hi - .15 * (hi - lo)]) s += `<text x="36" y="${y(v) + 4}" font-size="12" text-anchor="end">${u === "variety" ? Math.round(v * 100) + "%" : v.toFixed(1)}</text>`;
  return s + `<text x="${W / 2}" y="${H - 14}" font-size="12" text-anchor="middle">age (years)</text><text x="4" y="12" font-size="12" font-weight="700">${NAMES[u]}</text></svg>`;
}
function show() {
  $("screenCard").classList.toggle("hidden", !place); $("save").disabled = !place;
  if (!place) { $("learned").innerHTML = ""; return; }
  const pct = Math.round(place.share * 100);
  $("learned").innerHTML = `<div class="card"><div class="label">3. What the screen learned${place.name ? " about " + esc(place.name) : ""}</div><div class="pad">
    <div class="grid">${measures().map(u => `<div style="background:#fff;border-radius:6px;padding:6px">${chart(u)}</div>`).join("")}</div>
    <div class="sub">Black line: typical for each age. Gray band: where most typical children fall.${place.share === 0.2 ? ` Aims to flag about ${pct} in 100 typical children. In tests on Canadian and American children, 9 in 10 groups of 60 landed between about 11 and 33 in 100.` : ` Aims to flag about ${pct} in 100 typical children, but a group this small can miss that mark by a lot.`}</div></div></div>`;
}
// Record instead of typing: the words land in the box so a person can fix them before they count.
for (const c of ["k", "c"]) for (const i of ids(3)) {
  const b = $(c + "rec" + i), tell = m => { $(c + "msg" + i).textContent = m; };
  recordButton(b, "Record", async f => {
    b.disabled = true; onSpeech(tell, tell);
    try {
      const u = await transcribe(f); if (!u.length) throw Error("No speech was heard. Move closer to the microphone and try again.");
      $(c + "text" + i).value = u.join("\n"); tell("Listen and fix any wrong words, and put each sentence on its own line, before you go on.");
    } catch (e) { tell(e.message || String(e)); }
    b.disabled = false;
  });
  const start = b.onclick;
  b.onclick = () => { if ($("lang").value !== "en") return tell("Recording works in English only. Type the story instead."); onSpeech(tell, tell); loadASR().catch(() => {}); return start(); };
}
$("add").onclick = () => {
  const st = told("k"), bad = short(st), missing = ids(count()).filter(i => !st[i]).map(title), so = ` ${kids.length} of ${NEED} children added.`;
  if (missing.length) return say(`Still needed: ${missing.join(", ")}. Setup children tell every story.` + so);
  if (bad) return say(bad + so);
  demo = null; kids.push({ age: age("ky", "km"), stories: st }); ids(3).forEach(i => { $("ktext" + i).value = ""; $("kmsg" + i).textContent = ""; }); refresh("Added.");
};
$("undo").onclick = () => { if (kids.pop()) refresh("Removed."); };
$("demo").onclick = async () => {
  if (kids.length && !confirm("Replace the children you added with the example setup?")) return;
  let d; try { const r = await fetch("demo_setup.json"); if (!r.ok) throw 0; d = await r.json(); } catch { return say("The example did not load. Check the connection and try again."); }
  demo = d; kids = []; $("count").value = "3"; stories = 3; $("out").innerHTML = "";
  $("place").value ||= "Example town"; ids(3).forEach(i => { $("name" + i).value ||= "ENNI story A" + i; }); redo();
  $("fill").style.width = "100%"; say("Example loaded: what the screen learned from 60 typical Canadian children. Adding a child starts your own setup.");
};
const named = p => ({ ...p, name: $("place").value, stories: ids(count()).map(title), lang: $("lang").value });
const redo = () => { boxes(); if (kids.length) refresh(); else if (place || demo) { place = named(demo ? demo[$("share").value] : place); show(); } };
["place", "lang", "share", "name1", "name2", "name3"].forEach(i => { $(i).onchange = redo; });
$("count").onchange = () => {
  if ((kids.length || place) && !confirm("Changing the number of stories starts the setup again. Go on?")) { $("count").value = String(stories); return; }
  stories = count(); kids = []; place = demo = null; boxes(); $("out").innerHTML = ""; refresh();
};
$("check").onclick = () => {
  const st = told("c"), kid = { age: age("cy", "cm"), stories: st }, a = kid.age, bad = short(st), tell = h => { $("out").innerHTML = h; };
  if (!Object.keys(st).length || bad) return tell(`<span class="flag na">Not enough speech</span><div class="sub">${esc(bad) || `Each story needs at least ${MIN_WORDS} words.`} Ask the child to tell more. If the child can't or won't tell a story, that alone does not mean a disorder, but it is a reason to follow up.</div>`);
  if (a < place.ages[0] - 3 || a > place.ages[1] + 3) return tell(`<span class="flag na">Age not covered</span><div class="sub">This place was set up with children aged ${(place.ages[0] / 12).toFixed(1)} to ${(place.ages[1] / 12).toFixed(1)}.</div>`);
  const r = score(kid, place), low = flagged(kid, place), few = Object.keys(st).length < place.stories.length;
  if (!r || low === null) return tell(`<span class="flag na">Not scored</span><div class="sub">This setup has no flag line for that set of stories. Ask the child to tell all of them.</div>`);
  const head = place.lang !== "en" ? `<span class="flag na">Growth chart only</span><div class="sub">This screen failed its test in Russian, and our Dutch results fell short too, so outside English it shows where the child falls but gives no flag.</div>`
    : low ? `<span class="flag elev">Worth a closer look</span><div class="sub">This does not mean the child has a disorder. About ${Math.round(place.share * 100)} in 100 typical children here get this result too${place.share === 0.2 ? ", and in our tests only about 1 in 5 flags would be a child with a disorder" : ""}. Ask a speech-language pathologist or the school about a full language evaluation.</div>`
    : `<span class="flag ok">No flag from these stories</span><div class="sub">This does not rule out a language disorder, because the screen misses some children. If you are worried, ask anyway.</div>`;
  const note = few ? `<div class="sub"><b>Only ${Object.keys(st).length} of ${place.stories.length} stories.</b> Fewer stories miss more children, so finish the rest before you trust "no flag".</div>` : "";
  tell(head + note + `<div class="grid" style="margin-top:12px">${Object.keys(r.parts).map(u => `<div style="background:#fff;border-radius:6px;padding:6px">${chart(u, { age: a, z: r.parts[u] })}</div>`).join("")}</div>`);
};
$("save").onclick = () => {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify({ kind: KIND, ...place })], { type: "application/json" }));
  a.download = "firstwords-setup.json"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
$("open").onclick = () => $("file").click();
$("file").onchange = async e => {
  const f = e.target.files[0]; e.target.value = ""; if (!f) return;
  try {
    const p = JSON.parse(await f.text()), num = Number.isFinite, N = Object.keys(p.norm || {}); if (p.kind !== KIND || !N.length || N.some(n => !Array.isArray(p.lists?.[n]) || !/^[123]$/.test(n))) throw 0;
    if (!N.every(n => Object.keys(NAMES).filter(u => p.norm[n][u]).length === Object.keys(p.norm[n]).length && Object.values(p.norm[n]).every(v => v.length === 3 && v.every(num)))) throw 0;
    if (!Object.values(p.line).every(num) || !p.ages.every(num) || !num(p.share) || p.stories.length !== N.length) throw 0;
    kids = []; demo = null; place = p; $("count").value = String(N.length); stories = N.length; p.stories.forEach((t, i) => { $("name" + (i + 1)).value = String(t); });
    $("place").value = p.name || ""; $("lang").value = p.lang === "en" ? "en" : "other"; $("share").value = p.share; $("fill").style.width = 0; boxes(); $("out").innerHTML = "";
    say("Setup opened. You can check a child now."); show();
  } catch { say("That file is not a FirstWords setup."); }
};
