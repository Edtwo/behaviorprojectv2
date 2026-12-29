#!/usr/bin/env python3
# FirstWords - two one-time tests of the 60-child tool. (code written by Claude) Plan: docs/PLAN_TEENS_AND_AGES.md. Totals only.
#   --check      bug tests: shuffled labels for the teens, already-analysed typical children for the age test
#   --run-teens  test A, once       --run-ages  test B, once
import os, sys, re, glob
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np, pandas as pd
import ext_story_screen as x, story_screen as ss

D, T = 200, 10
OUT_A, OUT_B = (os.path.join(x.RES, f) for f in ("teens_uk.csv", "ages_even.csv"))
FRESH = {"Croatian": ("Croatian-TKH", 60), "Mandarin": ("Chinese-Chang1", 60), "Hebrew": ("Hebrew-Berman", 50)}

def one_story(f, y=0):
    t = x.read(f); a = x.age_of(t)
    return None if a is None else dict(id=os.path.relpath(f, x.C), age=float(a), y=y, stories={"frog": x.joined(ss.sentences(t))}, stratum=int(a // 12))
def teens():
    k = [one_story(f, int(g == "SLI")) for g in ("TD", "SLI") for f in sorted(glob.glob(os.path.join(x.C, "Conti4", f"{g}-frog", "*.cha")))]
    return [q for q in k if q]
def typical(folder):
    return [q for f in sorted(glob.glob(os.path.join(x.C, folder, "**", "*.cha"), recursive=True)) for q in [one_story(f)] if q]
def left(b, su): return np.array([i for i in np.where(b.scorable)[0] if b.id[i] not in set(b.id[su])])

# ---------------------------------------------------------------- A
def same_as_tool(kids, b, su, te):
    pl = ss.setup([kids[i] for i in su], use=x.VERSIONS["T2"]); r = [ss.score(kids[i], pl) for i in te]
    return np.allclose(b.score(b.z(su), "T2", te), [q[0] for q in r]) and np.array_equal(b.flags(su, "T2", te), [float(q[2]) for q in r])
def test_a(kids, shuffle=False):
    rng = np.random.default_rng(x.SEED); b = x.Bank(kids); names = ["AUC", "AUC, words per sentence alone", "AUC, word variety alone", "impaired caught", "typical flagged"]; P, B = [], []
    if shuffle: su = x.draw(b, rng); print("array code gives the same scores and flags as the tool:", same_as_tool(kids, b, su, left(b, su)))
    for d in range(D):
        if shuffle: b.y = rng.permutation(b.y)
        su = x.draw(b, rng); te = left(b, su); Z = b.z(su); y = b.y[te]; f = b.flags(su, "T2", te); s = [b.score(Z, v, te) for v in ("T2", "sentence", "variety")]
        assert len(su) == 60 and not np.isnan(f).any()
        def stats(i): return [x.auc(y[i], q[i]) for q in s] + [f[i][y[i] == 1].mean(), f[i][y[i] == 0].mean()]
        P.append(stats(np.arange(len(te))))
        for _ in range(T):
            i = rng.integers(0, len(te), len(te))
            if 0 < y[i].sum() < len(i): B.append(stats(i))
    v, c = np.mean(P, 0), np.percentile(B, [2.5, 97.5], axis=0); n = (len(kids), int(b.y.sum()), len(su), len(te))
    return pd.DataFrame([dict(what=w, value=v[j], lo=c[0, j], hi=c[1, j]) for j, w in enumerate(names)]), n

# ---------------------------------------------------------------- B
def predict(n, m, reps=40000):
    """Arithmetic only: n children in random order, m set the 20% line, what share of the rest falls below it? 5th and 95th percentile."""
    r = np.random.default_rng(1); v = [(lambda p: (p[m:] < np.quantile(p[:m], .2)).mean())(r.permutation(n)) for _ in range(reps)]
    return np.percentile(v, [5, 95])
def language(kids, m, seed):
    b = x.Bank(kids); ok = np.where(b.scorable & (b.y == 0))[0]; rng = np.random.default_rng(seed); hit, seen, share = np.zeros(len(kids)), np.zeros(len(kids)), []
    for _ in range(D):
        p = rng.permutation(ok); su, te = p[:m], p[m:]; f = b.flags(su, "T2", te); assert not np.isnan(f).any(); hit[te] += f; seen[te] += 1; share.append(f.mean())
    a = b.age[ok]; third = np.searchsorted(np.quantile(a, [1 / 3, 2 / 3]), a, side="left"); return hit[ok] / seen[ok], third, np.array(share), a
def test_b(sets):          # in the B2 rows, lo = predicted and hi = seen, not an interval
    rng = np.random.default_rng(x.SEED); R, F, H = [], [], []; name = ("youngest third", "middle third", "oldest third")
    for j, (lang, (kids, m)) in enumerate(sets.items()):
        f, h, share, a = language(kids, m, x.SEED + j); F.append(f); H.append(h); pr = predict(len(f), m); ob = np.percentile(share, [5, 95])
        R.append(dict(data=lang, what="all ages", n=len(f), value=f.mean(), lo=np.nan, hi=np.nan))
        for t in range(3):
            q = f[h == t]; c = np.percentile([rng.choice(q, len(q)).mean() for _ in range(2000)], [2.5, 97.5])
            R.append(dict(data=lang, what=f"{name[t]} ({a[h == t].min():.0f} to {a[h == t].max():.0f} months)", n=len(q), value=q.mean(), lo=c[0], hi=c[1]))
        for e, w in enumerate(("5th", "95th")): R.append(dict(data=lang, what=f"B2: {w} percentile of single groups, seen minus predicted", n=m, value=ob[e] - pr[e], lo=pr[e], hi=ob[e]))
    F, H = np.concatenate(F), np.concatenate(H); g = lambda f, h: np.array([f[h == t].mean() for t in range(3)]); v = g(F, H)
    B = np.array([g(F[i], H[i]) for i in (rng.integers(0, len(F), len(F)) for _ in range(2000))]); c = np.percentile(B, [2.5, 97.5], axis=0)
    for t in range(3): R.append(dict(data="All three", what=name[t], n=int((H == t).sum()), value=v[t], lo=c[0, t], hi=c[1, t]))
    w = np.percentile(np.ptp(B, axis=1), [2.5, 97.5]); R.append(dict(data="All three", what="B1: largest gap between thirds", n=len(F), value=np.ptp(v), lo=w[0], hi=w[1]))
    return pd.DataFrame(R)

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--check" in a:
        r, n = test_a(teens(), shuffle=True); print("teens (all, impaired, in setup, judged):", n); print("SHUFFLED labels, AUC should be near 0.50:\n", r[r.what.str.startswith("AUC")].round(3).to_string(index=False))
        e = [dict(q, stories={"s": q["stories"]["A1"]}) for q in x.english("ENNI") if "A1" in q["stories"]]; e = [q for q in e if not q["y"]]
        g = [dict(q, stories={"s": q["stories"]["Aliens"]}) for q in x.english("Gillam") if "Aliens" in q["stories"] and not q["y"]]
        print("ALREADY-ANALYSED English children, bug test only:\n", test_b({"Canada, one story": (e, 60), "USA, one story": (g, 60)}).round(3).to_string(index=False))
        print("children to be judged later:", {k: int(x.Bank(typical(v[0])).scorable.sum()) for k, v in FRESH.items()})
    for flag, out in (("--run-teens", OUT_A), ("--run-ages", OUT_B)):
        if flag not in a: continue
        if os.path.exists(out): sys.exit(f"{out} exists: this test runs once.")
        r = test_a(teens())[0] if out == OUT_A else test_b({k: (typical(f), m) for k, (f, m) in FRESH.items()})
        r.round(4).to_csv(out, index=False); print(r.round(3).to_string(index=False))
        if out == OUT_A: print("TEST A:", "PASS" if r.value[0] >= .75 else "FAIL")
        else:
            gap = r[r.what.str.contains("third") & (r.data != "All three")].groupby("data").value.agg(np.ptp); bad = [f"{k} {v:.3f}" for k, v in gap.items() if v >= .10]; print("gap inside each language:", gap.round(3).to_dict())
            print("TEST B1:", ("PASS" if not bad else f"PASS, even when pooled, uneven in {bad}") if r.value.iloc[-1] < .10 else "FAIL", "| B2 check (not a counted test):", "agrees" if (r[r.what.str.startswith("B2")].value.abs() <= .04).all() else "does not agree")
