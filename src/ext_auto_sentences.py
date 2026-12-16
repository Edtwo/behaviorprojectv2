#!/usr/bin/env python3
# FirstWords - can a program find the sentence breaks, so nobody has to mark them?
# (code written by Claude; plan from a mock-judge review, 2026-12-16)
#
# Why: the screen's strongest measure is words per sentence, and ISS-25 showed that missed sentence breaks, not wrong
# words, are what break it. Until now a trained person marked every break. Here all breaks and punctuation are removed,
# leaving one unbroken stream of words per child, and a small program puts the breaks back.
#
# The sentence splitter: logistic regression at every gap between two words, looking only at the 3 words before and
# the 3 words after. It learns from other children's transcripts. No downloads, no language model.
#
# RULES, written before this script was first run:
#  - A child is never scored by a splitter or a screen that saw that child (5 folds, split by child; inside each
#    training set the screen learns from breaks made by a splitter that did not see those children either).
#  - Gillam is scored once, by a splitter and a screen trained on ENNI only.
#  - The splitter's threshold makes the number of breaks right on its training children. It is never tuned on accuracy.
#  - PASS if the AUC falls by 0.04 or less in BOTH labs, and the Gillam Black-white false-alarm gap (35% of typical
#    children flagged) grows by 3 points or less. The words-only model is used (words per sentence, vocabulary, age).
#  - Baseline that any success must beat: vocabulary and age alone, which need no breaks.
#
# LOG
#  - Attempt 1 (2026-12-16): cut wherever the break probability passed a threshold. FAILED: ENNI 0.861 -> 0.802, Gillam
#    0.806 -> 0.745. Reading the worst ENNI cases showed why: children who talk in fragments without subjects ("taking
#    food / taking cookies / playing") were glued into 25-word sentences. Gillam transcripts were not read.
#  - Attempt 2: same probabilities, but the breaks are chosen together (dynamic programming), also using how long
#    sentences usually are in the training children. Same rules. FAILED at home (ENNI 0.861 -> 0.802, no better
#    than attempt 1), so Gillam was not scored again. Conclusion: words alone cannot replace a person marking sentences;
#    the missing information is probably the pauses, which need a recording. Not used anywhere in the project.
# USAGE: .venv/bin/python src/ext_auto_sentences.py              (attempt 2)  -> results/auto_sentences.csv
#        .venv/bin/python src/ext_auto_sentences.py --threshold  (attempt 1)
#        .venv/bin/python src/ext_auto_sentences.py --home-only  (develop without touching Gillam)
import os, sys, glob, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.feature_extraction import FeatureHasher
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score, f1_score
import export_web_model as ew, stage2_level_estimator as s2, stage3_delay_classifier as s3, ext_crosscorpus as cc, ext_fairness_ethnicity as ef

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results")
lr = lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))
hasher = FeatureHasher(2 ** 18, input_type="string")
THRESHOLD, HOME = "--threshold" in sys.argv, "--home-only" in sys.argv
MAXLEN = 40          # no sentence longer than this is considered

def gaps(words):
    """One feature list per gap between neighbouring words."""
    w = ["<s>"] * 3 + words + ["</s>"] * 3; out = []
    for i in range(3, len(words) + 2):           # gap after w[i]
        a3, a2, a1, b1, b2, b3 = w[i-2:i+4]
        out.append([f"a1={a1}", f"a2={a2}", f"a3={a3}", f"b1={b1}", f"b2={b2}", f"b3={b3}", f"a1b1={a1}_{b1}",
                    f"b1b2={b1}_{b2}", f"a2a1={a2}_{a1}", f"b1b2b3={b1}_{b2}_{b3}"])
    return out

