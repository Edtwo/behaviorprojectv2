#!/usr/bin/env python3
# FirstWords - checks on ISS-42 added AFTER its one real run was seen (code written by Claude). Not part of the plan.
#  1. The R3 splitter (attempt 2) uses how long sentences usually are in ENNI's children. That could pull Gillam's
#     sentences toward ENNI's lengths and make the cutoff match partly by construction. Rerun R3 with attempt 1
#     (break wherever the words alone say so; no sentence-length rule) to see whether the match survives.
#  2. How much each rule changes typical children's words per sentence in each lab.
#  3. EXPLORATORY idea from the T1 numbers: is the whole-transcript cutoff break at Gillam mostly the Aliens story?
#     ENNI whole-transcript cutoff applied to Gillam with each story left out. A new idea, to be tested elsewhere.
# USAGE: .venv/bin/python src/ext_why_cutoff_checks.py
import os, sys, glob, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np
from sklearn.metrics import roc_auc_score
import ext_why_cutoff as w, ext_auto_sentences as au, stage3_delay_classifier as s3, ext_crosscorpus as cc, ext_fairness_ethnicity as ef

def main():
    e = s3.load_enni().reset_index(drop=True); Ue = [w.utts(open(os.path.join(w.ROOT, "data", "childes", f), encoding="utf-8", errors="ignore").read()) for f in e.file]
    k = [i for i, u in enumerate(Ue) if sum(map(len, u)) > 50 and len(u) >= w.K]; e = e.iloc[k].reset_index(drop=True); Ue = [Ue[i] for i in k]
    ye, ge, ae = e.y.to_numpy(), e.child_id.to_numpy(), e.age_months.to_numpy()
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["age_months"]).reset_index(drop=True)
    Ug = [w.utts(open(files[b], encoding="utf-8", errors="ignore").read()) for b in g.file]; W = [i for i, u in enumerate(Ug) if sum(map(len, u)) > 50]
    yW, aW = (g.group == "SLI").to_numpy().astype(int)[W], g.age_months.to_numpy()[W]
    Xe = np.c_[[w.mlu(u) for u in Ue], ae]; mt, ct = w.screen(Xe, ye, ge); _, hft = w.home_rates(Xe, ye, ge); pt = mt.predict_proba(np.c_[[w.mlu(Ug[i]) for i in W], aW])[:, 1]
    print(f"typed breaks: home false alarms {hft:.0%}, Gillam {(pt[yW==0]>=ct).mean():.0%}, distance {abs((pt[yW==0]>=ct).mean()-hft):.2f}, Gillam AUC {roc_auc_score(yW, pt):.3f}")
    for name, thr in (("attempt 2 (uses ENNI sentence lengths)", False), ("attempt 1 (words only, no length rule)", True)):
        au.THRESHOLD = thr
        Ae = au.cross_split(Ue, ye, ge); sp = au.Splitter().fit(Ue); Ag = [sp.split(au.flat(Ug[i])) for i in W]
        Xr = np.c_[[w.mlu(u) for u in Ae], ae]; m, c = w.screen(Xr, ye, ge); hc, hf = w.home_rates(Xr, ye, ge); p = m.predict_proba(np.c_[[w.mlu(u) for u in Ag], aW])[:, 1]
        d = [abs((p[s][yW[s]==0]>=c).mean()-hf) - abs((pt[s][yW[s]==0]>=ct).mean()-hft) for s in w.boot_groups(yW)]
        print(f"{name}: home false alarms {hf:.0%} caught {hc:.0%}; Gillam false alarms {(p[yW==0]>=c).mean():.0%} caught {(p[yW==1]>=c).mean():.0%}; "
              f"distance {abs((p[yW==0]>=c).mean()-hf):.2f} (change vs typed {np.mean(d):+.2f} [{np.percentile(d,2.5):+.2f}, {np.percentile(d,97.5):+.2f}]); Gillam AUC {roc_auc_score(yW, p):.3f}")
        tdE, tdG = ye == 0, yW == 0
        print(f"   typical words per sentence: ENNI typed {Xe[tdE,0].mean():.2f} -> rule {Xr[tdE,0].mean():.2f}; Gillam typed {np.mean([w.mlu(Ug[i]) for i,t in zip(W,tdG) if t]):.2f} -> rule {np.mean([w.mlu(u) for u,t in zip(Ag,tdG) if t]):.2f}")

def leave_one_out():
    e = s3.load_enni().reset_index(drop=True); Ue = [w.utts(open(os.path.join(w.ROOT, "data", "childes", f), encoding="utf-8", errors="ignore").read()) for f in e.file]
    k = [i for i, u in enumerate(Ue) if sum(map(len, u)) > 50 and len(u) >= w.K]; e = e.iloc[k].reset_index(drop=True); Ue = [Ue[i] for i in k]
    ye, ge, ae = e.y.to_numpy(), e.child_id.to_numpy(), e.age_months.to_numpy(); Xe = np.c_[[w.mlu(u) for u in Ue], ae]; m, c = w.screen(Xe, ye, ge); hc, hf = w.home_rates(Xe, ye, ge)
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["age_months"]).reset_index(drop=True)
    S = [w.stories(open(files[b], encoding="utf-8", errors="ignore").read()) for b in g.file]; y, a = (g.group == "SLI").to_numpy().astype(int), g.age_months.to_numpy()
    ok = np.array([all(len(s.get(t, [])) >= w.K for t in w.STORIES) for s in S]); y, a, S = y[ok], a[ok], [s for s, o in zip(S, ok) if o]
    print(f"\n3. EXPLORATORY ({ok.sum()} children; home whole transcripts: caught {hc:.0%}, false alarms {hf:.0%})")
    for name, keep in (("all three stories", w.STORIES), ("without Aliens", ("McDonalds", "LateForSchool")), ("without McDonald's", ("LateForSchool", "Aliens")), ("without Late for School", ("McDonalds", "Aliens"))):
        p = m.predict_proba(np.c_[[w.mlu([x for t in keep for x in s[t]]) for s in S], a])[:, 1]; B = w.boot_groups(y)
        fa = [(p[b][y[b]==0] >= c).mean() for b in B]
        print(f"   {name:24s} caught {(p[y==1]>=c).mean():.0%}, false alarms {(p[y==0]>=c).mean():.0%} [{np.percentile(fa,2.5):.0%}, {np.percentile(fa,97.5):.0%}] (home {hf:.0%}), AUC {roc_auc_score(y, p):.3f}")

if __name__ == "__main__":
    if "--loo" in sys.argv: leave_one_out(); sys.exit()
    main()
