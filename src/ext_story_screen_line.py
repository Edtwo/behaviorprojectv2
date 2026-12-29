#!/usr/bin/env python3
# FirstWords - what if the flag line sat somewhere else? (code written by Claude, 2026-12-22)
# Asked after mock judges wanted the usual 80% caught / 80% cleared standard (Plante & Vance, 1994) shown beside our numbers.
# English development data only, 60 typical children in setup, three stories. The tool's own line stays at the 20th
# percentile: nothing here was used to move it, no pass rule was set, and the Russian children are not touched. Totals only.
# USAGE: .venv/bin/python src/ext_story_screen_line.py      (results/story_screen_line.csv)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from ext_story_screen_followup import left, row, Q
from ext_story_screen_followup2 import sets, boot, weights
OUT = os.path.join(x.RES, "story_screen_line.csv"); N, LINES = 300, (.05, .10, .15, .20, .25, .30, .35, .40)

def flags(b, setup, rows):
    """Bank.flags for version T2, but with every line in LINES at once: lines x children."""
    su = setup[np.random.default_rng(0).permutation(len(setup))]; ok = np.column_stack([s["ok"] for s in b.st.values()])
    folds = [(su[f::10], b.z(np.delete(su, np.s_[f::10]))) for f in range(10)]; low = b.score(b.z(setup), "T2", rows); out = np.full((len(LINES), len(rows)), np.nan)
    key = [tuple(np.where(ok[i])[0]) for i in rows]
    for t in {k for k in key if k}:
        h = [b.score(z, "T2", h[ok[h][:, list(t)].all(1)], t) for h, z in folds if ok[h][:, list(t)].all(1).any()]
        h = np.concatenate(h) if h else np.array([]); h = h[~np.isnan(h)]
        if len(h) < 10: continue
        me = np.array([k == t for k in key]); out[:, me] = low[me][None] < np.quantile(h, LINES)[:, None]
    return out

def run(which):
    rng = np.random.default_rng(x.SEED); S = sets(which); V, B = [], []
    for d in range(N):
        m = weights(S, rng); v, w = [], []
        for k, b, _p in S:
            su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; f = flags(b, su, te); t = boot(b, te, m)
            if d == 0: assert np.array_equal(f[LINES.index(.20)], b.flags(su, "T2", te), equal_nan=True)      # same as the tool's own line
            for out, i in ((v, np.arange(len(te))), (w, t)): out.append(np.concatenate([np.nanmean(f[:, i][:, y[i] == c], axis=1) for c in (1, 0)]))
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    V, B = np.array(V), np.array(B); names = [f"line at {l:.0%}: {w}" for w in ("caught", "typical flagged") for l in LINES]
    return [row(which, n, 60, V[:, j], B[:, j]) for j, n in enumerate(names)]

if __name__ == "__main__":
    with ProcessPoolExecutor() as p: R = [r for z in p.map(run, Q) for r in z]
    d = pd.DataFrame(R).round(4); d.to_csv(OUT, index=False); print(d.to_string())