class Splitter:
    def fit(self, kids):
        X, y = [], []
        for u in kids:
            ws = [w for s in u for w in s]; ends = np.cumsum([len(s) for s in u])[:-1] - 1
            t = np.zeros(len(ws) - 1, int); t[ends] = 1; X += gaps(ws); y.append(t)
        y = np.concatenate(y); X = hasher.transform(X); self.m = LogisticRegression(C=1.0, max_iter=300, solver="liblinear").fit(X, y)
        p = self.m.predict_proba(X)[:, 1]; self.t = np.quantile(p, 1 - y.mean())
        n = np.bincount([min(len(s), MAXLEN) for u in kids for s in u], minlength=MAXLEN + 1)[1:] + 1.0
        self.len = np.r_[-np.inf, np.log(n / n.sum())]; self.base = y.mean(); return self      # usual sentence lengths
    def breaks(self, ws):
        p = np.clip(self.m.predict_proba(hasher.transform(gaps(ws)))[:, 1], 1e-6, 1 - 1e-6)
        if THRESHOLD: return p >= self.t
        # log-odds of a break from the words alone (base rate removed, because the length term already carries it)
        z = np.r_[np.log(p / (1 - p)) - np.log(self.base / (1 - self.base)), 0.0]; n = len(ws)
        best, back = np.r_[0.0, np.full(n, -np.inf)], np.zeros(n + 1, int)
        for j in range(1, n + 1):
            i = np.arange(max(0, j - MAXLEN), j); v = best[i] + self.len[j - i] + z[j - 1]; k = int(np.argmax(v)); best[j], back[j] = v[k], i[k]
        out = np.zeros(n - 1, bool); j = back[n]
        while j > 0: out[j - 1] = True; j = back[j]
        return out
    def split(self, ws):
        if len(ws) < 2: return [ws]
        out, cur = [], [ws[0]]
        for w, b in zip(ws[1:], self.breaks(ws)):
            if b: out.append(cur); cur = []
            cur.append(w)
        return out + [cur]

flat = lambda u: [w for s in u for w in s]
feats = lambda u, age: [np.mean([len(s) for s in u]), s2.mattr(flat(u)), age]
def read(path): return [u for u in ew.cha_utterances(open(path, encoding="utf-8", errors="ignore").read()) if u]
def true_breaks(u): t = np.zeros(len(flat(u)) - 1, int); t[np.cumsum([len(s) for s in u])[:-1] - 1] = 1; return t

def cross_split(U, y, g, n=5, seed=0):
    """Every child split by a splitter that never saw that child."""
    out = [None] * len(U)
    for tr, te in StratifiedGroupKFold(n, shuffle=True, random_state=seed).split(y, y, g):
        sp = Splitter().fit([U[i] for i in tr])
        for i in te: out[i] = sp.split(flat(U[i]))
    return out

