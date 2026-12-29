#!/usr/bin/env python3
# FirstWords - follow-up checks four judges asked for (code written by Claude, 2026-12-23).
# CHECKED AFTERWARDS: these describe children already scored. No pass mark, not in the test tally, detector unchanged.
#   1 every flag line in every place (one detector, trained in Canada; Canadian children scored by models that never saw them)
#   2 how many local typical children a steady line needs, three ways to set it, written down before running:
#       plain  the 80th percentile of the local group
#       shift  the home line, moved by (local average - home average)
#       scale  local average + the home line's distance from the home average in home spreads x local spread
#   3 the US children left out of the fixed test because they were in between
#   4 is the match between the two US lines real? ranges, ages 5 to 8 only, a detector trained in the USA, and what makes the scores differ
#   5 the old way against ours (asked for by a fifth to eighth judge; written down before running, reported whichever way it goes):
#       old    words per sentence against 60 local typical children of the same age, nothing else (Miller & Chapman, 1981, suggest local norms)
#       both   the same with word variety added, the two distances averaged (our 60-child version)
#       ours   the detector, its line reset on the same 60 children
#     same random groups of 60 for all three, flag line = the most problem-like fifth of the 60, the 60 left out of scoring
#   6 which measure moves the line: typical children flagged by Canada's line when one measure is put back to the Canadian level for that age
#   7 flags among ALL children without a clear problem (typical plus in between), for the picture of 100 children
# Totals only; never prints a child's words, ID or birthdate.
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
import poster_figures_detector as pd_; os.chdir(pd_.ROOT); OUT = "results/detector_followups.csv"
C = pd_.C; SIZES = (10, 20, 30, 40, 60, 100, 150)

def three_ways(job):
    """Mean over random groups of 60: sorting score, caught, flagged; and 95% ranges for ours minus old (children resampled too)."""
    place, X, y, sc_, extra = job; r = np.random.default_rng(60); ty_, il = np.flatnonzero(y == 0), np.flatnonzero(y == 1); age, W = X[:, 0], X[:, 1:]; Q, D = [], []
    for g in range(2000):
        p = r.permutation(ty_); k, rest = p[:60], p[60:]; z = []
        for j in range(2): b1, b0 = np.polyfit(age[k], W[k, j], 1); e = W[:, j] - b1 * age - b0; z.append(-e / e[k].std(ddof=2))
        i1, i0 = r.choice(il, len(il)), r.choice(rest, len(rest)); q, d = [], []
        for v in (z[0], (z[0] + z[1]) / 2, sc_):
            c = np.quantile(v[k], .8); f = lambda a, b: [pd_.auc(np.r_[np.ones(len(a)), np.zeros(len(b))], np.r_[v[a], v[b]]), (v[a] > c).mean(), (v[b] > c).mean()]
            q.append(f(il, rest) + ([(v[extra] > c).mean(), (v[np.r_[rest, extra]] > c).mean()] if len(extra) else [np.nan] * 2)); d.append(f(i1, i0))
        Q.append(q); D.append(np.array(d)[2] - np.array(d)[0])
    return place, np.mean(Q, 0), np.percentile(D, [2.5, 97.5], axis=0)

def all_new(_):
    import ext_fresh_us as f
    E, LEX, FIN = f.old_children(); return f.new_children(LEX, FIN)          # y = -1 marks the in-between children

def steady(job):
    """9 in 10 groups of k local typical children: share of the OTHER typical children flagged, and caught."""
    place, t, i, home = job; r = np.random.default_rng(2026); hm, hs, hl = home.mean(), home.std(ddof=1), np.quantile(home, .8); R = []
    for k in SIZES:
        if len(t) - k < 60: continue
        q = {w: [] for w in ("plain", "shift", "scale")}
        for _ in range(4000):
            p = r.permutation(t); a, b = p[:k], p[k:]; m, s = a.mean(), a.std(ddof=1)
            for w, c in (("plain", np.quantile(a, .8)), ("shift", hl + m - hm), ("scale", m + (hl - hm) / hs * s)): q[w].append(((b > c).mean(), (i > c).mean()))
        for w, v in q.items():
            v = np.array(v); lo, hi = np.percentile(v[:, 0], [5, 95])
            R.append(dict(part="steady", place=place, how=w, k=k, flagged=v[:, 0].mean(), lo=lo, hi=hi, off=np.abs(v[:, 0] - .2).mean(), near=(np.abs(v[:, 0] - .2) <= .10).mean(), caught=v[:, 1].mean()))
    return R

