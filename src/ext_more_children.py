#!/usr/bin/env python3
# FirstWords - does learning from more children sort better? (code written by Claude, 2026-12-23)
# CHECKED AFTERWARDS: no pass mark, not in the test tally. Totals only; never prints a child's words, ID or birthdate.
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, poster_figures_detector as P; os.chdir(P.ROOT)
import ext_fresh_us as f, ext_detector_followups as e
C=P.C
def curve(job):
    name,tr,te=job; r=np.random.default_rng(1); out=[]; y=tr.y.to_numpy(); a,b=np.flatnonzero(y==1),np.flatnonzero(y==0); sh=len(a)/len(y)
    for n in (40,80,160,320,640,len(y)):
        if n>len(y): continue
        q=[]
        for _ in range(1 if n==len(y) else 200):
            k=max(5,round(n*sh)); i=np.r_[r.choice(a,min(k,len(a)),False),r.choice(b,min(n-k,len(b)),False)]
            q.append(P.auc(te.y.to_numpy(),f.mk().fit(tr.iloc[i][C],y[i]).decision_function(te[C])))
        out.append((n,np.mean(q)))
    return name,len(te),out
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        a,b,c=ex.submit(P.load,"canada"),ex.submit(P.load,"usa"),ex.submit(e.all_new,0); ca,us,al=a.result(),b.result(),c.result(); new=al[al.y>=0].reset_index(drop=True)
        k=C+["y"]; ca2=ca[k].astype(float); us2=us[k].astype(float); n2=new[k].astype(float)
        J=[("Canada + first US lab -> new US",pd.concat([ca2,us2],ignore_index=True),n2),("Canada + new US -> first US lab",pd.concat([ca2,n2],ignore_index=True),us2),("both US groups -> Canada",pd.concat([us2,n2],ignore_index=True),ca2)]
        for n,m,o in ex.map(curve,J): print(f"{n:34s} tested on {m}: "+"  ".join(f"{i}:{v:.3f}" for i,v in o))
    m=f.mk().fit(ca[C],ca.y); s=m.decision_function(new[C]); y=new.y.to_numpy(); print("check, must be .740:",round(P.auc(y,s),3))
    nw=new.nw.to_numpy(); q=np.median(nw); print("words per child, median",int(q)); r=np.random.default_rng(0)
    for t,g in (("fewer words",nw<q),("more words",nw>=q)):
        z=[P.auc(y[g][i],s[g][i]) for i in (r.integers(0,g.sum(),g.sum()) for _ in range(1500))]; print(f"   {t}: {int(y[g].sum())} with a problem of {g.sum()}, AUC {P.auc(y[g],s[g]):.3f} [{np.percentile(z,2.5):.2f}, {np.percentile(z,97.5):.2f}]")