def main():
    e = s3.load_enni().reset_index(drop=True); Ue = [read(os.path.join(ROOT, "data", "childes", f)) for f in e.file]
    ok = [i for i, u in enumerate(Ue) if len(flat(u)) > 50]; e = e.iloc[ok].reset_index(drop=True); Ue = [Ue[i] for i in ok]
    ye, ge, ae = e.y.to_numpy(), e.child_id.to_numpy(), e.age_months.to_numpy()
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["mluw", "mattr50", "age_months"]).reset_index(drop=True)
    Ug = [read(files[f]) for f in g.file]; ok = [i for i, u in enumerate(Ug) if len(flat(u)) > 50]; g = g.iloc[ok].reset_index(drop=True); Ug = [Ug[i] for i in ok]
    yg, eth = (g.group == "SLI").to_numpy().astype(int), g.file.map(lambda b: ef.ethnicity(files[b])).to_numpy()
    print(f"ENNI {len(e)} transcripts, Gillam {len(g)} children")

    # ---- ENNI: outer folds for scoring, inner folds so the screen learns from honest machine-made breaks ----
    Fh = np.array([feats(u, a) for u, a in zip(Ue, ae)]); ph, pa, pv = (np.zeros(len(ye)) for _ in range(3)); auto = [None] * len(Ue)
    for k, (tr, te) in enumerate(StratifiedGroupKFold(5, shuffle=True, random_state=0).split(Fh, ye, ge)):
        Ut = [Ue[i] for i in tr]; sp = Splitter().fit(Ut); At = cross_split(Ut, ye[tr], ge[tr], seed=k + 1)
        for i in te: auto[i] = sp.split(flat(Ue[i]))
        Xt = np.array([feats(u, a) for u, a in zip(At, ae[tr])]); Xe = np.array([feats(auto[i], ae[i]) for i in te])
        ph[te] = lr().fit(Fh[tr], ye[tr]).predict_proba(Fh[te])[:, 1]; pa[te] = lr().fit(Xt, ye[tr]).predict_proba(Xe)[:, 1]
        pv[te] = lr().fit(Fh[tr][:, 1:], ye[tr]).predict_proba(Fh[te][:, 1:])[:, 1]; print(f"  fold {k+1} done", flush=True)
    if HOME:
        X = np.array([feats(u, x) for u, x in zip(auto, ae)])
        print(f"HOME ONLY: AUC human {roc_auc_score(ye, ph):.3f} program {roc_auc_score(ye, pa):.3f} no breaks {roc_auc_score(ye, pv):.3f}; length r {np.corrcoef(Fh[:,0], X[:,0])[0,1]:.2f}; mean words per sentence human {Fh[:,0].mean():.2f} program {X[:,0].mean():.2f}; worst gap {abs(Fh[:,0]-X[:,0]).max():.1f} words"); return
    # ---- Gillam: everything trained on ENNI only ----
    sp = Splitter().fit(Ue); Ag = [sp.split(flat(u)) for u in Ug]; ag = g.age_months.to_numpy()
    Gh, Ga = np.array([feats(u, a) for u, a in zip(Ug, ag)]), np.array([feats(u, a) for u, a in zip(Ag, ag)])
    Ae = cross_split(Ue, ye, ge); Xa = np.array([feats(u, a) for u, a in zip(Ae, ae)])
    qh, qa, qv = lr().fit(Fh, ye).predict_proba(Gh)[:, 1], lr().fit(Xa, ye).predict_proba(Ga)[:, 1], lr().fit(Fh[:, 1:], ye).predict_proba(Gh[:, 1:])[:, 1]

    rng = np.random.default_rng(0); rows, ok = [], True; uk = np.unique(ge); where = {k: np.where(ge == k)[0] for k in uk}
    for lab, y, h, a, v, U, A, F, X in (("ENNI (held-out children)", ye, ph, pa, pv, Ue, auto, Fh, np.array([feats(u, x) for u, x in zip(auto, ae)])), ("Gillam (outside lab)", yg, qh, qa, qv, Ug, Ag, Gh, Ga)):
        tb, pb = np.concatenate([true_breaks(u) for u in U]), np.concatenate([true_breaks(u) for u in A]); d = []
        f1 = {n: f1_score(np.concatenate([true_breaks(U[i]) for i in np.where(y == c)[0]]), np.concatenate([true_breaks(A[i]) for i in np.where(y == c)[0]])) for c, n in ((0, "typical"), (1, "impaired"))}
        for _ in range(2000):
            s = np.concatenate([where[k] for k in rng.choice(uk, len(uk))]) if lab.startswith("ENNI") else rng.integers(0, len(y), len(y))
            d.append(roc_auc_score(y[s], a[s]) - roc_auc_score(y[s], h[s]))
        H, A_, V = (roc_auc_score(y, z) for z in (h, a, v)); ok &= (H - A_) <= .04; lo, hi = np.percentile(d, [2.5, 97.5])
        print(f"\n{lab}\n  breaks found correctly: F1 {f1_score(tb, pb):.2f} (typical {f1['typical']:.2f}, impaired {f1['impaired']:.2f}); words per sentence, human vs program r = {np.corrcoef(F[:,0], X[:,0])[0,1]:.2f}")
        print(f"  AUC  human breaks {H:.3f} | program's breaks {A_:.3f} (change {A_-H:+.3f} [{lo:+.3f},{hi:+.3f}]) | no breaks (vocabulary + age) {V:.3f}")
        rows.append(dict(lab=lab, auc_human=H, auc_auto=A_, change_lo=lo, change_hi=hi, auc_no_breaks=V, f1=f1_score(tb, pb), f1_typical=f1["typical"], f1_impaired=f1["impaired"]))
    t = yg == 0; gap = lambda p: (lambda c: (p[t & (eth == ef_B)] >= c).mean() - (p[t & (eth == ef_W)] >= c).mean())(np.quantile(p[t], .65)); ef_B, ef_W = "African American", "European American"
    g1, g2 = gap(qh), gap(qa); ok &= (g2 - g1) <= .03
    for n, p in (("human", qh), ("program", qa)): c = np.quantile(p[t], .65); print(f"  {n} breaks at 35% false alarms: catches {(p[yg==1]>=c).mean():.0%}, false alarms Black {(p[t&(eth==ef_B)]>=c).mean():.0%} / white {(p[t&(eth==ef_W)]>=c).mean():.0%}")
    print(f"  gap change {g2-g1:+.1%}\n\nRULE: {'PASS' if ok else 'FAIL'}"); pd.DataFrame(rows).to_csv(os.path.join(RES, "auto_sentences.csv"), index=False)

if __name__ == "__main__":
    main()
