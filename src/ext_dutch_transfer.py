# FirstWords - Extension: does the English screen work on DUTCH children? (Zwitserlood, Clinical-Other)
#
# First run 2026-12-12 from a scratch copy of this exact code (plan and pass mark fixed before running). It failed
# its pass mark and was left out at first; it is committed on 2026-12-21 so the number can be checked, because
# leaving a planned failure out of the record is selective reporting. Only the data path changed.
#
# PLAN (fixed before running). PRIMARY: words-only model (mluw, mattr50, age) trained on ENNI (English) only,
# applied unchanged to Dutch; first session (T1) per child; DLD vs same-age TD cohorts (678 + 8910).
# Pass mark: AUC >= 0.75. Everything else below is secondary.
# Result on 2026-12-12: AUC 0.724 [0.63-0.81] -> FAILED (near miss). Retrained on Dutch: 0.691.
# Do NOT use the Zwitserlood AUDIO: the DLD children's audio was digitized from old cassettes, the typical
# children's was recorded on a laptop (corpus page), so audio would separate the groups by tape quality.
#
# Data (not in the repo): Zwitserlood transcripts from TalkBank (CHILDES > Clinical-Other > Zwitserlood, free
# login), in data/childes/Zwitserlood/{DLD,TD}/<cohort>/<child>_<T1|T2|T3>.cha. Citation: Zwitserlood, R.
# (TalkBank), doi:10.21415/0Y7F-Q730.
#
# Run: python3 src/ext_dutch_transfer.py   -> prints results; writes results/dutch_transfer.csv (summary only)
import os, re, glob, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); import stage2_level_estimator as s2, stage3_delay_classifier as s3
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score
ZW = os.path.join(ROOT, "data", "childes", "Zwitserlood")
FILL = {"uh","uhm","um","ehm","eh","hm","mm","mhm","uhu"}
def utts(path):
    txt = re.sub(r"\n\t", " ", open(path, encoding="utf-8", errors="ignore").read()); out = []
    for ln in txt.split("\n"):
        if not ln.startswith("*CHI:"): continue
        s = re.sub(r"\x15[^\x15]*\x15", " ", ln[5:])
        s = re.sub(r"<[^<>]*>\s*\[/+\??\]", " ", s); s = re.sub(r"\S+\s*\[/+\??\]", " ", s)
        s = re.sub(r"\[[^\]]*\]", " ", s).replace("<"," ").replace(">"," "); w = []
        for t in s.split():
            if t.startswith(("&","0","+","(.")) or re.match(r"^\(?\d", t): continue
            t = re.sub(r"@\S*$","",t).replace("(","").replace(")","")
            t = "".join(c for c in t if c.isalpha() or c in "'-").lower().strip("'-")
            if t and t not in ("xxx","yyy","www") and t not in FILL: w.append(t)
        if w: out.append(w)
    return out
def feat(path):
    u = utts(path); w = [x for q in u for x in q]
    return dict(mluw=np.mean([len(q) for q in u]), mattr50=s2.mattr(w), n_utts=len(u), n_words=len(w)) if u else {}
def age(path):
    m = re.search(r"\|CHI\|(\d+);(\d*)\.?(\d*)", open(path, encoding="utf-8", errors="ignore").read())
    return int(m[1])*12 + int(m[2] or 0) + int(m[3] or 0)/30.4 if m else np.nan
os.chdir(ROOT)
e = s3.load_enni().reset_index(drop=True)
E = pd.concat([e[["child_id","age_months","y"]], pd.DataFrame([feat(os.path.join("data/childes", f)) for f in e.file])], axis=1)
rows = []
for f in glob.glob(os.path.join(ZW, "*", "*", "*.cha")):
    g, coh, b = os.path.relpath(f, ZW).split(os.sep); cid, t = b[:-4].rsplit("_",1)
    rows.append(dict(group=g, cohort=coh, cid=f"{g}/{coh}/{cid}", t=t, age_months=age(f), **feat(f)))
if not rows: sys.exit(f"No Dutch transcripts found under {ZW} (see the header for where to get them).")
D = pd.DataFrame(rows); D["y"] = (D.group=="DLD").astype(int)
print("missing ages:", D.age_months.isna().sum(), "| missing features:", D.mluw.isna().sum())
D = D.dropna(subset=["mluw","mattr50","age_months"])
W = ["mluw","mattr50","age_months"]; mk = lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=2000))
m = mk().fit(E[W], E.y); D["p"] = m.predict_proba(D[W])[:,1]
print(D[D.cohort!="456"].groupby(["cohort","t","group"])[["age_months","mluw","mattr50","n_utts","n_words","p"]].mean().round(2).assign(n=D[D.cohort!="456"].groupby(["cohort","t","group"]).size()))
def ci(d, col, sign=1, B=2000):
    r = np.random.default_rng(0); ids = {k:v[[ "y",col]].to_numpy() for k,v in d.groupby("cid")}; K = list(ids); a=[]
    for _ in range(B):
        x = np.vstack([ids[K[i]] for i in r.integers(0,len(K),len(K))])
        if len(set(x[:,0]))==2: a.append(roc_auc_score(x[:,0], sign*x[:,1]))
    return roc_auc_score(d.y, sign*d[col]), np.percentile(a,2.5), np.percentile(a,97.5)
fmt = lambda t: f"{t[0]:.3f} [{t[1]:.2f}-{t[2]:.2f}]"
M = D[D.cohort!="456"]; T1 = M[M.t=="T1"]; out = []
prim = ci(T1,"p"); out.append(("primary: English screen, Dutch first session", len(T1), int(T1.y.sum()), *prim))
print(f"\nPRIMARY  English-trained, Dutch T1, n={len(T1)} ({T1.y.sum()} DLD): AUC {fmt(prim)}   pass mark 0.75 -> {'PASS' if prim[0] >= 0.75 else 'FAIL'}")
for c in ("678","8910"):
    r = ci(T1[T1.cohort==c],"p"); out.append((f"secondary: cohort {c}", int((T1.cohort==c).sum()), int(T1[T1.cohort==c].y.sum()), *r))
    print(f"  cohort {c}: {fmt(r)}")
r = ci(M,"p"); out.append(("secondary: all 3 sessions (3 samples per child)", M.cid.nunique(), int(M.groupby("cid").y.first().sum()), *r)); print("secondary all 3 sessions (children resampled):", fmt(r))
for n,s in (("age_months",1),("n_utts",1),("n_words",-1),("mluw",-1),("mattr50",-1)):
    r = ci(T1,n,s); out.append((f"secondary: {n} alone", len(T1), int(T1.y.sum()), *r)); print(f"  {n:10s} alone, T1: {fmt(r)}")
X = T1.reset_index(drop=True); q=[]
for sd in range(5):
    p=np.zeros(len(X))
    for tr,te in StratifiedGroupKFold(5,shuffle=True,random_state=sd).split(X,X.y,X.cid): p[te]=mk().fit(X.loc[tr,W],X.y[tr]).predict_proba(X.loc[te,W])[:,1]
    q.append(roc_auc_score(X.y,p))
out.append(("ceiling: retrained on Dutch first session", len(T1), int(T1.y.sum()), float(np.mean(q)), np.nan, np.nan))
print(f"ceiling: same 3 features RETRAINED on Dutch T1, child-independent CV: {np.mean(q):.3f}")
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
pd.DataFrame(out, columns=["what","n_children","n_dld","auc","lo","hi"]).round(3).to_csv(os.path.join(ROOT, "results", "dutch_transfer.csv"), index=False)
