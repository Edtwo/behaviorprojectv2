#!/usr/bin/env python3
# FirstWords - direction D2, second look (code written by Claude, 2026-12-23)
# Does asking only the flagged children for more stories, and keeping the flag only if they are low again, beat the one-time tool?
# Plan and keep-or-drop rule: docs/PLAN_DIRECTIONS.md (D2). English development data only (ENNI = Canada, Gillam = USA). Totals only.
#
# FIXED BEFORE ANY SCORE WAS SEEN (nothing below was changed after the run):
#   Tool: T2 (sentence length and word variety), 60 typical setup children, own line = held-out 20th percentile.
#   Children: only those with a scorable telling of every story the version uses, so both tools judge the same children.
#   V1 "one story, then two"
#       Canada: a set of three is A or B, as in sets() of ext_story_screen_followup2.py, results averaged over the two sets.
#               First look = first story of the set (A1 or B1). Second look = the other two (A2+A3 or B2+B3).
#       USA:    first look = McDonalds, second look = Late + Aliens.
#       One-time tool compared with: the same three stories at once.
#   V2 "three stories, then three more" (Canada only, the USA has three stories in all, so for the USA V2 is V1)
#       First look = full A set, second look = full B set; and the other way round; the two orders averaged.
#       One-time tool compared with: the three first-look stories at once.
#   Lines: each look has its own line, the held-out 20th percentile of ALL setup children on that look's stories
#       (the second-look line is not recalculated among children flagged first).
#   Flag at the end = below the line at the first look AND below the line at the second look.
#   Setups: 200 random groups of 60 typical children, the same group for both tools; scored on the children left out.
#   Intervals: children drawn again (the same weights in every set), 2.5 to 97.5 percent.
#   KEEP rule (plan): typical flagged falls by at least 7 points AND impaired caught falls by no more than 3 points,
#       on the averages, in BOTH countries for the same version (V2 pairs Canada V2 with USA V1). Otherwise DROP.
#   Fair comparison, reported whatever the rule says: needing two flags lowers both kinds of flags by itself, so the
#       one-time tool is also given a line moved until it flags the same share of the typical test children, and we
#       report how many impaired children that catches. Also the average number of stories a child tells.
#   Bug tests (--check) use scrambled labels, a planted signal, and the known baseline. They never print the comparison.
# USAGE: .venv/bin/python src/ext_direction_retest.py --check     then once     .venv/bin/python src/ext_direction_retest.py
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from ext_story_screen_followup import Q, left, row, BASE
from ext_story_screen_followup2 import sets, boot, weights
OUT = os.path.join(x.RES, "direction_retest.csv"); D = 200; TOOL = "T2"
NAMES = ("one-time: AUC", "one-time: impaired caught", "one-time: typical flagged", "first look: impaired caught", "first look: typical flagged",
         "second look: impaired caught", "second look: typical flagged", "fall in typical flagged (one-time minus second look)",
         "fall in impaired caught (one-time minus second look)", "one-time, line moved to the same typical flagged: impaired caught",
         "second look minus moved line: impaired caught", "stories told, typical child", "stories told, impaired child", "stories told, average at 7 impaired in 100")

def cut(k, names):       # the same children with only these stories
    return x.Bank([dict(c, stories={n: c["stories"][n] for n in names}) for c in k])
def looks(k, base, first, second):
    b = x.Bank(k); kk = [c for i, c in enumerate(k) if all(n in b.st and b.st[n]["ok"][i] for n in set(base) | set(first) | set(second))]
    B0 = cut(kk, base); return dict(kids=kk, base=B0, first=B0 if tuple(first) == tuple(base) else cut(kk, first), second=cut(kk, second), nf=len(first), ns=len(second))
def plans(which):
    k = x.english(which)
    if which != "ENNI": t = ("McDonalds", "Late", "Aliens"); return {"V1": [looks(k, t, t[:1], t[1:])]}
    A, B = ("A1", "A2", "A3"), ("B1", "B2", "B3")
    return {"V1": [looks(k, t, t[:1], t[1:]) for t in (A, B)], "V2": [looks(k, A, A, B), looks(k, B, B, A)]}

def stats(y, s0, f0, f1, f2, nf, ns):
    m = lambda f, c: np.nanmean(f[y == c]); ff = f1 * f2; c0, a0, c1, a1, c2, a2 = m(f0, 1), m(f0, 0), m(f1, 1), m(f1, 0), m(ff, 1), m(ff, 0)
    cm = x.caught(y, s0, share=a2); st, si = nf + ns * a1, nf + ns * c1
    return (x.auc(y, s0), c0, a0, c1, a1, c2, a2, a0 - a2, c0 - c2, cm, c2 - cm, st, si, (1 - BASE) * st + BASE * si)
def evaluate(which, S, rng, n=D, scramble=False):
    V, B = [], []
    for _ in range(n):
        v, w = [], []; m = weights([(None, p["base"], None) for p in S], rng)
        for p in S:
            b = p["base"]; su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]
            if scramble: y = rng.permutation(y)
            s0 = b.score(b.z(su), TOOL, te); f0 = b.flags(su, TOOL, te); f1 = f0 if p["first"] is b else p["first"].flags(su, TOOL, te); f2 = p["second"].flags(su, TOOL, te)
            for out, i in ((v, np.arange(len(te))), (w, boot(b, te, m))): out.append(stats(y[i], s0[i], f0[i], f1[i], f2[i], p["nf"], p["ns"]))
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    return np.array(V), np.array(B)

