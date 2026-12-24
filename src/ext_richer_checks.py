#!/usr/bin/env python3
# FirstWords - checks on ext_richer_model.py made AFTER its result was seen (code by Claude, 2026-12-23). Practice only, totals only.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_richer_checks.py
import os,sys,re,glob,pickle
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/src'); W=os.path.abspath(os.environ['FIRSTWORDS_WORK'])
import numpy as np,pandas as pd,ext_richer_model as m,stage3_delay_classifier as s3,ext_fairness_ethnicity as ef
m.W=W; os.chdir(ROOT)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
# --- Dutch (plan: 5-fold, 20 shuffles, range from redrawing children 2,000 times)
D=pickle.load(open(W+"/kids_nl.pkl","rb")).reset_index(drop=True); D["surprise"]=np.load(W+"/lm_nl_Qwen2.5-1.5B.npz")["surprise"]; y=D.y.to_numpy(); C=["mluw","mattr50","age"]
def cv(c):
    P=np.zeros(len(D))
    for s in range(20):
        for a,b in StratifiedKFold(5,shuffle=True,random_state=s).split(D,y): P[b]+=make_pipeline(StandardScaler(),LogisticRegression(class_weight="balanced",max_iter=2000)).fit(D.loc[a,c],y[a]).decision_function(D.loc[b,c])
    return P
A,B=cv(C),cv(C+["surprise"]); r=np.random.default_rng(0); p,n=np.flatnonzero(y==1),np.flatnonzero(y==0); g=[]
for _ in range(2000): i=np.r_[r.choice(p,len(p)),r.choice(n,len(n))]; g.append(m.auc(y[i],B[i])-m.auc(y[i],A[i]))
print(f"DUTCH {len(D)} children, {y.sum()} DLD, mean age {D[D.y==1].age.mean():.0f} v {D[D.y==0].age.mean():.0f} months\n  present three {m.auc(y,A):.3f}  + word surprise {m.auc(y,B):.3f}  gain {m.auc(y,B)-m.auc(y,A):+.3f} [{np.percentile(g,2.5):+.3f}, {np.percentile(g,97.5):+.3f}]  surprise alone {m.auc(y,D.surprise.to_numpy()):.3f}")
# --- 60 local typical children only: who gets flagged, line = top 1 in 5 of those 60, who are left out of scoring
F,Z=m.measures(); F["age"]=F.age.astype(float); F=F[F.y>=0].reset_index(drop=True); e=F.eth.astype(str).str.lower(); F["g"]=np.where(e.str.contains("afric"),"Black",np.where(e.isin(["white","european american"]),"white","other"))
S={"present":["mluw","mattr50"],"+ surprise (all words)":["mluw","mattr50","surprise"],"+ surprise + small":["mluw","mattr50","surprise","small"],"+ kinds + surprise":["mluw","mattr50"]+m.KIND+["surprise","small"]}
o=[]
for l in m.LABS:
    X=F[F.lab==l].reset_index(drop=True); y=X.y.to_numpy(); a=X.age.to_numpy(); G=X.g.to_numpy(); ty=np.flatnonzero(y==0)
    for v,c in S.items():
        M=X[c].to_numpy(float)*[-1 if z in("mluw","mattr50") else 1 for z in c]; r=np.random.default_rng(1); q=[]
        for _ in range(300):
            i=r.choice(ty,60,False); b=np.linalg.lstsq(np.c_[np.ones(60),a[i]],M[i],rcond=None)[0]; R=M-np.c_[np.ones(len(a)),a]@b; s=(R/R[i].std(0)).mean(1); k=np.quantile(s[i],.8); u=np.setdiff1d(np.arange(len(y)),i); fl=s[u]>k; yy=y[u]; gg=G[u]
            q.append([m.auc(yy,s[u]),fl[yy==1].mean(),fl[yy==0].mean()]+[fl[(yy==0)&(gg==w)].mean() if (gg==w).any() else np.nan for w in("Black","white")])
        o.append([m.NAME[l],v]+list(np.mean(q,0)))
print("\n60 LOCAL TYPICAL CHILDREN ONLY (no disorder labels used)\n"+pd.DataFrame(o,columns="place measures score caught typical_flagged Black white".split()).round(2).to_string(index=False))

# --- the same result with a smaller language model
F,Z=m.measures(); q=np.load(W+"/lm_Qwen2.5-0.5B.npz"); F["age"]=F.age.astype(float); F["s05"],F["m05"]=q["surprise"],q["small"]; k=(F.y>=0).to_numpy(); print("two models agree, rank correlation",round(m.spearmanr(F.surprise,F.s05)[0],3)); F=F[k].reset_index(drop=True); Z=Z[k]
for l in m.LABS:
    a,b=(F.lab!=l).to_numpy(),(F.lab==l).to_numpy(); y=F.y[b].to_numpy(); f=lambda c: round(m.auc(y,m.fit_score(F[a],F[b],Z[a],Z[b],c)),3); C=m.CORE
    print(m.NAME[l],"present",f(C),"| surprise, big model",f(C+["surprise"]),"| small model",f(C+["s05"]),"| kinds + surprise big",f(C+m.KIND+["surprise","small"]),"small",f(C+m.KIND+["s05","m05"]))
