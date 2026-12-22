#!/usr/bin/env python3
# FirstWords - what it costs to use, and the race gap with one measure (code written by Claude, 2026-12-22)
# Asked by mock judges. English development data, after the main tests, no pass rule, Russian children not touched. Totals only.
#   words   how many words a child says in the three stories, so the typing can be costed (the typing speeds are ASSUMED, not measured)
#   race    USA, 60 mixed typical children in setup: typical Black children flagged minus typical white children flagged,
#           with both measures and with sentence length alone, on the same setups and the same children
# Leaving out vocabulary was already tried once on our first screen (ISS-38) and did not clearly shrink the gap.
# USAGE: .venv/bin/python src/ext_story_screen_cost.py      (results/story_screen_cost.csv)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x, story_screen as ss
from ext_story_screen_followup import left, row, Q
from ext_story_screen_followup2 import sets, boot, weights
OUT = os.path.join(x.RES, "story_screen_cost.csv"); N = 600

def words(which):
    R = [sum(len(ss.flat(s)) for s in c["stories"].values()) for k, b, _p in sets(which) for i, c in enumerate(k) if c["y"] == 0 and len(c["stories"]) == 3 and all(len(ss.flat(s)) >= ss.MIN_WORDS for s in c["stories"].values())]
    R = np.array(R); return [dict(data=which, what=f"words in three stories, typical child: {n}", n=len(R), value=v) for n, v in (("mean", R.mean()), ("lowest tenth", np.quantile(R, .1)), ("highest tenth", np.quantile(R, .9)))]

def race(which):
    if which != "Gillam": return []
    S = sets(which); (k, b, _p), = S; eth = np.array([c["eth"] for c in k], object); B_, W_ = eth == "African American", eth == "European American"; rng = np.random.default_rng(x.SEED); V, B = [], []
    for _ in range(N):
        su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; t = boot(b, te, weights(S, rng)); f = {u: b.flags(su, u, te) for u in ("T2", "sentence")}
        for out, i in ((V, np.arange(len(te))), (B, t)):
            j = te[i]; m = lambda u, g, c: np.nanmean(f[u][i][g[j] & (y[i] == c)]); r = []
            for u in f: r += [m(u, B_, 0), m(u, W_, 0), m(u, B_, 0) - m(u, W_, 0), m(u, B_, 1), m(u, W_, 1)]
            out.append(r + [r[7] - r[2]])
    V, B = np.array(V), np.array(B); n = [f"{u}: {w}" for u in ("both measures", "sentence length alone") for w in ("typical Black flagged", "typical white flagged", "gap (Black minus white)", "Black children with DLD caught", "white children with DLD caught")] + ["change in gap (alone minus both)"]
    return [row(which, a, 60, V[:, j], B[:, j]) for j, a in enumerate(n)]

def job(a): return globals()[a[0]](a[1])
if __name__ == "__main__":
    with ProcessPoolExecutor() as p: R = [r for z in p.map(job, [(f, w) for f in ("words", "race") for w in Q]) for r in z]
    w = {r["data"]: r["value"] for r in R if r["what"].endswith("mean")}
    for d, v in w.items():
        for speed in (20, 40): R += [dict(data=d, what=f"minutes to type one child at an assumed {speed} words a minute", n=1, value=v / speed), dict(data=d, what=f"hours to type 60 children at an assumed {speed} words a minute", n=60, value=60 * v / speed / 60)]
    d = pd.DataFrame(R).round(4); d.to_csv(OUT, index=False); print(d.to_string())
