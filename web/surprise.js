// FirstWords demo: word surprise and stopping when sure (code by Claude, 2026-12-24).
// On our laptop (src/demo_v2.py) everything is live. On the web link it shows answers saved from the laptop, for made-up stories only.
const $ = i => document.getElementById(i), esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
let S, live = false, now = "ran", pick = 0;
const post = async (u, b) => { const r = await (await fetch(u, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(b)})).json(); if (r.error) throw Error(r.error); return r; };
const bars = (each, big, used = 1e9) => `<div class="bars${big ? " large" : ""}">${each.map(([w, s], i) => `<span class="${s >= 9 && i ? "hi" : ""}${i >= used ? " off" : ""}"><small>${s.toFixed(big ? 1 : 0)}</small><i style="height:${Math.max(2, s * (big ? 9 : 4))}px"></i>${esc(w)}</span>`).join("")}</div>`;
const mean = e => e.reduce((a, x) => a + x[1], 0) / e.length;
function show(each, note) { $("words").innerHTML = bars(each, each.length < 16) + `<div class="sub">${note} <b>Average: ${mean(each).toFixed(1)}.</b> Taller means the computer expected that word less. Red is 9 or more. The first word is always a surprise, because nothing comes before it.</div>`; }
const mark = b => { document.querySelectorAll("[data-w],#mix").forEach(x => x.classList.toggle("on", x === b)); };
async function word(k, b) {
  mark(b); now = k; if (live) $("line").value = S.lines[k].map(x => x[0]).join(" ");
  show(S.lines[k], k === "ran" ? "A made-up sentence." : "Same sentence, one word changed.");
}
async function mix() {
  mark($("mix")); let e = S.lines[now + "_mixed"], a = mean(S.lines[now]);
  if (live) { const w = ($("line").value.toLowerCase().match(/[a-z]+(?:'[a-z]+)*/g) || []); if (w.length < 2) return; a = (await post("words", {words: w})).each; a = mean(a);
    for (let i = w.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [w[i], w[j]] = [w[j], w[i]]; } e = (await post("words", {words: w})).each; }
  show(e, `The same words in random order. In order, the average was ${a.toFixed(1)}.`);
}
const size = (z, good, bad) => Math.abs(z) < .5 ? "about typical" : (Math.abs(z) < 1.5 ? "" : "much ") + (z > 0 ? good : bad);
function chart(r, used, flag) {                               // distance from the flag line after every 50 words; gray = not sure yet
  const P = r.steps.filter(s => s.new.band != null), W = 760, H = 250, L = 70, R = 20, T = 34, B = 44, top = Math.max(1, ...P.map(s => Math.max(Math.abs(s.new.past), s.new.band))) * 1.12;
  const xs = P.map((_, i) => P.length < 2 ? (L + W - R) / 2 : L + 40 + i * (W - L - R - 80) / (P.length - 1)), y = v => T + (H - T - B) * (1 - (v + top) / (2 * top)), c = flag == null ? "#595959" : flag ? "#a2142f" : "#0072bd", k = P.findIndex(s => s.words === used), n = k < 0 ? P.length : k + 1;
  const band = P.length < 2 ? "" : `<polygon fill="#d9d9d9" points="${xs.map((x, i) => `${x},${y(P[i].new.band)}`).join(" ")} ${xs.map((x, i) => `${x},${y(-P[i].new.band)}`).reverse().join(" ")}"/>`;
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Distance from the flag line after every 50 words">${band}<line x1="${L}" x2="${W - R}" y1="${y(0)}" y2="${y(0)}" stroke="#000" stroke-width="2" stroke-dasharray="7 5"/><text x="${L - 6}" y="${y(0) + 5}" text-anchor="end" font-size="14">flag line</text><text x="${L}" y="20" font-size="14">Above the line: flag</text><text x="${W - R}" y="20" text-anchor="end" font-size="14" fill="#444">Gray: not sure yet</text>
  <polyline fill="none" stroke="${c}" stroke-width="3" points="${xs.slice(0, n).map((x, i) => `${x},${y(P[i].new.past)}`).join(" ")}"/>${xs.slice(0, n).map((x, i) => `<circle cx="${x}" cy="${y(P[i].new.past)}" r="${i === n - 1 ? 8 : 5}" fill="${c}"/>`).join("")}${xs.map((x, i) => `<text x="${x}" y="${H - 22}" text-anchor="middle" font-size="14" fill="${i < n ? "#000" : "#767676"}">${P[i].words}</text>`).join("")}<text x="${(L + W - R) / 2}" y="${H - 5}" text-anchor="middle" font-size="14">Words heard</text></svg>`;
}
function answer(r) {
  const L = r.steps[r.steps.length - 1], used = r.new ? r.new[0] : L.words, s = r.steps.find(x => x.words === used) || L, p = s.parts, flag = r.new ? r.new[1] === "flag" : null, odd = r.each.slice(0, used).filter(w => w[1] >= 9).length;
  const head = flag == null ? `<span class="flag na">Not sure yet: keep listening</span><div class="sub">After ${L.words} words the child is still too close to the line, so it would ask for more story.</div>`
    : `<span class="flag ${flag ? "elev" : "ok"}">${flag ? "Worth a closer look" : "No flag"}</span><div class="sub"><b>It was sure after ${used} of ${r.words} words, so it stopped there.</b> ${flag ? "This is not a diagnosis. A specialist must check." : "This does not rule out a language disorder."}</div>`;
  const why = flag === false && odd >= 5 ? `<div class="sub"><b>It noticed unusual words (red), but still gave no flag.</b> The answer averages all three measures, and the other two pulled it the other way. It can miss a child like this.</div>` : "";
  $("out").innerHTML = `<div class="card"><div class="label">The answer</div><div class="pad">${head}${why}<div style="margin-top:12px">${chart(r, used, flag)}</div><table style="margin-top:12px"><tr><th>First ${used} words</th><th>Against typical children this age</th></tr><tr><td>Sentence length</td><td>${size(p[0], "longer", "shorter")}</td></tr><tr><td>Different words</td><td>${size(p[1], "more", "fewer")}</td></tr><tr><td>Word surprise</td><td>${size(p[2], "more surprising", "less surprising")}</td></tr></table></div></div>
  <div class="card"><div class="label">${flag ? "To bring to a speech therapist" : "Still worried? Bring this to a speech therapist"}</div><div class="pad"><div>The result above, and your answers to these:</div><ul style="margin-top:8px"><li>Is it hard for the child to follow directions?</li><li>Is school hard? Which kinds of tasks?</li><li>Is it hard to learn, remember or use new words?</li><li>Does the child forget things they were just told?</li><li>How long have you noticed this?</li></ul><div class="sub">A speech-language pathologist told us this is what they would want to know.</div></div></div>
  <div class="card"><div class="label">Every word it heard</div><div class="pad">${bars(r.each, false, used)}<div class="sub">Red means unexpected, not wrong. New story words can be red, and many mistakes stay blue.${r.words > used ? " Faded words came after it had stopped listening." : ""}</div></div></div>`;
}
function choose(i) { pick = i; const e = S.stories[i]; $("t").value = e.text; $("y").value = Math.floor(e.age / 12); $("m").value = e.age % 12; $("out").innerHTML = ""; $("msg").textContent = ""; document.querySelectorAll("[data-s]").forEach(b => b.classList.toggle("on", +b.dataset.s === i)); }
async function go() {
  $("go").disabled = true; $("msg").textContent = live ? "Reading the story..." : ""; $("out").innerHTML = "";
  try { const r = live ? await post("check", {age: +$("y").value * 12 + +$("m").value, text: $("t").value}) : S.stories[pick].answer; if (r.need) throw Error(`That is ${r.words} words. It needs at least ${r.need}.`); answer(r); $("msg").textContent = ""; } catch (e) { $("msg").textContent = e.message || String(e); }
  $("go").disabled = false;
}
(async () => {
  S = await (await fetch("surprise_examples.json")).json(); try { const r = await fetch("live"); live = r.ok && (await r.json()).live === true; } catch (e) { live = false; }
  $("mode").innerHTML = live ? "<b>Live on this laptop.</b> No internet needed. Nothing is sent or saved." : "<b>These are saved answers for made-up examples.</b> The language model is too big for a web page, so the live version runs on our laptop.";
  $("more").innerHTML = live ? "" : `Want to type your own? <a href="screen.html">Try our earlier version</a>. It runs in your browser but has no word surprise. Or <a href="setup.html">see how a new place sets it up</a> with 60 typical children.`;
  $("picks").innerHTML = S.stories.map((e, i) => `<button class="btn alt" data-s="${i}">${esc(e.name)}</button>`).join(""); document.querySelectorAll("[data-s]").forEach(b => b.onclick = () => choose(+b.dataset.s));
  document.querySelectorAll("[data-w]").forEach(b => b.onclick = () => word(b.dataset.w, b)); $("mix").onclick = () => mix().catch(e => { $("words").textContent = e.message; }); $("go").onclick = go;
  if (live) { $("line").classList.remove("hidden"); $("score").classList.remove("hidden"); $("score").onclick = async () => { mark(null); const w = $("line").value.toLowerCase().match(/[a-z]+(?:'[a-z]+)*/g) || []; if (w.length) show((await post("words", {words: w})).each, "Your sentence."); }; }
  else for (const i of ["t", "y", "m"]) $(i).readOnly = true;
  word("ran", document.querySelector("[data-w=ran]")); choose(0);
})();
