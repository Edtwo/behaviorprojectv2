// The setup page. All the maths is in place.js; nothing is sent anywhere.
import { sentences, setup, score, words, MIN_WORDS } from "./place.js";
import { loadASR, onSpeech, recordButton, transcribe } from "./speech.js";
const $ = id => document.getElementById(id), NEED = 60, FEWEST = 40, S = "story";
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const NAMES = { sentence: "words per sentence", variety: "different words used", checklist: "story words used" };
let kids = [], place = null;
const age = (y, m) => +$(y).value * 12 + +$(m).value;
const say = t => { $("count").textContent = t; };

function refresh(msg) {
  $("fill").style.width = Math.min(100, 100 * kids.length / NEED) + "%";
  if (kids.length >= FEWEST) {
    place = { ...setup(kids, { share: +$("share").value }), name: $("place").value, story: $("story").value, lang: $("lang").value };
  } else place = null;
  say((msg ? msg + " " : "") + `${kids.length} of ${NEED} children added.` + (kids.length < FEWEST ? ` The setup appears at ${FEWEST}.` : kids.length < NEED ? " It works now, and gets steadier up to 60 and beyond." : ""));
  show();
}
function chart(u, dot) {
  const [b, c, sd] = place.norm[S][u], [a0, a1] = place.ages, W = 340, H = 190, x = a => 44 + (a - a0) / Math.max(1, a1 - a0) * (W - 60);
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
    <div class="grid">${Object.keys(place.norm[S]).map(u => `<div style="background:#fff;border-radius:6px;padding:6px">${chart(u)}</div>`).join("")}</div>
    <div class="sub">Black line: typical for each age. Gray band: where most typical children fall.${place.share === 0.2 ? ` Aims to flag about ${pct} in 100 typical children. In tests on Canadian and American children, a group of 60 landed anywhere from about 14 to 32 in 100.` : ` Aims to flag about ${pct} in 100 typical children, but a group this small can miss that mark by a lot.`}</div></div></div>`;
}
// Record instead of typing: the words land in the box so a person can fix them before they count.
for (const [btn, box] of [["krec", "ktext"], ["crec", "ctext"]]) {
  const b = $(btn), tell = m => { $(btn + "Msg").textContent = m; };
  recordButton(b, "Record the story", async f => {
    if ($("lang").value !== "en") return tell("Recording works in English only. Type the story instead.");
    b.disabled = true; onSpeech(tell, tell);
    try {
      const u = await transcribe(f); if (!u.length) throw Error("No speech was heard. Move closer to the microphone and try again.");
      $(box).value = u.join("\n"); tell("Listen and fix any wrong words, and put each sentence on its own line, before you go on.");
    } catch (e) { tell(e.message || String(e)); }
    b.disabled = false;
  });
  const start = b.onclick; b.onclick = () => { onSpeech(tell, tell); if ($("lang").value === "en") loadASR().catch(() => {}); return start(); };
}
$("add").onclick = () => {
  const st = sentences($("ktext").value), n = words(st).length;
  if (n < MIN_WORDS) return say(`That story has ${n} words. It needs at least ${MIN_WORDS}. ${kids.length} of ${NEED} children added.`);
  kids.push({ age: age("ky", "km"), stories: { [S]: st } }); $("ktext").value = ""; refresh("Added.");
};
$("undo").onclick = () => { if (kids.pop()) refresh("Removed."); };
$("demo").onclick = async () => {
  if (kids.length && !confirm("Replace the children you added with the example children?")) return;
  kids = (await (await fetch("demo_children.json")).json()).map(k => ({ age: k.age, stories: { [S]: sentences(k.text) } }));
  $("place").value ||= "Example town"; $("story").value ||= "ENNI picture story A3"; refresh("Example children loaded.");
};
["place", "story", "lang", "share"].forEach(i => $(i).onchange = () => kids.length ? refresh() : place && (place = { ...place, name: $("place").value, story: $("story").value, lang: $("lang").value }, show()));
$("check").onclick = () => {
  const st = sentences($("ctext").value), a = age("cy", "cm"), n = words(st).length, tell = h => { $("out").innerHTML = h; };
  if (n < MIN_WORDS) return tell(`<span class="flag na">Not enough speech</span><div class="sub">${n} words so far. The screen needs at least ${MIN_WORDS}. Ask the child to tell more of the story.</div>`);
  if (a < place.ages[0] - 3 || a > place.ages[1] + 3) return tell(`<span class="flag na">Age not covered</span><div class="sub">This place was set up with children aged ${(place.ages[0] / 12).toFixed(1)} to ${(place.ages[1] / 12).toFixed(1)}.</div>`);
  const r = score({ age: a, stories: { [S]: st } }, place), low = r.score < place.line;
  const head = place.lang !== "en" ? `<span class="flag na">Growth chart only</span><div class="sub">This screen failed its tests in Russian and Dutch, so outside English it shows where the child falls but gives no flag.</div>`
    : low ? `<span class="flag elev">Worth a closer look</span><div class="sub">This does not mean the child has a disorder. About ${Math.round(place.share * 100)} in 100 typical children here get this result too. Ask a speech-language pathologist or the school about a full language evaluation.</div>`
    : `<span class="flag ok">No flag from this story</span><div class="sub">This does not rule out a language disorder, because the screen misses some children. If you are worried, ask anyway.</div>`;
  tell(head + `<div class="grid" style="margin-top:12px">${Object.keys(r.parts).map(u => `<div style="background:#fff;border-radius:6px;padding:6px">${chart(u, { age: a, z: r.parts[u] })}</div>`).join("")}</div>`);
};
$("save").onclick = () => {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify({ kind: "firstwords-setup-1", ...place })], { type: "application/json" }));
  a.download = "firstwords-setup.json"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
$("open").onclick = () => $("file").click();
$("file").onchange = async e => {
  const f = e.target.files[0]; e.target.value = ""; if (!f) return;
  try {
    const p = JSON.parse(await f.text()); if (p.kind !== "firstwords-setup-1" || !p.norm?.[S] || !Array.isArray(p.lists?.[S])) throw 0;
    if (!Object.entries(p.norm[S]).every(([u, v]) => NAMES[u] && v.length === 3 && v.every(Number.isFinite)) || !Number.isFinite(p.line) || !p.ages.every(Number.isFinite)) throw 0;
    kids = []; place = p; $("place").value = p.name || ""; $("story").value = p.story || ""; $("lang").value = p.lang === "en" ? "en" : "other"; $("share").value = p.share; $("fill").style.width = 0;
    say("Setup opened. You can check a child now."); show();
  } catch { say("That file is not a FirstWords setup."); }
};
