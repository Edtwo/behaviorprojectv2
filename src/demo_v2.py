#!/usr/bin/env python3
# FirstWords - the live demo with word surprise (code by Claude, 2026-12-24). Runs on this laptop only, works with no internet, keeps nothing.
#   .venv/bin/python src/demo_v2.py            then open http://localhost:5052     (page: web/index.html and web/surprise.js)
#   .venv/bin/python src/demo_v2.py examples   saves the made-up examples and their answers for the web link -> web/surprise_examples.json
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,version2 as v
from flask import Flask,request,jsonify,send_from_directory
app=Flask(__name__); WEB=os.path.join(v.ROOT,"web"); PAGES={"index.html","style.css","surprise.js","surprise_examples.json"}
each=lambda w:[(x,round(float(s),1)) for x,s in zip(w,v.surprise(w))]
LINE="the boy was sad and then he {} to his mom".split()
STORIES=json.load(open(os.path.join(v.ROOT,"models/made_up_stories.json")))        # written for the demo by Claude, no child's words
def examples():
    r=np.random.default_rng(3); L={}
    for k in ("ran","runned"): w=[x.format(k) for x in LINE]; L[k]=each(w); L[k+"_mixed"]=each([w[i] for i in r.permutation(len(w))]); print(k,L[k],"| average",round(np.mean([s for _,s in L[k]]),2),"| shuffled",round(np.mean([s for _,s in L[k+"_mixed"]]),2))
    S=[e|dict(answer=v.check(e["age"],e["text"])) for e in STORIES]
    for e in S: a=e["answer"]; print(e["name"],"| words",a["words"],"| answer",a["new"],"| steps",[(s["words"],s["new"]["past"],s["new"]["band"]) for s in a["steps"]])
    json.dump(dict(lines=L,stories=S),open(os.path.join(WEB,"surprise_examples.json"),"w"),separators=(",",":")); print("saved")
@app.get("/")
def home(): return send_from_directory(WEB,"index.html")
@app.get("/<name>")
def page(name): return jsonify(live=True) if name=="live" else send_from_directory(WEB,name) if name in PAGES else (jsonify(error="not here"),404)
@app.post("/words")
def words():
    w=[str(x).lower()[:40] for x in request.get_json(force=True).get("words",[])][:60]
    return jsonify(each=each(w)) if w else jsonify(error="Type a sentence first.")
@app.post("/check")
def check():
    q=request.get_json(force=True); age,text=float(q.get("age",0)),str(q.get("text",""))[:8000]
    return jsonify(v.check(age,text)) if 48<=age<120 else jsonify(error="This version covers ages 4 to 9 only.")
if __name__=="__main__":
    if sys.argv[1:]==["examples"]: examples()
    else: print("Loading the language model..."); v.surprise(["the","boy"]); print("Ready: open http://localhost:5052"); app.run("127.0.0.1",5052,threaded=False)
