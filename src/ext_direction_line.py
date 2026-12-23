#!/usr/bin/env python3
# FirstWords - direction D1: a smarter flag line for the self-setup story screen (code written by Claude, 2026-12-23)
# What it does: compares three ways to set the flag line, for setup groups of 10 to 75 typical children, Canada and USA. Totals only.
# Rules: docs/PLAN_DIRECTIONS.md. All below was fixed before any score was seen. Same setups for all versions, children left out only.
#   a  the present tool: 20th percentile, counted, of the setup children's held-out scores (10 folds, as in story_screen.py)
#   b  same scores, line = mean - 0.8416 * sd of the same held-out scores (0.8416: where a bell curve has 20% below)
#   c  slopes and spreads come from ALL typical children of the OTHER country; local children set only the level of each story:
#      1. Other country, each measure: value = story level * (1 + slope * (age - 84 months)) + noise. Story names differ, so one slope
#         and one noise sd are fitted over all its stories together, each story first divided by its own level at 84 months.
#         Slope and sd are therefore shares of the level, which is what "scaled" means here. No story is matched to another by name.
#      2. Local setup: level of a story = average value / average of (1 + slope * (age - 84)), if 5 or more setup children told it.
#         z = (value - level * (1 + slope * (age - 84))) / (level * sd). Score = average over stories, then over the two measures, as in a.
#      3. Line = 0 - 0.8416 * S, S = sd of that same score among the other country's typical children, taken for every set of 1, 2 or 3
#         stories told together and averaged (as variances) over sets of the same size. The local score averages 0 by construction.
# Setup groups are even over ages; when the size does not divide, the odd places go to ages picked at random. Canada: story sets A and B,
# 400 setups each, pooled as in the earlier size script; USA: 400 setups. a and b need more than 10 setup children to give any flag.
# Pass: smallest size with both the 5th and 95th percentile of "typical flagged" inside 10% to 30%, as the "about 72" in the plan was read,
# is 40 or fewer, and at 60 the average share caught is at most 3 points below a. Both in both countries.
# Luck: spread over setups = luck of the setup group + the finite number of children judged. The second is p(1-p)/m, taken off as a variance;
# checked by the covariance of two random halves of the judged children. The pass rule uses the raw spread, not the luck-only one.
# USAGE: .venv/bin/python src/ext_direction_line.py [--check]      (results/direction_line.csv)
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from ext_story_screen_followup import left
from ext_story_screen_followup2 import sets, boot, weights
OUT = os.path.join(x.RES, "direction_line.csv"); SIZES = (10, 15, 20, 25, 30, 40, 50, 60, 75); N, Z20, REF, MIN_C = 400, .8416, 84., 5
U = ("sentence", "variety"); VER = ("a", "b", "c"); OTHER = dict(ENNI="Gillam", Gillam="ENNI")

def arrays(b):       # children x stories x 2 measures (nan = story too short), and which stories count
    return np.stack([np.column_stack([s[u] for s in b.st.values()]) for u in U], 2), np.column_stack([s["ok"] for s in b.st.values()])
def total(z):        # average over stories, then over measures; both measures exist whenever a story does
    return np.nanmean(np.nanmean(z, axis=1), axis=1)

def fits(V, ok, age, W):       # straight lines for many groups at once. W: groups x children, 0 or 1. Fewer than 10 tellings = no line
    w = W[:, :, None] * ok; a = age - REF; A = a[None, :, None]; n = w.sum(1); v = np.nan_to_num(V); n_ = np.where(n < 10, np.nan, n)
    sa = (w * A).sum(1); saa = (w * A * A).sum(1) - sa ** 2 / n_; sv = np.einsum("gks,ksu->gsu", w, v); sav = np.einsum("gks,ksu->gsu", w * A, v) - sa[..., None] * sv / n_[..., None]
    svv = np.einsum("gks,ksu->gsu", w, v * v) - sv ** 2 / n_[..., None]; b = sav / saa[..., None]; c = (sv - b * sa[..., None]) / n_[..., None]
    return b, c, np.sqrt((svv - b * sav) / (n_[..., None] - 2))

def own(V, ok, age, su, te):       # versions a and b: scores of te, and their two lines
    s = su[np.random.default_rng(0).permutation(len(su))]; W = np.ones((11, len(s))); fold = np.arange(len(s)) % 10; W[fold, np.arange(len(s))] = 0
    b, c, sd = fits(V[s], ok[s], age[s], W); z = lambda i, g: (V[i] - b[g] * (age[i] - REF)[:, None, None] - c[g]) / sd[g]
    low = total(z(te, 10)); H = z(s, fold); T = ok[te]; la, lb = np.full(len(te), np.nan), np.full(len(te), np.nan)
    for t in np.unique(T, axis=0):
        if not t.any(): continue
        h = total(H[ok[s][:, t].all(1)][:, t]); h = h[~np.isnan(h)]
        if len(h) >= 10: r = (T == t).all(1); la[r] = np.quantile(h, .2); lb[r] = h.mean() - Z20 * h.std(ddof=1)
    return low, la, lb

