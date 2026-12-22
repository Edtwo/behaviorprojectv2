#!/usr/bin/env python3
# FirstWords - what does the self-setup story screen mean in a school? (code written by Claude, 2026-12-22)
# Follow-up questions raised after the locked Russian test, on Canadian (ENNI) and American (Gillam) children already analysed.
# They describe the tool; none of them is a new test, and nothing here touches the Russian children. Totals only.
#   school    of 100 children with 7 impaired: flagged, found, missed, share of flags that are right
#   simple    is two measures better than one? sentence length alone, word variety alone
#   size      sorting by the size of the setup group
#   story     one story only, which is what the web page uses; and how well two single stories agree
#   count     one, two, three or six stories: how much does each child need to say?
#   three     Canada: the tool and the trained screen on the same three stories
#   ages      only ages 7-8, the ages of the Russian test: is that age range harder in English too?
#   own       USA: typical Black children compared with a setup made only of Black children, and the same for white children
# USAGE: .venv/bin/python src/ext_story_screen_followup.py      (a minute or two; results/story_screen_followup.csv)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from scipy.stats import spearmanr
OUT = os.path.join(x.RES, "story_screen_followup.csv"); Q = dict(ENNI=10, Gillam=12); D = 200; BASE = .07
iv = lambda v: np.nanpercentile(v, [2.5, 97.5])

def left(b, su, keep=None): return np.where(~np.isin(b.id, b.id[su]) & b.scorable & (True if keep is None else keep))[0]
def again(b, te, rng):        # the test children drawn again, by child
    kids, inv = np.unique(b.id[te], return_inverse=True); n = np.bincount(rng.integers(0, len(kids), len(kids)), minlength=len(kids))[inv]; return np.repeat(np.arange(len(te)), n)
def row(data, what, n, v, boot): lo, hi = iv(boot); return dict(data=data, what=what, n=n, value=np.nanmean(v), lo=lo, hi=hi)

def school(which, k, b, rng, tag="", version="T2"):
    V, B = [], []
    for _ in range(D):
        su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; f = b.flags(su, version, te); t = again(b, te, rng); s = b.score(b.z(su), version, te)
        for out, i in ((V, np.arange(len(te))), (B, t)):
            c, a = np.nanmean(f[i][y[i] == 1]), np.nanmean(f[i][y[i] == 0]); found, false = 100 * BASE * c, 100 * (1 - BASE) * a
            out.append((x.auc(y[i], s[i]), c, a, found, false, found / (found + false), (1 - BASE) * (1 - a) / ((1 - BASE) * (1 - a) + BASE * (1 - c))))
    V, B = np.array(V), np.array(B)
    return [row(which, tag + n, 60, V[:, j], B[:, j]) for j, n in enumerate(("AUC", "impaired caught", "typical flagged", "per 100: impaired found", "per 100: typical flagged", "share of flags that are right", "share of no-flags that are right"))]

def simple(which, k, b, rng):
    V, B = [], []; W = ("T2", "sentence", "variety")
    for _ in range(600):
        su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; Z = b.z(su); t = again(b, te, rng); S = [b.score(Z, w, te) for w in W]
        V.append([x.auc(y, s) for s in S]); B.append([x.auc(y[t], s[t]) for s in S])
    V, B = np.array(V), np.array(B); R = [row(which, f"AUC, {n}", 60, V[:, j], B[:, j]) for j, n in enumerate(("both measures", "sentence length alone", "word variety alone"))]
    return R + [row(which, f"AUC gain of both over {n} alone", 60, V[:, 0] - V[:, j], B[:, 0] - B[:, j]) for j, n in ((1, "sentence length"), (2, "word variety"))]

def size(which, k, b, rng):
    R, S = [], len({c["stratum"] for c in k if not c["y"]})
    for q in (2, 4, 6, 8, 10, 12, 15):
        v = []
        for _ in range(300):
            su = x.draw(b, rng, quota=q)
            if len(su) < q * S: break
            te = left(b, su); v.append(x.auc(b.y[te], b.score(b.z(su), "T2", te)))
        if len(v) == 300: R.append(dict(data=which, what="AUC by setup size (range: 9 in 10 groups)", n=q * S, value=np.mean(v), lo=np.percentile(v, 5), hi=np.percentile(v, 95)))
    return R

def story(which, k, b, rng):
    R, names = [], list(b.st); one = []
    for n in names:                       # every child judged on this story alone
        kk = [dict(c, stories={n: c["stories"].get(n, [])}) for c in k]; bb = x.Bank(kk); one.append(school(which, kk, bb, rng, f"one story ({n}): "))
    R += [r for o in one for r in o]
    for j in range(7): R.append(dict(data=which, what="one story, average of the stories: " + one[0][j]["what"].split(": ", 1)[1], n=60, value=np.mean([o[j]["value"] for o in one]), lo=min(o[j]["value"] for o in one), hi=max(o[j]["value"] for o in one)))
    r = []                                # do two single stories put the children left out in the same order?
    for _ in range(D):
        su = x.draw(b, rng, quota=Q[which]); te = left(b, su, b.y == 0); Z = b.z(su); s = [b.score(Z, "T2", te, [j]) for j in range(len(names))]
        r.append(np.mean([spearmanr(s[i], s[j], nan_policy="omit")[0] for i in range(len(names)) for j in range(i)]))
    return R + [dict(data=which, what="two single stories agree, typical children (rank correlation)", n=60, value=np.mean(r), lo=np.percentile(r, 5), hi=np.percentile(r, 95))]