def run(which):
    R = []; rng = np.random.default_rng(x.SEED)
    for ver, S in plans(which).items():
        V, B = evaluate(which, S, rng); n = int(np.mean([len(p["kids"]) for p in S]))
        R += [dict(row(which, a, n, V[:, j], B[:, j]), version=ver) for j, a in enumerate(NAMES)]
    return R

# ------------------------------------------------------------------ bug tests: no real comparison is printed here
def plant(p, rng, where):      # typical children only; 15% get a made-up problem in the stories named in `where`
    kk = [c for c in p["kids"] if c["y"] == 0]; fake = rng.random(len(kk)) < .15; q = dict(p, kids=kk)
    for key in ("base", "first", "second"):
        names = list(p[key].st); b = cut(kk, names); b.y = fake.astype(int)
        for n in names:
            if n in where:
                for u in ("sentence", "variety"): b.st[n][u] = b.st[n][u] - fake * 3 * np.nanstd(b.st[n][u])
        q[key] = b
    return q
def check(which):
    rng = np.random.default_rng(1); out = [f"--- {which}"]; P = plans(which); k = x.english(which)
    out.append(f"children with a scorable story: {int(x.Bank(k).scorable.sum())}; used per version (all stories scorable): " + ", ".join(f"{v} {[len(p['kids']) for p in S]}" for v, S in P.items()))
    V = []; S0 = sets(which)                 # 1. the known baseline, on the same children as the earlier scripts
    for _ in range(60):
        v = []
        for kk, b, _p in S0: su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; f = b.flags(su, TOOL, te); v.append((x.auc(y, b.score(b.z(su), TOOL, te)), np.nanmean(f[y == 1]), np.nanmean(f[y == 0])))
        V.append(np.mean(v, 0))
    out.append("baseline as in earlier scripts (AUC, caught, flagged): " + " ".join(f"{a:.3f}" for a in np.mean(V, 0)))
    for ver, S in P.items():
        p = S[0]; b = p["base"]; su = x.draw(b, rng, quota=Q[which]); te = left(b, su)      # 2. the cut banks give the same scores as the whole bank
        w = x.Bank(p["kids"]); c = p["second"]; j = [list(w.st).index(n) for n in c.st]; d = np.nanmax(np.abs(w.score(w.z(su), "sentence", te, j) - c.score(c.z(su), "sentence", te)))
        out.append(f"{ver}: sentence z on the second-look stories, whole bank against cut bank, largest difference {d:.2e}")
        V, _ = evaluate(which, S, rng, 40, scramble=True)                                  # 3. scrambled labels
        g = V.mean(0); out.append(f"{ver} scrambled labels: AUC {g[0]:.3f} (want .5); one-time caught {g[1]:.3f} flagged {g[2]:.3f}; second look caught {g[5]:.3f} flagged {g[6]:.3f} (want caught = flagged)")
        for label, where in (("every story", lambda q: set(q["base"].st) | set(q["second"].st)), ("first-look stories only", lambda q: set(q["first"].st))):   # 4. planted signal
            V, _ = evaluate(which, [plant(q, rng, where(q)) for q in S], rng, 20); g = V.mean(0)
            out.append(f"{ver} planted in {label}: AUC {g[0]:.3f}; one-time caught {g[1]:.3f}; first look caught {g[3]:.3f}; second look caught {g[5]:.3f} flagged {g[6]:.3f}; moved line caught {g[9]:.3f}; stories typical {g[11]:.2f} planted {g[12]:.2f}")
    return "\n".join(out)

if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        if "--check" in sys.argv: print("\n".join(pool.map(check, Q))); sys.exit(0)
        R = [r for rs in pool.map(run, Q) for r in rs]
    d = pd.DataFrame(R)[["data", "version", "what", "n", "value", "lo", "hi"]]; g = lambda c, v, w: float(d[(d.data == c) & (d.version == v) & (d.what == w)].value.iloc[0]); extra = []
    for ver, us in (("V1", "V1"), ("V2", "V1")):
        ok = {c: (g(c, v, NAMES[7]) >= .07, g(c, v, NAMES[8]) <= .03, g(c, v, NAMES[10]) > 0) for c, v in (("ENNI", ver), ("Gillam", us))}
        extra.append(dict(data="both", version=ver, what="rule met in both countries (1 yes, 0 no)", n=2, value=float(all(a and b for a, b, _ in ok.values()))))
        extra.append(dict(data="both", version=ver, what="beats the moved line in both countries (1 yes, 0 no)", n=2, value=float(all(c for _, _, c in ok.values()))))
    d = pd.concat([d, pd.DataFrame(extra)]).round(4); d.to_csv(OUT, index=False)
    for r in d.itertuples(): print(f"{r.data:7}{r.version:3}{r.what:68}{r.n:5} {r.value:7.3f} [{r.lo:.3f}, {r.hi:.3f}]")
    print("VERDICT:", "KEEP" if any(e["value"] == 1 for e in extra[::2]) else "DROP")
