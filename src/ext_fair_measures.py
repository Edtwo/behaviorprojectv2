#!/usr/bin/env python3
# FirstWords - WHICH measures still work on a new lab's children, and who pays when the wrong one is used?
# (code written by Claude; plan from a mock-judge review, 2026-12-16)
#
# Background: ISS-17 found that the screen falsely flags typical Black children more often than typical white
# children (Gillam), carried by vocabulary diversity. ext_fairness_fix.py saw the gap shrink without vocabulary, but
# not conclusively. This script isolates the cause and tests it properly. The first look (2026-12-15) used the same
# Gillam children, so everything here is EXPLORATORY until it is repeated on data nobody has looked at (Hall corpus).
#
# RULES, written before this script was first run:
#  1. ONE CHANGE AT A TIME. Every measure is removed on its own. Models train on ENNI only; nothing is fit on Gillam.
#  2. CLEAN CALIBRATION. 30 typical Gillam children set the cutoff (65th percentile, as on the board), are then removed,
#     and the rest are scored. Repeated 2,000 times with the scored children resampled, same draw for every model, so
#     intervals include the luck of WHICH 30 children were picked.
#  3. PRIMARY COMPARISON: full model vs the same model without vocabulary diversity.
#     HOLDS if (a) the change in the Black-white false-alarm gap has a 95% interval below 0, and
#              (b) the overall share of impaired children caught falls by no more than 5 points (point estimate), and
#              (c) the share of impaired BLACK children caught falls by no more than 10 points (n = 27, so noisy).
#     Otherwise it does not hold.
#  4. Report the gap at EVERY cutoff, and adjusted for age, transcript length and state. Report it whatever it shows.
# USAGE: .venv/bin/python src/ext_fair_measures.py     -> results/fair_measures.csv, results/fair_measures_cutoffs.csv
import os, sys, re, glob, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
import stage3_delay_classifier as s3, ext_crosscorpus as cc, ext_fairness_ethnicity as ef

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results")
BLACK, WHITE = "African American", "European American"
MODELS = {"full (words, word parts, vocabulary)": ["mluw", "mlum", "mattr50"],
          "without vocabulary":                   ["mluw", "mlum"],
          "without word parts":                   ["mluw", "mattr50"],
          "without words per sentence":           ["mlum", "mattr50"],
          "words per sentence only":              ["mluw"],
          "word parts per sentence only":         ["mlum"],
          "vocabulary only":                      ["mattr50"]}
FULL, NOVOC = list(MODELS)[:2]
N_CAL, Q, REPS = 30, 0.65, 2000
lr = lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))
ci = lambda v: np.percentile(v, [2.5, 97.5])

def load():
    e = s3.load_enni()
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["mluw", "mlum", "mattr50", "age_months"]).reset_index(drop=True)
    g["eth"] = g.file.map(lambda b: ef.ethnicity(files[b])); g["y"] = (g.group == "SLI").astype(int)
    g["state"] = g.file.map(lambda b: (re.match(r"\d+([a-z]{2})", b) or [None, "??"])[1])
    return e, g