def count(which, k, b, rng):
    from itertools import combinations
    n = list(b.st); trio = [n[:3], n[3:]] if which == "ENNI" else [n]       # Canada: a set of three is A or B, as told
    T = {m: [c for t in trio for c in combinations(t, m)] for m in (1, 2, 3)}; R = []
    if which == "ENNI": T[6] = [tuple(n)]
    for m, sets in T.items():
        V, B = [], []
        B_ = []                                  # only children with a scorable telling of every story in the set
        for c in sets: full = [i for i in range(len(k)) if all(b.st[s]["ok"][i] for s in c)]; B_.append(x.Bank([dict(k[i], stories={s: k[i]["stories"][s] for s in c}) for i in full]))
        for _ in range(D):
            v, w = [], []
            seed = rng.integers(1 << 31)
            for bb in B_:                        # the same children drawn again whichever stories are used
                su = x.draw(bb, rng, quota=Q[which]); te = left(bb, su); y = bb.y[te]; f = bb.flags(su, "T2", te); s = bb.score(bb.z(su), "T2", te); w_ = np.random.default_rng(seed).poisson(1, 9999)
                ids = np.unique(b.id, return_inverse=True); pos = dict(zip(ids[0], range(len(ids[0])))); t = np.repeat(np.arange(len(te)), [w_[pos[i]] for i in bb.id[te]])
                for out, i in ((v, np.arange(len(te))), (w, t)):
                    c, a = np.nanmean(f[i][y[i] == 1]), np.nanmean(f[i][y[i] == 0]); hit, false = 100 * BASE * c, 100 * (1 - BASE) * a
                    out.append((x.auc(y[i], s[i]), c, a, hit, false, hit / (hit + false)))
            V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
        V, B = np.array(V), np.array(B); R += [row(which, f"{m} stories: {l}", int(np.mean([len(q.y) for q in B_])), V[:, j], B[:, j]) for j, l in enumerate(("AUC", "impaired caught", "typical flagged", "per 100: impaired found", "per 100: typical flagged", "share of flags that are right"))]
    return R

def three(which, k, b, rng):      # Canada: tool and trained screen on the same three stories, trained screen learned from three stories too
    if which != "ENNI": return []
    V, B = [], []; sets = []
    for c in (("A1", "A2", "A3"), ("B1", "B2", "B3")):
        kk = [dict(q, stories={n: q["stories"][n] for n in c}) for i, q in enumerate(k) if all(b.st[n]["ok"][i] for n in c)]; sets.append((x.Bank(kk), x.present(kk, home=True)))
    ids = {i: j for j, i in enumerate(np.unique(b.id))}
    for _ in range(600):
        v, w = [], []; m = rng.poisson(1, len(ids))
        for bb, P in sets:
            su = x.draw(bb, rng, quota=Q[which]); te = left(bb, su); y = bb.y[te]; s = bb.score(bb.z(su), "T2", te); t = np.repeat(np.arange(len(te)), [m[ids[i]] for i in bb.id[te]])
            v.append((x.auc(y, s), x.auc(y, P[te]))); w.append((x.auc(y[t], s[t]), x.auc(y[t], P[te][t])))
        v, w = np.mean(v, 0), np.mean(w, 0); V.append((*v, v[0] - v[1])); B.append((*w, w[0] - w[1]))
    V, B = np.array(V), np.array(B); return [row(which, "3 stories, " + n, 334, V[:, j], B[:, j]) for j, n in enumerate(("tool AUC", "trained screen AUC", "AUC difference"))]

def ages(which, k, b, rng):
    V, B = [], []; keep = (b.age >= 84) & (b.age < 108)
    for _ in range(600):
        su = x.draw(b, rng, quota=Q[which]); te = left(b, su, keep); y = b.y[te]; s = b.score(b.z(su), "T2", te); t = again(b, te, rng); V.append(x.auc(y, s)); B.append(x.auc(y[t], s[t]))
    return [row(which, "AUC, ages 7-8 only", int(np.mean(keep & b.scorable) * len(k)), V, B)]

def own(which, k, b, rng):
    if which != "Gillam": return []
    eth = np.array([c["eth"] for c in k], object); G = dict(Black="African American", white="European American"); I = {g: np.where((eth == e) & b.scorable)[0] for g, e in G.items()}; H = {}
    typ = {g: i[b.y[i] == 0] for g, i in I.items()}; ill = {g: i[b.y[i] == 1] for g, i in I.items()}; R = []
    for su_g in G:                        # 30 typical children of one group set it up; everyone else is judged
        for g in G: H[su_g, g] = (np.zeros(len(k)), np.zeros(len(k)))
        for _ in range(400):
            su = rng.permutation(typ[su_g])[:30]
            for g in G: te = np.setdiff1d(I[g], su); f = b.flags(su, "T2", te); ok = ~np.isnan(f); H[su_g, g][0][te[ok]] += f[ok]; H[su_g, g][1][te[ok]] += 1
    for (s, g), (h, n) in H.items():
        for who, i in (("typical flagged", typ[g]), ("impaired caught", ill[g])):
            v = (h / np.maximum(n, 1))[i[n[i] > 0]]; R.append(row(which, f"setup of 30 {s} children: {g} {who}", len(v), v, [rng.choice(v, len(v)).mean() for _ in range(2000)]))
    return R

def job(a):
    f, w = a; k = x.english(w); return globals()[f](w, k, x.Bank(k), np.random.default_rng(x.SEED))
if __name__ == "__main__":
    J = [(f, w) for f in ("three", "count", "story", "own", "school", "simple", "size", "ages") for w in Q]
    with ProcessPoolExecutor() as p: R = [r for rs in p.map(job, J) for r in rs]
    d = pd.DataFrame(R).round(4); d.to_csv(OUT, index=False)
    for r in d.itertuples(): print(f"{r.data:7}{r.what:75}{r.n:5} {r.value:8.3f} [{r.lo:.3f}, {r.hi:.3f}]")
