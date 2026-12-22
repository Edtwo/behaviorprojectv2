# Writes typical Dutch children and the Python tool's scores to a temp file, for tests/test_web_place.js
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import story_screen as ss, ext_story_screen as x
kids = [k for k in x.bisli("Mono-Dutch") if all(len(ss.flat(s)) >= ss.MIN_WORDS for s in k["stories"].values())][:80]
use = kids[:60]; lists = ss.build_checklists(use); norm = ss._lines(use, lists, ss.MEASURES)
json.dump(dict(kids=[dict(age=k["age"], stories=k["stories"]) for k in kids], lists=lists, scores=[ss._score(k, lists, norm)[0] for k in kids]), open(sys.argv[1], "w"))