def main():
    rng = np.random.default_rng(0); e, g = load(); y = g.y.to_numpy()
    ix = {(c, k): np.where((y == c) & (g.eth == r))[0] for c in (0, 1) for k, r in (("B", BLACK), ("W", WHITE))}
    typ, imp = np.where(y == 0)[0], np.where(y == 1)[0]
    print(f"Gillam: {len(g)} children; typical Black {len(ix[0,'B'])}, white {len(ix[0,'W'])}; impaired Black {len(ix[1,'B'])}, white {len(ix[1,'W'])}")
    P, home = {}, {}
    for m, f in MODELS.items():
        F = f + ["age_months"]
        home[m] = s3.oof_proba(lr, e[F].to_numpy(), e.y.to_numpy(), e.child_id.to_numpy())
        P[m] = lr().fit(e[F], e.y).predict_proba(g[F])[:, 1]

    # ---- home vs away: what does each measure buy? paired bootstrap of the AUC difference to the full model ----
    kids = e.child_id.to_numpy(); uk = np.unique(kids); where = {k: np.where(kids == k)[0] for k in uk}; ye = e.y.to_numpy()
    bh, ba = [], []
    for _ in range(1000):
        s = np.concatenate([where[k] for k in rng.choice(uk, len(uk))]); bh.append({m: roc_auc_score(ye[s], home[m][s]) for m in MODELS})
        s = rng.integers(0, len(y), len(y)); ba.append({m: roc_auc_score(y[s], P[m][s]) for m in MODELS})
    bh, ba = pd.DataFrame(bh), pd.DataFrame(ba)

    # ---- calibration with 30 local typical children, repeated ----
    draws = {m: [] for m in MODELS}
    for _ in range(REPS):
        cal = rng.choice(typ, N_CAL, replace=False); keep = np.ones(len(y), bool); keep[cal] = False
        s = {k: rng.choice(v[keep[v]], keep[v].sum()) for k, v in ix.items()}
        st, si = rng.choice(typ[keep[typ]], keep[typ].sum()), rng.choice(imp, len(imp))
        for m, p in P.items():
            h = p >= np.quantile(p[cal], Q)
            draws[m].append((h[si].mean(), h[st].mean(), h[s[0, "B"]].mean(), h[s[0, "W"]].mean(), h[s[1, "B"]].mean(), h[s[1, "W"]].mean()))
    cols = ["caught", "false_alarm", "fa_black", "fa_white", "caught_black", "caught_white"]
    D = {m: pd.DataFrame(v, columns=cols) for m, v in draws.items()}; rows = []
    print(f"\n{'model (+ age)':38s} home AUC  away AUC  caught  false alarms: all / Black / white   gap [95%]            impaired caught: Black / white")
    for m, d in D.items():
        gp = d.fa_black - d.fa_white; lo, hi = ci(gp)
        rows.append(dict(model=m, auc_home=roc_auc_score(ye, home[m]), auc_away=roc_auc_score(y, P[m]), **d.mean().to_dict(), gap=gp.mean(), gap_lo=lo, gap_hi=hi))
        r = rows[-1]; print(f"{m:38s} {r['auc_home']:.3f}     {r['auc_away']:.3f}     {r['caught']:.0%}     {r['false_alarm']:.0%} / {r['fa_black']:.0%} / {r['fa_white']:.0%}                {gp.mean():+.0%} [{lo:+.0%},{hi:+.0%}]       {r['caught_black']:.0%} / {r['caught_white']:.0%}")
    print("\nChange vs the full model (paired): home AUC, away AUC, caught, gap")
    for m in list(MODELS)[1:]:
        a, b = D[m], D[FULL]; dg = (a.fa_black - a.fa_white) - (b.fa_black - b.fa_white); dc = a.caught - b.caught; f = lambda v, k=3: f"{v.mean():+.{k}f} [{ci(v)[0]:+.{k}f},{ci(v)[1]:+.{k}f}]"
        print(f"  {m:36s} {f(bh[m]-bh[FULL])}  {f(ba[m]-ba[FULL])}  {f(dc,2)}  {f(dg,2)}")
    a, b = D[NOVOC], D[FULL]; dg = (a.fa_black - a.fa_white) - (b.fa_black - b.fa_white); c1, c2, c3 = ci(dg)[1] < 0, (a.caught - b.caught).mean() >= -.05, (a.caught_black - b.caught_black).mean() >= -.10
    print(f"\nPRIMARY RULE: gap change {dg.mean():+.0%} [{ci(dg)[0]:+.0%},{ci(dg)[1]:+.0%}] below 0: {c1} | caught change {(a.caught-b.caught).mean():+.1%} ok: {c2} | impaired Black caught change {(a.caught_black-b.caught_black).mean():+.1%} ok: {c3}  ->  {'HOLDS' if c1 and c2 and c3 else 'DOES NOT HOLD'}")

    # ---- the gap at every cutoff (cutoff = share of typical children flagged) ----
    cut = []
    print("\nGap at every cutoff (share of typical children flagged):  full -> without vocabulary, change [95%]")
    for q in (.10, .15, .17, .20, .25, .30, .35, .40, .45, .50):
        H = {m: P[m] >= np.quantile(P[m][typ], 1 - q) for m in (FULL, NOVOC)}; v = []
        for _ in range(2000):
            i, j = rng.choice(ix[0, "B"], len(ix[0, "B"])), rng.choice(ix[0, "W"], len(ix[0, "W"])); v.append([H[m][i].mean() - H[m][j].mean() for m in (FULL, NOVOC)])
        v = np.array(v); gf, gn = [H[m][ix[0, "B"]].mean() - H[m][ix[0, "W"]].mean() for m in (FULL, NOVOC)]; lo, hi = ci(v[:, 1] - v[:, 0])
        cut.append(dict(typical_flagged=q, gap_full=gf, gap_novocab=gn, change_lo=lo, change_hi=hi, caught_full=H[FULL][imp].mean(), caught_novocab=H[NOVOC][imp].mean()))
        print(f"  {q:.0%}: {gf:+.0%} -> {gn:+.0%}  {gn-gf:+.0%} [{lo:+.0%},{hi:+.0%}]   caught {H[FULL][imp].mean():.0%} -> {H[NOVOC][imp].mean():.0%}")

    # ---- adjusted: is it age, transcript length or place? ----
    t = g[(g.y == 0) & g.eth.isin([BLACK, WHITE])].copy(); t["black"] = (t.eth == BLACK).astype(float)
    print("\nTypical children by state:", pd.crosstab(t.state, t.eth).to_dict()); wc = "n_utts" if "n_utts" in t else None
    print("Means:", t.groupby("eth")[["age_months", "mluw", "mlum", "mattr50"] + ([wc] if wc else [])].mean().round(2).to_dict("index"))
    for m in ("full (words, word parts, vocabulary)", "without vocabulary"):
        h = (P[m] >= np.quantile(P[m][typ], Q)).astype(float)
        st = pd.get_dummies(t.state).astype(float); X = pd.concat([t[["black", "age_months"] + ([wc] if wc else [])], st.iloc[:, 1:]], axis=1).to_numpy(float); X = np.c_[np.ones(len(X)), X]
        yy = h[t.index]; bs = []
        for _ in range(2000):
            s = rng.integers(0, len(X), len(X)); bs.append(np.linalg.lstsq(X[s], yy[s], rcond=None)[0][1])
        print(f"  gap adjusted for age, transcript length, state | {m:38s} {np.linalg.lstsq(X, yy, rcond=None)[0][1]:+.0%} [{ci(bs)[0]:+.0%},{ci(bs)[1]:+.0%}]")

    # ---- how many local children are needed? ----
    print("\nHow many local typical children set the cutoff? middle 90% of draws for share caught (without-vocabulary model)")
    for n in (15, 30, 60, 100, 200):
        c = [(P[NOVOC][imp] >= np.quantile(P[NOVOC][rng.choice(typ, n, replace=False)], Q)).mean() for _ in range(2000)]; lo, hi = np.percentile(c, [5, 95]); print(f"  n={n:3d}: {np.mean(c):.0%} [{lo:.0%} to {hi:.0%}]")
    pd.DataFrame(rows).to_csv(os.path.join(RES, "fair_measures.csv"), index=False); pd.DataFrame(cut).to_csv(os.path.join(RES, "fair_measures_cutoffs.csv"), index=False)

if __name__ == "__main__":
    main()
