#!/usr/bin/env python3
# FirstWords - a trained screen from another country with a local flag line, against the 60-child screen (code written by Claude, 2026-12-23)
# Round 2 of docs/PLAN_DIRECTIONS.md: rule fixed there first. Same 60 typical setup children, same test children, same three stories.
#   travel    words per sentence, word variety (MATTR-50) and age, trained in the OTHER country and never retrained. Line = the riskiest 20% of the 60
#   borrowed  the same screen with the cutoff it had at home (the riskiest 20% of typical children there), to show why the line must be local
#   sixty     the present tool (T2) with its own line
# Totals only. USAGE: .venv/bin/python src/ext_direction_travel.py [--check]     (results/direction_travel.csv)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x, ext_operating_point as op
from ext_story_screen_followup import Q, left, row
from ext_story_screen_followup2 import sets, boot, weights
OUT = os.path.join(x.RES, "direction_travel.csv"); D = 600; OTHER = dict(ENNI="Gillam", Gillam="ENNI")

def trained(country):
    X, y = zip(*[(x._pf(c), c["y"]) for k, b, _p in sets(country) for c in k]); X, y = np.array(X, float), np.array(y); ok = ~np.isnan(X).any(1)
    m = op.lr().fit(X[ok], y[ok]); s = -m.decision_function(X[ok]); return m, np.quantile(s[y[ok] == 0], .2)       # low = concern
def scores(m, k): X = np.array([x._pf(c) for c in k], float); s = np.full(len(X), np.nan); ok = ~np.isnan(X).any(1); s[ok] = -m.decision_function(X[ok]); return s

def draws(which, mode, part):
    rng = np.random.default_rng([x.SEED, part]); S = sets(which); m, home = trained(OTHER[which]); T = [scores(m, k) for k, _b, _p in S]; V, B = [], []
    if mode == "scrambled": Y = [rng.permutation(b.y) for _k, b, _p in S]
    for _ in range((D if not mode else 150) // 2):
        v, w, wt = [], [], weights(S, rng)
        for j, ((k, b, _p), t) in enumerate(zip(S, T)):
            su = x.draw(b, rng, quota=Q[which]); te = left(b, su); te = te[~np.isnan(t[te])]; y = b.y[te] if not mode else Y[j][te]
            line = np.nanquantile(t[su], .2); f = dict(sixty=b.flags(su, "T2", te), travel=(t[te] < line) * 1., borrowed=(t[te] < home) * 1.); s = dict(sixty=b.score(b.z(su), "T2", te), travel=t[te])
            for out, i in ((v, np.arange(len(te))), (w, boot(b, te, wt))):
                r = [x.auc(y[i], s[n][i]) for n in ("sixty", "travel")] + [np.nanmean(f[n][i][y[i] == c]) for c in (1, 0) for n in ("sixty", "travel", "borrowed")]
                out.append(r + [r[1] - r[0], r[3] - r[2], r[6] - r[5]])
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    return which, V, B
def table(which, V, B):
    V, B = np.array(V), np.array(B)
    n = ["AUC, sixty", "AUC, travel"] + [f"{a}, {b}" for a in ("caught", "typical flagged") for b in ("sixty", "travel", "borrowed")] + ["AUC, travel minus sixty", "caught, travel minus sixty", "typical flagged, travel minus sixty"]
    R = [row(which, a, 60, V[:, j], B[:, j]) for j, a in enumerate(n)]
    for a in ("caught, travel", "typical flagged, travel", "caught, sixty", "typical flagged, sixty"):
        c = V[:, n.index(a)]; R.append(dict(data=which, what=a + ": 9 in 10 groups of 60", n=60, value=np.mean(c), lo=np.percentile(c, 5), hi=np.percentile(c, 95)))
    return R

if __name__ == "__main__":
    mode = "scrambled" if "--check" in sys.argv else ""
    J = [(c, mode, i) for c in Q for i in (0, 1)]
    with ProcessPoolExecutor(4) as p: P = list(p.map(draws, *zip(*J)))
    R = [r for c in Q for r in table(c, sum((v for w, v, _ in P if w == c), []), sum((b for w, _, b in P if w == c), []))]
    d = pd.DataFrame(R).round(4)
    if mode: print(d[d.what.str.startswith("AUC")].to_string()); sys.exit()
    d.to_csv(OUT, index=False); print(d.to_string()); g = lambda c, w: d[(d.data == c) & (d.what == w)].value.iloc[0]
    ok = all(g(c, "caught, travel minus sixty") >= -.03 and g(c, "typical flagged, travel minus sixty") <= .03 for c in Q); print("HEADLINE:", "CHANGES to the travelling screen" if ok else "STAYS")
