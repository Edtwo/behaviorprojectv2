#!/usr/bin/env python3
# FirstWords - numbers for the simple improved version (code by Claude, 2026-12-23). PRACTICE: children used before, version
# picked after seeing results, no pass mark, not in the tally.
# Three measures (sentence length, word variety, word surprise) against 60 local typical children of about the same age.
# Score = average distance from what those 60 predict for the child's age. Line = top 1 in 5 of the 60, who are then left out.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_simple_version.py   -> results/simple_version.csv, totals only
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_richer_model as m
OLD,NEW,LEN=["mluw","mattr50"],["mluw","mattr50","surprise"],["mluw"]  # LEN = sentence length alone, the simplest measure
def data():
    F,_=m.measures(); F["age"]=F.age.astype(float); e=F.eth.astype(str).str.lower(); F["g"]=np.where(e.str.contains("afric"),"Black",np.where(e.isin(["white","european american"]),"white","other")); return F
def surprise(G):  # average word surprise by group, and the gap after allowing for age (line fitted on the typical children)
    y=G.y.to_numpy(); s,a=G.surprise.to_numpy(float),G.age.to_numpy(float); q=np.random.default_rng(0); k,c=np.polyfit(a[y==0],s[y==0],1); d=s-k*a-c; p,o=d[y==1],d[y==0]
    B=np.percentile([q.choice(p,len(p)).mean()-q.choice(o,len(o)).mean() for _ in range(2000)],[2.5,97.5]); return [("surprise problem",s[y==1].mean(),None,None),("surprise typical",s[y==0].mean(),None,None),("surprise gap, age allowed for",p.mean()-o.mean(),*B)]
def one(M,a,i): b=np.linalg.lstsq(np.c_[np.ones(len(i)),a[i]],M[i],rcond=None)[0]; R=M-np.c_[np.ones(len(a)),a]@b; s=(R/R[i].std(0)).mean(1); return s,np.quantile(s[i],.8)
def part(job):
    X,seed,B,boot=job; r=np.random.default_rng(seed); y=X.y.to_numpy(); a=X.age.to_numpy(); G=X.g.to_numpy(); ty,pr,mid=(np.flatnonzero(y==v) for v in (0,1,-1)); out=[]
    MM={n:X[c].to_numpy(float)*[-1 if z in OLD else 1 for z in c] for n,c in (("old",OLD),("new",NEW),("length",LEN))}
    for _ in range(B):
        t=r.permutation(ty); i,rest=t[:60],t[60:]; p,q=(r.choice(pr,len(pr)),r.choice(rest,len(rest))) if boot else (pr,rest); d={}
        for n,M in MM.items():
            s,k=one(M,a,i); yy=np.r_[np.ones(len(p),int),np.zeros(len(q),int)]; d|={f"{n} score":m.auc(yy,np.r_[s[p],s[q]]),f"{n} caught":(s[p]>k).mean(),f"{n} flagged":(s[q]>k).mean()}
            if len(mid): d[f"{n} between"]=(s[mid]>k).mean()
            for w in ("Black","white"):
                if (G[q]==w).any(): d[f"{n} flagged {w}"]=(s[q[G[q]==w]]>k).mean()
                if (G[p]==w).any(): d[f"{n} caught {w}"]=(s[p[G[p]==w]]>k).mean()
        d["gain"]=d["new score"]-d["old score"]; d["gain caught"]=d["new caught"]-d["old caught"]; d["gain over length"]=d["new score"]-d["length score"]; out.append(d)
    return pd.DataFrame(out)
if __name__=="__main__":
    F=data(); J=[(F[F.lab==l].reset_index(drop=True),s,500,b) for l in m.LABS for b in (False,True) for s in range(4)]
    with ProcessPoolExecutor(6) as ex: Q=list(ex.map(part,J))
    rows=[]
    for k,l in enumerate(m.LABS):
        a,b=(pd.concat(Q[8*k+4*z:8*k+4*z+4]) for z in (0,1))
        for w in a.columns: rows.append(dict(place=m.NAME[l],what=w,value=a[w].mean(),lo=b[w].quantile(.025),hi=b[w].quantile(.975)))
        rows+= [dict(place=m.NAME[l],what=f"n {t}",value=int(v)) for t,v in (("problem",(J[8*k][0].y==1).sum()),("typical",(J[8*k][0].y==0).sum()),("typical Black",((J[8*k][0].y==0)&(J[8*k][0].g=="Black")).sum()),("typical white",((J[8*k][0].y==0)&(J[8*k][0].g=="white")).sum()))]
        rows+=[dict(place=m.NAME[l],what=w,value=v,lo=x,hi=z) for w,v,x,z in surprise(J[8*k][0])]
    T=pd.DataFrame(rows); T.to_csv(os.path.join(m.ROOT,"results/simple_version.csv"),index=False); print(T.assign(t=[f"{r.value:.3f} [{r.lo:.3f}, {r.hi:.3f}]" for r in T.itertuples()]).pivot(index="what",columns="place",values="t").to_string())
    for w in ("gain","gain over length"): print("average",w,round(T[T.what==w].value.mean(),3),np.percentile(sum(pd.concat(Q[8*k+4:8*k+8])[w].to_numpy() for k in range(3))/3,[2.5,97.5]).round(3))