def lend(S):                       # step 1 and the S of step 3, from the typical children of the lending country
    Y, D, A = [], [], []; off = 0; parts = []
    for _, b, _p in S:
        V, ok = arrays(b); t = b.y == 0; V, ok, age = V[t], ok[t], b.age[t] - REF; parts.append((V, ok, age))
        for j in range(ok.shape[1]): i = ok[:, j]; Y.append(V[i, j]); A.append(age[i]); D.append(np.full(i.sum(), off)); off += 1
    Y, A, D = np.concatenate(Y), np.concatenate(A), np.concatenate(D); X = np.column_stack([D == j for j in range(off)] + [A]).astype(float)
    level = np.linalg.lstsq(X, Y, rcond=None)[0][:off]; R = Y / level[D]; co = np.linalg.lstsq(X, R, rcond=None)[0]; sd = np.sqrt(((R - X @ co) ** 2).sum(0) / (len(R) - off - 1)); slope = co[-1]
    off = 0; q = {}
    for V, ok, age in parts:
        L = level[off:off + ok.shape[1]] * co[off:off + ok.shape[1]]; off += ok.shape[1]; z = (V - L * (1 + slope * age[:, None, None])) / (L * sd)
        for k in range(1, ok.shape[1] + 1):
            for t in combinations(range(ok.shape[1]), k): i = ok[:, t].all(1); q.setdefault(k, []).append(total(z[i][:, t]).var(ddof=1))
    return slope, sd, np.sqrt([np.nan] + [np.mean(q[k]) for k in sorted(q)])

def borrowed(V, ok, age, su, te, loan):       # version c: scores of te and the line
    slope, sd, S = loan; g = 1 + slope * (age - REF)[:, None, None]; o = ok[su][:, :, None]; n = o.sum(0)
    L = np.where(n >= MIN_C, np.nansum(np.where(o, V[su], 0), 0) / np.maximum((o * g[su]).sum(0), 1e-9), np.nan)
    z = (V[te] - L * g[te]) / (L * sd); k = (~np.isnan(z[:, :, 0])).sum(1); return total(z), -Z20 * S[k]

def pick(b, rng, n):               # n typical children, even over ages
    names = sorted({str(k["stratum"]) for k, y in zip(b.kids, b.y) if not y}); q, r = divmod(n, len(names))
    if r == 0: return x.draw(b, rng, quota=q)
    su = x.draw(b, rng, quota=q + 1); st = np.array([str(b.kids[i]["stratum"]) for i in su]); more = set(rng.choice(names, r, replace=False))
    return np.concatenate([su[st == s][:q + (s in more)] for s in names])

def judge(y, sc, i=slice(None)):       # per version: flagged typical, caught, AUC
    out = []
    for low, line in sc: l, f, yy = low[i], np.where(np.isnan(low) | np.isnan(line), np.nan, low < line)[i], y[i]; out.append((np.nanmean(f[yy == 0]), np.nanmean(f[yy == 1]), x.auc(yy, l) if (~np.isnan(l)).all() else np.nan))
    return out
def scores(A, b, su, te, loan): low, la, lb = own(*A, b.age, su, te); return [(low, la), (low, lb), borrowed(*A, b.age, su, te, loan)]

