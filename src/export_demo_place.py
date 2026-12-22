#!/usr/bin/env python3
# FirstWords - example children for the setup page (web/demo_children.json): 60 typical ENNI children, stories A1, A2 and A3.
# Ages in whole months and words only, from the public CHILDES transcripts (Schneider, ENNI). No IDs, no diagnoses.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ext_story_screen as x, story_screen as ss
TOLD = ("A1", "A2", "A3")
kids = [k for k in x.english("ENNI") if k["y"] == 0 and all(len(ss.flat(k["stories"].get(n, []))) >= ss.MIN_WORDS for n in TOLD)]
b = x.Bank(kids); pick = x.draw(b, np.random.default_rng(60))
json.dump([dict(age=int(kids[i]["age"]), texts=["\n".join(" ".join(s) for s in kids[i]["stories"][n]) for n in TOLD]) for i in pick],
          open(os.path.join(x.ROOT, "web", "demo_children.json"), "w"), indent=0)
print(len(pick), "example children written")
