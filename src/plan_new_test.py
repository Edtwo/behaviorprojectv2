#!/usr/bin/env python3
# FirstWords - planning check for the next one-time test (code by Claude, 2026-12-24). NOT A RESULT, not in the tally, no pass mark.
# Question: if a lab sends N children, how likely is version 2 to pass, if the new place is like one of our three?
# Each draw pretends to be a new lab: 60 typical children set version 2 up and leave, then test children are drawn (with repeats) from the rest.
# Limit: it assumes the new children are as easy to sort as children we already used, and version 2 was picked on those, so real chances may be lower.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/plan_new_test.py   -> results/plan_new_test.csv, totals only
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_richer_model as m,ext_simple_version as v
SIZES=[(75,15),(90,30),(110,50),(129,91),(160,50),(260,100)]   # typical, with a problem. 129 and 91 is the Australian lab's group
BLACK=[10,20,40,80]                                             # typical Black children in the test, against as many white children
def part(job):
    X,place,seed,B=job; r=np.random.default_rng(seed); y,a,g=X.y.to_numpy(),X.age.to_numpy(float),X.g.to_numpy(); M={n:X[c].to_numpy(float)*[-1 if z in v.OLD else 1 for z in c] for n,c in (("old",v.OLD),("new",v.NEW))}; ty,pr=np.flatnonzero(y==0),np.flatnonzero(y==1); out=[]
    for _ in range(B):
        t=r.permutation(ty); i,rest=t[:60],t[60:]; (s,k),(o,_k)=v.one(M["new"],a,i),v.one(M["old"],a,i)
        for nt,nd in SIZES:
            p,q=r.choice(pr,nd),r.choice(rest,nt-60); yy=np.r_[np.ones(nd,int),np.zeros(len(q),int)]; new,old=(m.auc(yy,np.r_[z[p],z[q]]) for z in (s,o))
            out.append((place,"sorting",f"{nt} typical, {nd} with a problem",new,new>=.80,new>=.78,new>=.75,new-old>0,np.nan))
        b,w=rest[g[rest]=="Black"],rest[g[rest]=="white"]
        if len(b)>=10:
            for n in BLACK: d=(s[r.choice(b,n)]>k).mean()-(s[r.choice(w,n)]>k).mean(); out.append((place,"fairness",f"{n} Black and {n} white typical",np.nan,np.nan,np.nan,np.nan,np.nan,d<=.10))
    return pd.DataFrame(out,columns=["place","what","size","score","chance_080","chance_078","chance_075","chance_beats_old","chance_gap_10_or_less"])
if __name__=="__main__":
    F=v.data(); J=[(F[(F.lab==l)&(F.y>=0)].reset_index(drop=True),m.NAME[l],s,500) for l in m.LABS for s in range(4)]
    with ProcessPoolExecutor(6) as ex: T=pd.concat(ex.map(part,J))
    for c in T.columns[3:]: T[c]=T[c].astype(float)
    S=T.groupby(["what","size","place"],sort=False)[list(T.columns[3:])].mean().round(3).reset_index(); S.to_csv(os.path.join(m.ROOT,"results/plan_new_test.csv"),index=False); print(S.to_string(index=False))