def loan_for(w): return lend(sets(OTHER[w]))
def size(a):
    which, n, loan = a; rng = np.random.default_rng([x.SEED, n]); S = sets(which); AR = [arrays(b) for _, b, _p in S]; V, B, H, M = [], [], [], []
    for _ in range(N):
        v, w, h, m, wt = [], [], [], [], weights(S, rng)
        for (k, b, _p), A in zip(S, AR):
            su = pick(b, rng, n); assert len(su) == n and not b.y[su].any(); te = left(b, su); y = b.y[te]; sc = scores(A, b, su, te, loan)
            v.append(judge(y, sc)); w.append(judge(y, sc, boot(b, te, wt))); m.append((y == 0).sum()); ty = rng.permutation(np.where(y == 0)[0])
            h.append([[np.nanmean((l < c)[j]) if not np.isnan(c[j]).all() else np.nan for j in (ty[::2], ty[1::2])] for l, c in sc])
        V.append(v); B.append(w); H.append(h); M.append(m)
    V, B, H, M = np.array(V), np.array(B), np.array(H), np.array(M); R = []          # setups x story sets x versions x numbers
    def put(ver, what, value, lo=np.nan, hi=np.nan): R.append(dict(data=which, version=ver, n=n, what=what, value=value, lo=lo, hi=hi))
    mc = np.random.default_rng(1).integers(0, N, (1000, N)); inside = lambda f: ((f >= .1 - 1e-9) & (f <= .3 + 1e-9)).mean(axis=(-2, -1))
    for j, u in enumerate(VER):
        F = V[:, :, j, 0]
        if np.isnan(F).any(): put(u, "no flag possible at this size", 1.); put(u, "AUC", np.nanmean(V[:, :, j, 2])); continue
        for p in (5, 95): r = np.percentile(F[mc].reshape(1000, -1), p, axis=1); put(u, f"typical flagged, {p}th percentile of setups", np.percentile(F, p), *np.percentile(r, [2.5, 97.5]))
        put(u, "share of setups within 10 points of 20%", inside(F), *np.percentile(inside(F[mc]), [2.5, 97.5]))
        for q, w in ((0, "typical flagged, mean"), (1, "impaired caught, mean"), (2, "AUC")): put(u, w, V[:, :, j, q].mean(), *np.percentile(B[:, :, j, q].mean(1), [2.5, 97.5]))
        put(u, "impaired caught, 5th to 95th percentile of setups", np.median(V[:, :, j, 1]), *np.percentile(V[:, :, j, 1], [5, 95]))
        var = F.var(0, ddof=1); noise = (F * (1 - F) / (M - 1)).mean(0); luck = np.maximum(var - noise, 0); half = np.array([np.cov(H[:, s, j].T)[0, 1] for s in range(F.shape[1])])
        put(u, "sd over setups, raw", np.sqrt(var.mean())); put(u, "sd from finite number of judged children", np.sqrt(noise.mean())); put(u, "sd from setup luck alone", np.sqrt(luck.mean())); put(u, "sd from setup luck alone, by halves", np.sqrt(max(half.mean(), 0)))
        G = F.mean(0) + (F - F.mean(0)) * np.sqrt(luck / var); put(u, "typical flagged, setup luck alone, 5th to 95th", G.mean(), *np.percentile(G, [5, 95])); put(u, "share within 10 points of 20%, setup luck alone", inside(G))
        if j and not np.isnan(V[:, :, 0, 0]).any():
            for q, w in ((0, "typical flagged"), (1, "impaired caught"), (2, "AUC")): put(u, f"{w}, change against a", (V[:, :, j, q] - V[:, :, 0, q]).mean(), *np.percentile((B[:, :, j, q] - B[:, :, 0, q]).mean(1), [2.5, 97.5]))
    put("all", "typical children judged", M.mean()); return R

