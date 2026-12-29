"""Prints the tool's own answers for the hand worksheet (docs/HAND_CHECK.md), so you can compare them with yours.
Code by Claude (AI). The two stories are made up. Run: .venv/bin/python src/hand_check.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from story_screen import setup, score, measure, flat

USE = ("sentence", "variety")
STORIES = {   # one sentence per line, made up for this worksheet
"Child 1, 6 years 0 months": (72, """the elephant saw the ball in the water
she wanted to get it back for her friend
so the giraffe jumped in and he swam to the ball
then he gave it to the elephant"""),
"Child 2, 8 years 0 months": (96, """the elephant play ball
the ball go in
the ball go in the water
he get the ball
he give the ball
she get the ball
he is wet
she like the ball"""),
}
# ten made-up typical children: age in months, words per sentence
TEN = [(50, 5.0), (56, 5.8), (62, 5.6), (68, 6.9), (74, 6.5), (80, 7.6), (86, 7.4), (92, 8.6), (98, 8.1), (104, 9.3)]

def split(t): return [w for w in (re.findall(r"[a-z'-]+", s) for s in t.split("\n")) if w]

if __name__ == "__main__":
    kids = [{"id": i, "age": k["age"], "stories": {"A1": split(k["texts"][0].lower())}}
            for i, k in enumerate(json.load(open("web/demo_children.json"))) if k["texts"][0]]
    place = setup(kids, use=USE)
    print("Numbers the tool learned from the example children (story A1)")
    for u in USE:
        b, c, sd = place["norm"]["A1", u]; print(f"  {u:9s} usual = {b:.4f} x age + {c:.4f}   typical spread {sd:.4f}")
    print(f"  flag line {place['line'][('A1',)]:.2f}")
    for who, (age, text) in STORIES.items():
        st = split(text); w = flat(st); m = measure(st, []); print(f"\n{who}\n  {len(w)} words, {len(st)} sentences")
        print("  different words in each run of 30:", [len(set(w[i:i + 30])) for i in range(len(w) - 29)])
        for u in USE:
            b, c, sd = place["norm"]["A1", u]; e = b * age + c
            print(f"  {u:9s} child {m[u]:.3f}  usual {e:.3f}  distance {(m[u] - e) / sd:+.2f}")
        s, _, f = score({"age": age, "stories": {"A1": st}}, place); print(f"  average distance {s:+.2f}  flagged: {'yes' if f else 'no'}")
    a, y = np.array(TEN, float).T; b, c = np.polyfit(a, y, 1)
    print(f"\nTen made-up children: line = {b:.4f} x age + {c:.4f}, spread {np.sqrt(((y - b * a - c) ** 2).sum() / 8):.3f}")
