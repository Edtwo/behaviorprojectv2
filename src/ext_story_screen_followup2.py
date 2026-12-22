#!/usr/bin/env python3
# FirstWords - second set of follow-up questions about the self-setup screen (code written by Claude, 2026-12-22)
# Descriptions on Canadian (ENNI) and American (Gillam) children already analysed, not new tests. No Russian child is used. Totals only.
#   hidden  what if 4 of the 60 setup children have a disorder nobody knows about? (7 in 100 of 60 is about 4)
#   same    the tool and the trained screen, both set to flag 20% of typical children
#   size    three stories: typical children flagged and impaired children caught, by setup size, for single groups
#   who     USA: is setup by Black children fairer or only stricter? Sorting of Black children under each setup, and catch at equal false flags
# Canada: a set of three is A or B, as told, results averaged. USAGE: .venv/bin/python src/ext_story_screen_followup2.py
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from ext_story_screen_followup import Q, left, row
OUT = os.path.join(x.RES, "story_screen_followup2.csv")

def sets(which):
    k = x.english(which)
    if which != "ENNI": return [(k, x.Bank(k), x.present(k))]
    b = x.Bank(k); out = []
    for c in (("A1", "A2", "A3"), ("B1", "B2", "B3")):
        kk = [dict(q, stories={n: q["stories"][n] for n in c}) for i, q in enumerate(k) if all(b.st[n]["ok"][i] for n in c)]; out.append((kk, x.Bank(kk), x.present(kk, home=True)))
    return out
def boot(b, te, w): return np.repeat(np.arange(len(te)), [w[i] for i in b.id[te]])
def weights(S, rng): ids = sorted({i for _, b, _ in S for i in b.id}); return dict(zip(ids, rng.poisson(1, len(ids))))
def table(which, names, V, B): V, B = np.array(V), np.array(B); return [row(which, n, 60, V[:, j], B[:, j]) for j, n in enumerate(names)]

def hidden(which, rng, D=300):
    S = sets(which); V, B = [], []
    for _ in range(D):
        v, w, m = [], [], weights(S, rng)
        for k, b, _p in S:
            su = x.draw(b, rng, quota=Q[which]); hid = rng.choice(np.where((b.y == 1) & b.scorable)[0], 4, replace=False); mix = su.copy(); mix[rng.choice(len(su), 4, replace=False)] = hid
            te = left(b, np.concatenate([su, hid])); y = b.y[te]; f = [b.flags(s, "T2", te) for s in (su, mix)]; s = [b.score(b.z(q), "T2", te) for q in (su, mix)]
            for out, i in ((v, np.arange(len(te))), (w, boot(b, te, m))):
                r = [x.auc(y[i], q[i]) for q in s] + [np.nanmean(q[i][y[i] == 1]) for q in f] + [np.nanmean(q[i][y[i] == 0]) for q in f]; out.append(r + [r[1] - r[0], r[3] - r[2], r[5] - r[4]])
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    return table(which, [f"{a}, {b}" for a in ("AUC", "impaired caught", "typical flagged") for b in ("60 typical", "4 of the 60 impaired")] + ["AUC change", "caught change", "typical flagged change"], V, B)

def same(which, rng, D=600):
    S = sets(which); V, B = [], []
    for _ in range(D):
        v, w, m = [], [], weights(S, rng)
        for k, b, P in S:
            su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; s = b.score(b.z(su), "T2", te)
            for out, i in ((v, np.arange(len(te))), (w, boot(b, te, m))): c = x.caught(y[i], s[i]), x.caught(y[i], P[te][i]); out.append((*c, c[0] - c[1]))
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    return table(which, ["caught at 20% flagged, tool", "caught at 20% flagged, trained", "caught at 20% flagged, difference"], V, B)

def size(which, rng):
    R, S = [], sets(which)
    for q in ((4, 6, 8, 10, 12, 15) if which == "ENNI" else (4, 6, 8, 10, 12, 15)):
        F, C, n = [], [], 0
        for k, b, _p in S:
            st = len({c["stratum"] for c in k if not c["y"]})
            for _ in range(200):
                su = x.draw(b, rng, quota=q)
                if len(su) < q * st: break
                n = q * st; te = left(b, su); f = b.flags(su, "T2", te); F.append(np.nanmean(f[b.y[te] == 0])); C.append(np.nanmean(f[b.y[te] == 1]))
        if len(F) == 200 * len(S):
            for w, v in (("typical flagged", F), ("impaired caught", C)): R.append(dict(data=which, what=f"by setup size, single groups (9 in 10): {w}", n=n, value=np.mean(v), lo=np.percentile(v, 5), hi=np.percentile(v, 95)))
    return R

def who(which, rng, D=600):
    if which != "Gillam": return []
    (k, b, _p), = sets(which); eth = np.array([c["eth"] for c in k], object); bl = (eth == "African American") & b.scorable; G = dict(Black=np.where(bl & (b.y == 0))[0], white=np.where((eth == "European American") & b.scorable & (b.y == 0))[0]); V, B = [], []
    for _ in range(D):
        v, w = [], []; keep = rng.permutation(G["Black"]); su = dict(Black=keep[:30], white=rng.permutation(G["white"])[:30]); te = np.concatenate([keep[30:], np.where(bl & (b.y == 1))[0]]); y = b.y[te]
        t = np.concatenate([rng.choice(np.where(y == g)[0], (y == g).sum()) for g in (0, 1)])
        for g in ("Black", "white"): s = b.score(b.z(su[g]), "T2", te); v.append(x.auc(y, s)); w.append(x.auc(y[t], s[t]))
        V.append((*v, v[0] - v[1])); B.append((*w, w[0] - w[1]))
    return table(which, ["Black children, AUC, set up by 30 Black", "Black children, AUC, set up by 30 white", "Black children, AUC difference"], V, B)

def job(a): f, w = a; return globals()[f](w, np.random.default_rng(x.SEED))
if __name__ == "__main__":
    with ProcessPoolExecutor() as p: R = [r for rs in p.map(job, [(f, w) for f in ("hidden", "size", "same", "who") for w in Q]) for r in rs]
    d = pd.DataFrame(R).round(4); d.to_csv(OUT, index=False)
    for r in d.itertuples(): print(f"{r.data:7}{r.what:62}{r.n:4} {r.value:7.3f} [{r.lo:.3f}, {r.hi:.3f}]")