def check():          # no real comparison of versions is shown: made-up labels, invented children, and the present tool against its known numbers
    good = True; rng = np.random.default_rng(5); T = {w: sets(w) for w in OTHER}
    def say(w, v, ok): nonlocal good; good &= bool(ok); print(f"  {w}: {v} {'ok' if ok else 'FAILED'}")
    for w, S in T.items():
        loan = lend(T[OTHER[w]]); same, n_ok, base, scr, pla = True, True, [], [], []
        for k, b, _p in S:
            A = arrays(b); D = float(np.nanstd(A[0][:, :, 0])), float(np.nanstd(A[0][:, :, 1]))
            for n in (15, 25, 60, 75):
                for _ in range(4):
                    su = pick(b, rng, n); te = left(b, su); low, la, lb = own(*A, b.age, su, te); f = np.where(np.isnan(la) | np.isnan(low), np.nan, low < la)
                    same &= np.array_equal(f, b.flags(su, "T2", te), equal_nan=True) and np.allclose(low, b.score(b.z(su), "T2", te), equal_nan=True); n_ok &= len(set(su)) == n and not b.y[su].any()
            for _ in range(200):
                su = pick(b, rng, 60); te = left(b, su); y = b.y[te]; base.append(judge(y, scores(A, b, su, te, loan)[:1])[0])
                ty = te[y == 0]; fake = np.zeros(len(ty), int); fake[rng.choice(len(ty), len(ty) // 4, replace=False)] = 1; V2 = A[0].copy(); V2[ty[fake == 1]] -= np.array(D)
                scr.append(judge(fake, scores(A, b, su, ty, loan))); pla.append(judge(fake, scores((V2, A[1]), b, su, ty, loan)))
        say(f"{w}, a equals the present tool child by child", same, same); say(f"{w}, setups the right size, no repeats, typical only", n_ok, n_ok)
        m = np.nanmean(base, 0); aim = (.21, .75, .84) if w == "ENNI" else (.23, .65, .79); say(f"{w}, present tool flagged, caught, AUC (aim {aim})", m.round(3), np.all(np.abs(m - aim) < (.02, .02, .01)))
        d = np.mean(scr, 0); say(f"{w}, scrambled labels, AUC", d[:, 2].round(3), np.all(np.abs(d[:, 2] - .5) < .02)); say(f"{w}, scrambled labels, caught minus flagged", (d[:, 1] - d[:, 0]).round(3), np.all(np.abs(d[:, 1] - d[:, 0]) < .02))
        d = np.mean(pla, 0); say(f"{w}, planted problem, AUC", d[:, 2].round(3), np.all(d[:, 2] > .7))
    # invented countries where the right answer is known: same slope and spread as a share of level, other levels; lines must flag 20%
    def country(levels, m, r):
        a = r.uniform(60, 120, m); th = r.normal(size=(m, 1, 2)) * .1; V = np.array(levels) * (1 + .004 * (a - REF)[:, None, None] + th + r.normal(size=(m, 3, 2)) * .15); ok = np.ones((m, 3), bool); return V, ok, a
    class Fake: pass
    def fake(V, ok, a): b = Fake(); b.y = np.zeros(len(a), int); b.age = a; b.st = {str(j): dict(ok=ok[:, j], sentence=V[:, j, 0], variety=V[:, j, 1]) for j in range(3)}; return b
    V, ok, a = country([[7., .6], [8, .7], [9, .65]], 4000, rng); loan = lend([(None, fake(V, ok, a), None)]); V, ok, a = country([[5., .5], [6, .8], [12, .6]], 3000, rng); F = []
    for _ in range(300): i = rng.permutation(3000); F.append([r[0] for r in judge(np.r_[np.zeros(2939, int), 1], (lambda lo, la, lb, c: [(lo, la), (lo, lb), c])(*own(V, ok, a, i[:60], i[60:]), borrowed(V, ok, a, i[:60], i[60:], loan)))])
    F = np.array(F); say("invented, slope and sd recovered", (loan[0].round(4), loan[1].round(3)), np.all(np.abs(loan[0] - .004) < .0004) and np.all(np.abs(loan[1] - .1803) < .006)); say("invented, mean flagged by a, b, c (aim .20)", F.mean(0).round(3), np.all(np.abs(F.mean(0) - .2) < (.03, .02, .01))); say("invented, sd over setups shrinks a > b > c", F.std(0).round(3), F.std(0)[0] > F.std(0)[1] > F.std(0)[2])
    print("ALL PASS" if good else "A CHECK FAILED"); return good

if __name__ == "__main__":
    if "--check" in sys.argv: sys.exit(0 if check() else 1)
    with ProcessPoolExecutor(2) as p:          # nothing heavy before the workers start: starting them after it made them hang
        loans = dict(zip(OTHER, p.map(loan_for, OTHER))); R = [r for z in p.map(size, [(w, n, loans[w]) for w in OTHER for n in SIZES[::-1]]) for r in z]
    for w, (sl, sd, S) in loans.items():
        for j, u in enumerate(U): R += [dict(data=w, version="c", n=0, what=f"borrowed from {OTHER[w]}: {u} slope, share of level a month", value=sl[j]), dict(data=w, version="c", n=0, what=f"borrowed from {OTHER[w]}: {u} spread, share of level", value=sd[j])]
        R.append(dict(data=w, version="c", n=0, what=f"borrowed from {OTHER[w]}: spread of the three-story score", value=S[3]))
    d = pd.DataFrame(R); g = d.set_index(["data", "version", "n", "what"]).value; done = []
    for u in VER:
        ok = {}
        for w in OTHER:
            fit = [n for n in SIZES if g.get((w, u, n, "typical flagged, 5th percentile of setups"), -1) >= .1 - 1e-9 and g[w, u, n, "typical flagged, 95th percentile of setups"] <= .3 + 1e-9]
            steady = [n for n in SIZES if all(m in fit for m in SIZES if m >= n)]; drop = g[w, u, 60, "impaired caught, change against a"] if u != "a" else 0.
            done += [dict(data=w, version=u, n=0, what="smallest size that fits (99 = none up to 75)", value=min(fit, default=99)), dict(data=w, version=u, n=0, what="smallest size from which all larger fit too (99 = none)", value=min(steady, default=99))]
            ok[w] = min(fit, default=99) <= 40 and drop >= -.03
        done.append(dict(data="both", version=u, n=0, what="passes the rule in Canada and USA (1 = yes)", value=float(all(ok.values()))))
    d = pd.concat([d, pd.DataFrame(done)]).sort_values(["data", "version", "n"], kind="stable").round(4); d.to_csv(OUT, index=False)
    for r in d.itertuples(): print(f"{r.data:7}{r.version:4}{r.n:3} {r.what:62}{r.value:8.4f}" + (f" [{r.lo:.3f}, {r.hi:.3f}]" if r.lo == r.lo else ""))
