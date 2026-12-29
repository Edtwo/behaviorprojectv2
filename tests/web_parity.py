# Writes typical Dutch children and the Python tool's scores to a temp file, for tests/test_web_place.js
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import story_screen as ss, ext_story_screen as x
kids = [k for k in x.bisli("Mono-Dutch") if all(len(ss.flat(s)) >= ss.MIN_WORDS for s in k["stories"].values())][:80]
use = kids[:60]; lists = ss.build_checklists(use); norm = ss._lines(use, lists, ss.MEASURES)
class Still:                       # the page keeps the order children were added in; the Python tool shuffles them
    def permutation(s, n): return np.arange(n)
real = np.random.default_rng; np.random.default_rng = lambda *a: Still(); place = ss.setup(use); np.random.default_rng = real
json.dump(dict(line={'+'.join(c): v for c, v in place['line'].items()}, flags=[ss.score(k, place)[2] for k in kids], kids=[dict(age=k["age"], stories=k["stories"]) for k in kids], lists=lists, scores=[ss._score(k, lists, norm)[0] for k in kids]), open(sys.argv[1], "w"))
