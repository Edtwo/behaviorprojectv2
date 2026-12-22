#!/usr/bin/env python3
# FirstWords - how few typical children are enough? (code written by Claude, 2026-12-22)
# Asked after mock judges said the board never answers its own question. English development data only, three stories,
# nothing here is a new test, no pass rule was set beforehand, and the Russian children are not touched. Totals only.
#   size    sorting (AUC), children with DLD caught and typical children flagged, for setup groups of 10 to 90
#   single  the whole screen on sentence length alone, against both measures, same setup groups and same children
# USAGE: .venv/bin/python src/ext_story_screen_size.py      (about a minute; results/story_screen_size.csv)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from ext_story_screen_followup import left, row, Q
from ext_story_screen_followup2 import sets, boot, weights
OUT = os.path.join(x.RES, "story_screen_size.csv"); N = 300

def size(a):
    which, q = a; rng = np.random.default_rng([x.SEED, q]); S = sets(which); V, n = [], 0
    for k, b, _p in S:
        st = len({c["stratum"] for c in k if not c["y"]}); n = q * st
        for _ in range(N // len(S)):
            su = x.draw(b, rng, quota=q)
            if len(su) < n: return []
            te = left(b, su); y = b.y[te]; f = b.flags(su, "T2", te); V.append((x.auc(y, b.score(b.z(su), "T2", te)), np.nanmean(f[y == 1]), np.nanmean(f[y == 0]), np.isnan(f).mean()))
    V = np.array(V); lo, hi = np.nanpercentile(V, [5, 95], axis=0)
    return [dict(data=which, what=f"by setup size (range: 9 in 10 groups): {w}", n=n, value=np.nanmean(V[:, j]), lo=lo[j], hi=hi[j]) for j, w in enumerate(("AUC", "impaired caught", "typical flagged", "no flag possible"))]

def single(which):
    rng = np.random.default_rng(x.SEED); S = sets(which); V, B = [], []
    for _ in range(N):
        m = weights(S, rng); v, w = [], []
        for k, b, _p in S:
            su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; t = boot(b, te, m); Z = b.z(su); T = {}
            for u in ("T2", "sentence"): T[u] = (b.score(Z, u, te), b.flags(su, u, te))
            for out, i in ((v, np.arange(len(te))), (w, t)):
                r = [(x.auc(y[i], s[i]), np.nanmean(f[i][y[i] == 1]), np.nanmean(f[i][y[i] == 0])) for s, f in T.values()]; out.append(np.concatenate([r[0], r[1], np.subtract(r[0], r[1])]))
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    V, B = np.array(V), np.array(B); names = [f"{g}: {m}" for g in ("both measures", "sentence length alone", "both minus sentence alone") for m in ("AUC", "impaired caught", "typical flagged")]
    return [row(which, n, 60, V[:, j], B[:, j]) for j, n in enumerate(names)]

if __name__ == "__main__":
    with ProcessPoolExecutor() as p:
        a = [p.submit(single, w) for w in Q] + [p.submit(size, (w, q)) for w in Q for q in (2, 3, 4, 6, 8, 10, 12, 15)]; R = [r for f in a for r in f.result()]
    d = pd.DataFrame(R).round(4); d.to_csv(OUT, index=False); print(d.to_string())
