#!/usr/bin/env python3
# FirstWords - three questions judges asked, on Canadian and American children ALREADY used to design the tool. (code written by Claude, 2026-12-23)
# Exploratory descriptions, no pass mark, not counted as tests. The Russian children are NOT scored again. Totals only.
#   luck    English test groups shaped like the Russian one (40 typical, 37 impaired, ages 7-8, drawn with replacement; setup children never judged):
#           how often would the tool score 0.602 or lower just by the luck of a small group?
#   school  one school makes ONE setup: caught and flagged together, and how many setups reach 80% caught with 20% flagged
#   quiet   children who said too little for all three stories counted as flagged, in both groups
# USAGE: .venv/bin/python src/ext_story_screen_luck.py      (results/story_screen_luck.csv)
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from concurrent.futures import ProcessPoolExecutor
from ext_story_screen_followup import Q, left
from ext_story_screen_ranges import sets
SEEN=.6021; N=400
r=lambda d,w,v,lo=np.nan,hi=np.nan,note="": dict(data=d,what=w,value=v,lo=lo,hi=hi,note=note)
def luck(w):
    c=w.split("_")[0]; rng=np.random.default_rng(x.SEED); S=[b for _,b in sets(w)]; A=[]; B=[]; worst=99
    for t in range(N):
        b=S[t%len(S)]; ok=b.scorable&(b.age>=84)&(b.age<108); g0,g1=(np.where(ok&(b.y==v))[0] for v in (0,1)); worst=min(worst,len(g1))
        t0,t1=rng.choice(g0,40),rng.choice(g1,37); te=np.concatenate([t0,t1]); y=b.y[te]; p=np.where((b.y==0)&b.scorable&~np.isin(b.id,b.id[te]))[0]; a=[]
        for _ in range(15):
            su=x.draw(b,rng,p,Q[c]); a.append((x.auc(y,b.score(b.z(su),"T2",te)),x.auc(y,b.score(b.z(su),"sentence",te)),len(su)))
        a=np.array(a); A.append(a[:,0].mean()); B.append(a[:,1].mean())
    A,B=np.array(A),np.array(B); print(w,"setup sizes",set(a[:,2]),"impaired aged 7-8 to draw from",worst,flush=True)
    return [r(w,"luck: AUC in English groups shaped like the Russian one",A.mean(),*np.percentile(A,[2.5,97.5]),f"{N} groups; at least {worst} impaired children to draw from"),r(w,"luck: share of those groups at 0.602 or lower",(A<=SEEN).mean()),r(w,"luck: share of those groups under the 0.75 mark",(A<.75).mean()),
      r(w,"luck: sentence length alone, share at 0.553 or lower",(B<=.5534).mean())]
def school(w):
    c=w.split("_")[0]; rng=np.random.default_rng(x.SEED+1); S=[b for _,b in sets(w)]; V=[]
    for t in range(N):
        b=S[t%len(S)]; su=x.draw(b,rng,quota=Q[c]); te=left(b,su); y=b.y[te]; f=b.flags(su,"T2",te); V.append((np.nanmean(f[y==1]),np.nanmean(f[y==0]),x.caught(y,b.score(b.z(su),"T2",te))))
    c_,a_,e_=np.array(V).T; q=lambda v:np.percentile(v,[5,95])
    out=[r(w,"school: caught, one setup (range: 9 in 10 setups)",c_.mean(),*q(c_)),r(w,"school: typical flagged, one setup (range: 9 in 10 setups)",a_.mean(),*q(a_)),r(w,"school: caught if the line flagged exactly 20% of typical children",e_.mean(),*q(e_)),
      r(w,"school: share of setups with 80% caught or more AND 20% flagged or fewer",((c_>=.8)&(a_<=.2)).mean()),r(w,"school: share of setups with 70% caught or more AND 30% flagged or fewer",((c_>=.7)&(a_<=.3)).mean()),r(w,"school: correlation of caught and flagged across setups",np.corrcoef(c_,a_)[0,1])]
    if w=="Gillam": return out
    k=x.english(c); b=x.Bank(k); T=(("A1","A2","A3"),("B1","B2","B3")) if c=="ENNI" else (tuple(b.st),); n=[]
    for tr in T:
        ok=np.all([b.st[s]["ok"] for s in tr],0); n.append([(b.y==1).sum(),((b.y==1)&~ok).sum(),(b.y==0).sum(),((b.y==0)&~ok).sum()])
    n=np.array(n,float); u1,u0=(n[:,1]/n[:,0]).mean(),(n[:,3]/n[:,2]).mean(); note="impaired, left out, typical, left out, by story set: "+"; ".join(" ".join(str(int(z)) for z in q_) for q_ in n)
    return out+[r(w,"quiet: caught, left-out children counted as flagged",u1+(1-u1)*c_.mean(),note=note),r(w,"quiet: typical flagged, left-out children counted as flagged",u0+(1-u0)*a_.mean(),note=note)]
def go(a): return globals()[a[0]](a[1])
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p: R=[q for l in p.map(go,[(f,w) for f in ("luck","school") for w in ("ENNI","Gillam","Gillam_all3")]) for q in l]
    d=pd.DataFrame(R).round(4); d.to_csv(os.path.join(x.RES,"story_screen_luck.csv"),index=False); print(d.to_string(max_colwidth=95))
