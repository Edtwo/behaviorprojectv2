# Checks the engine on invented children only (no real data). Run: .venv/bin/python tests/test_story_screen.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, story_screen as ss

COMMON = [f"c{i:03d}" for i in range(60)]; TOPIC = {"cat": [f"k{i:03d}" for i in range(25)], "fox": [f"f{i:03d}" for i in range(25)]}
def kid(r, i, weak=0.0):
    age = r.uniform(48, 107); st = {}
    for n in TOPIC:
        L = max(2, 3 + (age - 48) / 25 - 1.5 * weak); pt = max(.05, .25 - .12 * weak); s = []
        for _ in range(24):
            s.append([str(r.choice(TOPIC[n] if r.random() < pt else COMMON[:int(40 - 14 * weak)])) for _ in range(max(1, r.poisson(L)))])
        st[n] = s
    return dict(id=i, age=age, stories=st)
r = np.random.default_rng(1)

t = "@G:\tcat\n*CHI:\tкошка <я я> [/] видит xxx хх птичку .\n%ort:\tkoshka\n*CHI:\tэ она &уп прыгнула [*] .\n*EX:\tnu .\n"
assert ss.sentences("*CHI:\twarm up .\n" + t) == {"cat": [["кошка", "видит", "птичку"], ["э", "она", "прыгнула"]]}, ss.sentences(t)

place = ss.setup([kid(r, i) for i in range(60)])
lists = place["checklists"]; assert all(len(v) == ss.ITEMS for v in lists.values()) and lists["cat"] != lists["fox"]
assert ss.keys([["the", "and", "jumped", "jumping"]]) == {"jump"}
false, caught = [], []
for s in range(12):
    p = ss.setup([kid(r, i) for i in range(60)])
    false += [ss.score(kid(r, i), p)[2] for i in range(80)]; caught += [ss.score(kid(r, i, 1), p)[2] for i in range(80)]
false = [x for x in false if x is not None]; caught = [x for x in caught if x is not None]
print(f"typical flagged {np.mean(false):.0%} (set to 20%) | invented weak talkers flagged {np.mean(caught):.0%}")
assert .13 < np.mean(false) < .28 and np.mean(caught) > .6
same = [ss.score(kid(r, i), place)[0] for i in range(400)]; ages = [kid(r, i) for i in range(400)]
c = np.corrcoef([k["age"] for k in ages], [ss.score(k, place)[0] for k in ages])[0, 1]
print(f"score vs age in typical children r = {c:.2f} (should be near 0)"); assert abs(c) < .25
assert ss.score(dict(id=0, age=60, stories={"cat": [["one", "two"]]}), place)[0] is None
print("all engine checks passed")