# --- could typists' corrections explain it? leave out every file that has one
D=pickle.load(open(W+"/kids_nl.pkl","rb")).reset_index(drop=True); D["surprise"]=np.load(W+"/lm_nl_Qwen2.5-1.5B.npz")["surprise"]; R=ROOT+"/data/childes/Zwitserlood/"
D["fixed"]=[open(R+"/".join(c.split("/")[:2])+"/"+c.split("/")[2]+"_T1.cha",encoding="utf-8",errors="ignore").read().count("[: ") for c in D.cid]; y=D.y.to_numpy(); s=D.surprise.to_numpy()
print("Dutch surprise alone:",{c:round(m.auc(y[(D.cohort==c)],s[D.cohort==c]),2) for c in D.cohort.unique()},"| files with typed corrections: DLD",int((D[D.y==1].fixed>0).sum()),"typical",int((D[D.y==0].fixed>0).sum()),"| without those files",round(m.auc(y[D.fixed==0],s[D.fixed==0]),2),"n",int((D.fixed==0).sum()))
def marks(p):
    t=open(p,encoding="utf-8",errors="replace").read().replace("\n\t"," "); t="\n".join(l for l in t.split("\n") if l.startswith("*CHI"))
    return t.count("[*"), len(re.findall(r"\[: ",t)), len(re.findall(r"(?<!\S)&?=?0[a-z']+",t))
K=k; D0=pickle.load(open(W+'/kids.pkl','rb')); Dn=D; D=D0
e=s3.load_enni().reset_index(drop=True); files={os.path.basename(x):x for x in glob.glob(os.path.join(ef.GILLAM,"**","*.cha"),recursive=True)}
C=["data/childes/"+x for x in e.file]; assert (D[D.lab=="canada"].cid.astype(str).values==e.child_id.astype(str).values).all()
paths=C+[files[c] for c in D[D.lab=="usa1"].cid]+[None]*int((D.lab=="usa2").sum())
o=[]
for r,p in zip(D.itertuples(),paths):
    a,b,c=marks(p) if p else (0,0,0); n=sum(map(len,r.s)); o.append((r.lab,str(r.cid),100*(a+c)/n,a,b,c))
H=pd.DataFrame(o,columns=["lab","cid","hand","star","fixed","omitted"])
D=Dn
def cv(D,c):
    y=D.y.to_numpy(); P=np.zeros(len(D))
    for sd in range(20):
        for a,b in StratifiedKFold(5,shuffle=True,random_state=sd).split(D,y): P[b]+=make_pipeline(StandardScaler(),LogisticRegression(class_weight="balanced",max_iter=2000)).fit(D.loc[a,c],y[a]).decision_function(D.loc[b,c])
    return P
def gain(D,A,B):
    y=D.y.to_numpy(); r=np.random.default_rng(0); p,n=np.flatnonzero(y==1),np.flatnonzero(y==0); g=[]
    for _ in range(2000): i=np.r_[r.choice(p,len(p)),r.choice(n,len(n))]; g.append(m.auc(y[i],B[i])-m.auc(y[i],A[i]))
    return f"{m.auc(y,A):.3f} -> {m.auc(y,B):.3f}  gain {m.auc(y,B)-m.auc(y,A):+.3f} [{np.percentile(g,2.5):+.3f}, {np.percentile(g,97.5):+.3f}]"
C=m.CORE
for n,d in (("Dutch, no typed corrections",D[D.fixed==0]),("Dutch, cohort 678",D[D.cohort=="678"]),("Dutch, cohort 8910",D[D.cohort=="8910"])): d=d.reset_index(drop=True); print(n,len(d),"DLD",int(d.y.sum()),gain(d,cv(d,C),cv(d,C+["surprise"])))
X=F.reset_index(drop=True).copy()   # same row order as kids.pkl
H=H[K].reset_index(drop=True); assert (H.lab.values==X.lab.values).all() and (H.cid.values==X.cid.astype(str).values).all(); X[["star","fixed","omitted"]]=H[["star","fixed","omitted"]].values
for l in ("canada","usa1"): g=X[X.lab==l]; print(m.NAME[l],"files with typed corrections: problem",round((g[g.y==1].fixed>0).mean(),2),"typical",round((g[g.y==0].fixed>0).mean(),2),"| files with any error mark",round(((g.star+g.omitted)[g.y==1]>0).mean(),2),round(((g.star+g.omitted)[g.y==0]>0).mean(),2))
clean=((X.fixed.fillna(0)==0)).to_numpy()
for l in m.LABS:
    a,b=(X.lab!=l).to_numpy()&clean,(X.lab==l).to_numpy()&clean; d=X[b]; f=lambda c: m.fit_score(X[a],X[b],Z[a],Z[b],c)
    print("no typed corrections:",m.NAME[l],len(d),"problem",int(d.y.sum()),"| + surprise",gain(d,f(C),f(C+["surprise"])),"| + kinds + surprise",gain(d,f(C),f(C+m.KIND+["surprise","small"])))