if __name__ == "__main__":
    import ext_fresh_us as f
    with ProcessPoolExecutor(3) as ex:
        a, b, c = ex.submit(pd_.load, "canada"), ex.submit(pd_.load, "usa"), ex.submit(all_new, 0); ca, us, al = a.result(), b.result(), c.result()
        new = al[al.y >= 0].reset_index(drop=True); m = f.mk().fit(ca[C], ca.y); u = f.mk().fit(us[C], us.y); sc = lambda k, d: k.decision_function(d[C])
        o, ou = ex.map(pd_.left_out, (ca, us), (C, C)); S = {"Canada": (ca, o), "USA, first lab": (us, sc(m, us)), "USA, new children": (new, sc(m, new))}; R = []
        assert abs(pd_.auc(new.y.to_numpy(), S["USA, new children"][1]) - .7398) < .0005, "must match the locked run"
        ty = {k: s[(d.y == 0).to_numpy()] for k, (d, s) in S.items()}; ill = {k: s[(d.y == 1).to_numpy()] for k, (d, s) in S.items()}
        print("1. Typical children flagged / language problem caught, when the line comes from ...\n" + " " * 26 + "".join(f"{k:>22s}" for k in S))
        for to in S:
            q = []
            for fr in S: c = np.quantile(ty[fr], .8); x, z = (ty[to] > c).mean(), (ill[to] > c).mean(); q.append(f"{x:.0%} / {z:.0%}"); R.append(dict(part="grid", place=to, how="line from " + fr, flagged=x, caught=z))
            print(f"   children in {to:18s}" + "".join(f"{x:>18s}" for x in q))
        print("   typical children's average score (home spread = 1):", {k: round(float((v.mean() - ty["Canada"].mean()) / ty["Canada"].std()), 2) for k, v in ty.items()}, "| spread:", {k: round(float(v.std() / ty["Canada"].std()), 2) for k, v in ty.items()})
        jobs = [("USA, first lab", ty["USA, first lab"], ill["USA, first lab"], ty["Canada"]), ("USA, new children", ty["USA, new children"], ill["USA, new children"], ty["Canada"])]
        su = sc(u, ca); jobs.append(("Canada, from the USA", su[(ca.y == 0).to_numpy()], su[(ca.y == 1).to_numpy()], ou[(us.y == 0).to_numpy()])); st = [r for q in ex.map(steady, jobs) for r in q]; R += st
    t = pd.DataFrame(st); pd.set_option("display.width", 220)
    print("\n2. Typical children flagged, 9 in 10 groups (aim 20%) | near = share of groups within 10 points of 20%")
    for p, g in t.groupby("place", sort=False):
        print("  ", p)
        for k, h in g.groupby("k"): print(f"     {k:4d}  " + "   ".join(f"{r.how}: {r.flagged:.0%} ({r.lo:.0%} to {r.hi:.0%}) near {r.near:.0%} caught {r.caught:.0%}" for r in h.itertuples()))
    mid = al[al.y < 0]; s = sc(m, mid); c = np.quantile(ty["USA, new children"], .8); h = lambda x: f"{(x > c).mean():.0%} of {len(x)}"
    print(f"\n3. In-between US children: {len(mid)} (tested: {len(new)}). Line reset on all the typical ones; share flagged:")
    low = mid.oral <= 85; why = np.where(mid.oral.isna(), "no test score", np.where(low, "low score, no plan or concern on record", "score fine, plan or concern (or not recorded)"))
    for n, x in [("typical", ty["USA, new children"]), ("in between, all", s)] + [("   " + w, s[why == w]) for w in sorted(set(why))] + [("language problem", ill["USA, new children"])]: print(f"     {n:50s} flagged {h(x)}"); R.append(dict(part="between", place="USA, new children", how=n.strip(), k=len(x), flagged=(x > c).mean()))
    z = al[al.oral.notna()]; sz = sc(m, z); y = (z.oral <= 85).astype(int).to_numpy(); r = np.random.default_rng(0); q = [pd_.auc(y[i], sz[i]) for i in (r.integers(0, len(y), len(y)) for _ in range(2000))]
    from scipy.stats import spearmanr
    print(f"   nobody left out, low test score against everyone else ({y.sum()} of {len(y)}): AUC {pd_.auc(y, sz):.3f} [{np.percentile(q, 2.5):.2f}, {np.percentile(q, 97.5):.2f}] | flagged: low score {(sz[y == 1] > c).mean():.0%}, others {(sz[y == 0] > c).mean():.0%} | detector score against test score, rank correlation {spearmanr(sz, z.oral)[0]:.2f}")
    R.append(dict(part="between", place="USA, new children", how="nobody left out: AUC for a low test score", k=len(y), flagged=pd_.auc(y, sz), lo=np.percentile(q, 2.5), hi=np.percentile(q, 97.5)))
    print("\n4. The same lines again, with ranges (typical children flagged)"); r = np.random.default_rng(0); B = {"Canada": su, "USA, first lab": ou, "USA, new children": sc(u, new)}
    for n, X, lo, hi in (("trained in Canada", {k: v[1] for k, v in S.items()}, 0, 999), ("trained in Canada, ages 5 to 8", {k: v[1] for k, v in S.items()}, 60, 107), ("trained in the USA", B, 0, 999)):
        T = {k: X[k][((S[k][0].y == 0) & S[k][0].age.between(lo, hi)).to_numpy()] for k in S}
        for a_ in T:
            for b_ in T:
                if a_ == b_: continue
                v = [(r.choice(T[b_], len(T[b_])) > np.quantile(r.choice(T[a_], len(T[a_])), .8)).mean() for _ in range(2000)]; x = (T[b_] > np.quantile(T[a_], .8)).mean(); q = np.percentile(v, [2.5, 97.5])
                print(f"   {n:32s} line from {a_:18s} on {b_:18s} {x:.0%} [{q[0]:.0%}, {q[1]:.0%}]"); R.append(dict(part="grid check: " + n, place=b_, how="line from " + a_, k=len(T[b_]), flagged=x, lo=q[0], hi=q[1]))
    for w in ("mluw", "mattr50"):                               # typical children against typical Canadians of the same age
        t0 = ca[ca.y == 0]; b1, b0 = np.polyfit(t0.age, t0[w], 1); sd = np.std(t0[w] - b1 * t0.age - b0)
        for k in S: v = float(((S[k][0][w] - b1 * S[k][0].age - b0) / sd)[S[k][0].y == 0].mean()); R.append(dict(part="why", place=k, how=w, flagged=v)); print(f"   {w:8s} typical children in {k:18s} {v:+.2f} Canadian spreads from typical Canadians of their age")
    line = np.quantile(ty["Canada"], .8); e = np.arange(-9, 6.01, .25)                                    # counts only, for the flag line picture
    pd.DataFrame([dict(group=k, left=a_, count=int(n_)) for k, v in (("Canada, typical", ty["Canada"]), ("Canada, DLD", ill["Canada"]), ("USA, typical", ty["USA, new children"])) for a_, n_ in zip(e[:-1], np.histogram(np.clip(v - line, -8.99, 5.99), e)[0])]).to_csv("results/detector_flagline_counts.csv", index=False)
    print("\n5. The old way against ours, same 60 local typical children (mean of 2,000 random groups)"); A3 = ["age", "mluw", "mattr50"]; full = pd.concat([new, mid], ignore_index=True)
    J = [("USA, new children", full[A3].to_numpy(float), full.y.to_numpy(), sc(m, full), np.flatnonzero(full.y < 0)), ("USA, first lab", us[A3].to_numpy(float), us.y.to_numpy(), S["USA, first lab"][1], np.array([], int)), ("Canada, from the USA", ca[A3].to_numpy(float), ca.y.to_numpy(), su, np.array([], int))]
    with ProcessPoolExecutor(3) as ex: G3 = list(ex.map(three_ways, J))
    for place, q, d in G3:
        print("  ", place)
        for n, v in zip(("old: sentence length only", "both measures, 60 children only", "ours: detector, line reset"), q): print(f"     {n:32s} AUC {v[0]:.3f}  caught {v[1]:.1%}  typical flagged {v[2]:.1%}" + ("" if np.isnan(v[3]) else f"  in between flagged {v[3]:.1%}  all without a clear problem {v[4]:.1%}")); R.append(dict(part="three ways", place=place, how=n, k=60, flagged=v[2], caught=v[1], auc=v[0], between=v[3], others=v[4]))
        for n, j in (("AUC", 0), ("caught", 1), ("typical flagged", 2)): print(f"     ours minus old, {n:16s} {q[2][j] - q[0][j]:+.3f} [{d[0][j]:+.3f}, {d[1][j]:+.3f}]"); R.append(dict(part="ours minus old", place=place, how=n, k=60, flagged=q[2][j] - q[0][j], lo=d[0][j], hi=d[1][j]))
    lx = {w: -np.polyval(np.polyfit(z.age, z[w], 1), z.age) + z[w] for w in ("mluw", "mattr50")}; zo = z.oral <= 85
    print("   nobody left out (559), sentence length for age alone:", round(pd_.auc(zo.astype(int).to_numpy(), -lx["mluw"].to_numpy()), 3), "| ours", round(pd_.auc(y, sz), 3))
    print("\n6. Typical children flagged by Canada's line when one measure is put back to the Canadian level for that age"); t0 = ca[ca.y == 0]
    for k in ("USA, first lab", "USA, new children"):
        d = S[k][0][S[k][0].y == 0].copy(); fl = lambda q: (m.decision_function(q[C]) > line).mean(); fix = {}
        for w in ("mluw", "mattr50"): fix[w] = d[w] - np.polyval(np.polyfit(d.age, d[w], 1), d.age) + np.polyval(np.polyfit(t0.age, t0[w], 1), d.age)
        v = dict(unchanged=fl(d), sentence_length=fl(d.assign(mluw=fix["mluw"])), word_variety=fl(d.assign(mattr50=fix["mattr50"])), both=fl(d.assign(**fix))); print(f"   {k:20s}", {a_: f"{b_:.1%}" for a_, b_ in v.items()}); R += [dict(part="what moves the line", place=k, how=a_, flagged=b_) for a_, b_ in v.items()]
    pd.DataFrame(R).round(4).to_csv(OUT, index=False); print("saved", OUT)
