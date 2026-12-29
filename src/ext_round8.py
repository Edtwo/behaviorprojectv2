#!/usr/bin/env python3
# FirstWords - round 8: round 7's mishearing check, repaired (code by Claude, 2026-12-24). CHECKED AFTERWARDS on saved scores, not in the tally.
# Why again: round 7 matched children on the raw share of misheard words. Younger children are misheard more, so each child with DLD was compared with
# typical children almost 2 years younger, and mishearing alone still scored 0.89 inside the matches. The match did not do its job.
# Repair: match on mishearing FOR THEIR AGE (the same age-adjusted score as "heard badly alone"), within 0.25 standard deviations.
# Rules, written before running, one try, reported whatever comes out:
#   the match works only if mishearing alone scores 0.60 or less inside the matches. If not, nothing is claimed either way.
#   if it works: version 2 at 0.80 or more AND ahead of length and variety with a 95% range above 0 = "mishearing is not the whole story".
#   anything lower: the board must give the matched number next to 0.92.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_round8.py   -> results/round8.csv, once
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
import numpy as np,pandas as pd,ext_richer_model as m,ext_simple_version as v
OUT=os.path.join(m.ROOT,"results/round8.csv")
def wrong(k): A,B=[w.lower() for w in k["A_words"]],[w.lower() for w in k["D_words"]]; return sum(max(j-i,q-p) for t,i,j,p,q in SequenceMatcher(None,A,B,autojunk=False).get_opcodes() if t!="equal")/len(A)
def part(job):
    old,new,mis,a,y,c,seed,B,boot=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        t=r.permutation(np.flatnonzero(y==0)); i=t[:60]; q=t[60:][~np.isin(c[t[60:]],c[i])]; p=np.flatnonzero(y==1)
        if boot: p,q=r.choice(p,len(p)),r.choice(q,len(q))
        h=v.one(mis[:,None],a,i)[0]; near=np.abs(h[p][:,None]-h[q][None])<=.25; yr=(a[p][:,None]-a[q][None])/12; use=near.sum(1)>=3; o=dict(dld_with_match=use.mean(),typical_per_child=near.sum(1)[use].mean(),dld_older_years=np.mean([yr[k][near[k]].mean() for k in np.flatnonzero(use)]))
        for n,X in (("version 2",new),("length and variety",old),("heard badly alone",mis[:,None])):
            s=v.one(X,a,i)[0]; w=(s[p][:,None]>s[q][None])+.5*(s[p][:,None]==s[q][None]); o[n+", all"]=w.mean(); o[n+", matched"]=np.mean([(w[k][near[k]]).mean() for k in np.flatnonzero(use)])
        out.append(o|dict(gain_matched=o["version 2, matched"]-o["length and variety, matched"]))
    return pd.DataFrame(out)
if __name__=="__main__":
    if os.path.exists(OUT): sys.exit("already run once: "+OUT)
    K=pickle.load(open(os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/surprise_audio.pkl","rb")); col=lambda n:np.array([k[n] for k in K]); old=-np.c_[col("D_len").astype(float),col("D_var").astype(float)]; new=np.c_[old,[np.mean(k["D_each"]) for k in K]]; arg=(old,new,np.array([wrong(k) for k in K]),col("age").astype(float),col("y"),col("child"))
    with ProcessPoolExecutor(6) as ex: J=[ex.submit(part,(*arg,s,125,b)) for b in (False,True) for s in range(4)]; R=[j.result() for j in J]
    A,Q=pd.concat(R[:4]),pd.concat(R[4:]); T=pd.DataFrame(dict(value=A.mean(),lo=Q.quantile(.025),hi=Q.quantile(.975))); T.round(4).to_csv(OUT); print(T.round(3).to_string())
    print("match works:",bool(T.value["heard badly alone, matched"]<=.6),"| rule met:",bool(T.value["version 2, matched"]>=.8 and T.lo["gain_matched"]>0))
