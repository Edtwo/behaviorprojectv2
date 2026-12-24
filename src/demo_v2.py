#!/usr/bin/env python3
# FirstWords - the version 2 demo page (code by Claude, 2026-12-24). Runs on this laptop only, works with no internet, keeps nothing.
#   .venv/bin/python src/demo_v2.py      then open http://localhost:5052
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from flask import Flask,request,jsonify,send_file
import version2 as v
app=Flask(__name__)
PAGE=r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>FirstWords: Version 2</title><link rel="stylesheet" href="style.css">
<style>textarea{width:100%;min-height:150px} .words{display:flex;flex-wrap:wrap;gap:4px 3px;align-items:flex-end;background:#fff;border-radius:6px;padding:12px} .w{display:flex;flex-direction:column;align-items:center;font-size:14px;color:#1a1a1a}
.w i{display:block;width:100%;min-width:20px;background:#0072bd;border-radius:3px 3px 0 0} .w.hi i{background:#a2142f} .w.hi{font-weight:700} .w small{font-size:11px;color:#444} .w.off{opacity:.45} table{border-collapse:collapse;width:100%;background:#fff;color:#1a1a1a;font-size:15px} td,th{padding:7px 10px;border-bottom:1px solid #ccc;text-align:left} .row{flex-wrap:wrap}</style></head><body>
<div class="wrap"><div class="head"><h1>FirstWords: Version 2</h1><p>Sentence length, word variety and word surprise. Runs on this laptop. Nothing is sent or saved.</p></div><div class="body">
<div class="card"><div class="label">A story</div><div class="pad"><div class="row">Age: <input id="y" type="number" min="4" max="9" value="6" aria-label="Age, years"> years <input id="m" type="number" min="0" max="11" value="0" aria-label="Age, extra months"> months</div>
<div class="hint" style="margin:8px 0">One sentence per line, at least 50 words. Made-up examples:</div><div class="row"><button class="btn alt" data-x="0">Good story</button> <button class="btn alt" data-x="1">Same story, many mistakes</button> <button class="btn alt" data-x="2">Very short sentences</button></div>
<textarea id="t" aria-label="Story"></textarea><button class="btn big" id="go">Check this story</button><div id="msg" class="hint" role="status"></div></div></div><div id="out"></div></div>
<div class="foot">Not a diagnosis. Practice version: it has not been tested on new children yet. This page compares with one group of 60 typical Canadian children (ENNI, TalkBank), ages 4 to 9. With that group, stopping when sure, it flagged 88 in 100 Canadian children with DLD and 30 in 100 other typical ones. We aim for 20, so this group's line is a bit strict. It wrongly flags more typical Black children, and it can miss a child who uses long sentences with many mistakes. Word surprise: Qwen2.5-1.5B (Alibaba). Code written with Claude (Anthropic).</div></div>
<script>
const $=i=>document.getElementById(i), esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const X=[`The boy and his dog were playing with a frog that he kept in a jar.
When they fell asleep the frog climbed out and ran away into the forest.
In the morning the boy was sad because the jar was empty.
They looked under the bed and behind the door but they could not find him.
Then the dog fell out of the window and the boy picked him up.
At last they found the frog sitting on a log with his family.
The boy waved goodbye and carried one little frog home.`,`The boy and his dog was playing with a frog that he keeped in a jar.
When they falled asleep the frog climbed out and runned away into the forest.
In the morning the boy were sad because the jar was emptied out of it.
They looked under the bed and behind the door but they couldn't founded him.
Then the dog falled out of the window and the boy picked up him.
At last they finded the frog sitted on a log with his family.
The boy waved goodbye and bringed one little frog home.`,`He have a frog.
Frog in the jar.
Him sleeping and frog go out.
Boy wake up.
Where frog?
Him look in the boot.
Dog look too.
Dog fall down.
Him mad at dog.
They go outside.
Him call frog.
Frog not there.
They see frog.
Two frog there.
Him happy.
Him take frog home.`];
document.querySelectorAll("[data-x]").forEach(b=>b.onclick=()=>{$("t").value=X[+b.dataset.x];$("out").innerHTML="";});
const size=(z,good,bad)=>Math.abs(z)<.5?"about typical":(Math.abs(z)<1.5?"":"much ")+(z>0?good:bad);
$("go").onclick=async()=>{
  const age=+$("y").value*12+ +$("m").value; $("go").disabled=true; $("msg").textContent="Reading the story..."; $("out").innerHTML="";
  try{
    const r=await(await fetch("check",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({age,text:$("t").value})})).json();
    if(r.error) throw Error(r.error); if(r.need) throw Error(`That is ${r.words} words. It needs at least ${r.need}.`);
    const L=r.steps[r.steps.length-1], used=r.new?r.new[0]:L.words, S=r.steps.find(s=>s.words===used)||L, p=S.parts, hi=r.each.filter(w=>w[1]>=9);
    const head=!r.new?`<span class="flag na">Not sure yet: keep listening</span><div class="sub">After ${L.words} words the child is still too close to the line. The tool would ask for more story.</div>`:r.new[1]==="flag"?`<span class="flag elev">Worth a closer look</span><div class="sub">It was sure after ${used} words. This is not a diagnosis. A specialist must check.</div>`:`<span class="flag ok">No flag</span><div class="sub">It was sure after ${used} words. This does not rule out a language disorder.</div>`;
    const odd=hi.length, why=r.new&&r.new[1]!=="flag"&&odd>=5?`<div class="sub"><b>It noticed unusual words (red), but still gave no flag.</b> The answer averages sentence length, different words and the surprise of every word, and this story's long sentences pull it the other way. Version 2 can miss a child like this.</div>`:"";
    $("out").innerHTML=`<div class="card"><div class="label">The answer</div><div class="pad">${head}${why}<table style="margin-top:12px"><tr><th>Measure, first ${used} words</th><th>Against typical children this age</th></tr><tr><td>Sentence length</td><td>${size(p[0],"longer","shorter")}</td></tr><tr><td>Different words</td><td>${size(p[1],"more","fewer")}</td></tr><tr><td>Word surprise</td><td>${size(p[2],"more surprising","less surprising")}</td></tr></table></div></div>
    <div class="card"><div class="label">How surprising was each word?</div><div class="pad"><div class="words">${r.each.map(([w,s],i)=>`<span class="w${s>=9?" hi":""}${i>=used?" off":""}"><small>${s.toFixed(0)}</small><i style="height:${Math.max(2,s*4)}px"></i>${esc(w)}</span>`).join("")}</div><div class="sub">Taller means the language model expected that word less. Red: 9 or more. New story words can be red too, not only mistakes.${r.words>used?" Faded words came after it had stopped listening.":""}</div></div></div>`; $("msg").textContent="";
  }catch(e){$("msg").textContent=e.message||String(e);} $("go").disabled=false;
};
</script></body></html>"""
@app.get("/")
def home(): return PAGE
@app.get("/style.css")
def css(): return send_file(os.path.join(v.ROOT,"web/style.css"))
@app.post("/check")
def check():
    q=request.get_json(force=True); age,text=float(q.get("age",0)),str(q.get("text",""))[:8000]
    if not 48<=age<120: return jsonify(error="This version covers ages 4 to 9 only.")
    return jsonify(v.check(age,text))
if __name__=="__main__": print("Loading the language model..."); v.surprise(["the","boy"]); print("Ready: open http://localhost:5052"); app.run("127.0.0.1",5052,threaded=False)
