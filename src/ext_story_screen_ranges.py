#!/usr/bin/env python3
# FirstWords - the ranges judges asked for, on Canadian and American children ALREADY used to design the tool. (code written by Claude, 2026-12-23)
# Descriptions, not tests: no pass mark. 200 setups of 60 typical children x 10 redraws of the judged children. Totals only.
# Gives: caught, flagged, likelihood ratios, per 100 children (7 with DLD), Black and white children, sentence length alone.
# USAGE: .venv/bin/python src/ext_story_screen_ranges.py     (about two minutes; results/story_screen_ranges.csv)
import os, sys, time
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from concurrent.futures import ProcessPoolExecutor
from ext_story_screen_followup import Q, left
OUT=x.RES; D,T,PREV=200,10,.07
ETH=dict(Black="African American",white="European American")
def sets(w):
    c=w.split("_")[0]; k=x.english(c)
    if w=="Gillam": return [(k,x.Bank(k))]
    b=x.Bank(k); out=[]
    for tr in ((("A1","A2","A3"),("B1","B2","B3")) if c=="ENNI" else (tuple(b.st),)):
        kk=[dict(q,stories={n:q["stories"][n] for n in tr}) for i,q in enumerate(k) if all(b.st[n]["ok"][i] for n in tr)]; out.append((kk,x.Bank(kk)))
    return out
RAW=["AUC, both measures","AUC, sentence length alone","AUC gain of both over sentence length alone","impaired caught","typical flagged"]
def raw(y,s,l,f,e):
    a,c=x.auc(y,s),x.auc(y,l); r=[a,c,a-c,np.nanmean(f[y==1]),np.nanmean(f[y==0])]
    if e is not None:
        for g in ETH.values(): m=e==g; r+=[np.nanmean(f[m&(y==0)]),np.nanmean(f[m&(y==1)]),x.auc(y[m],s[m])]
    return r
def derive(r):
    r=np.asarray(r); c,a=r[...,3],r[...,4]; tp,fp,tn,fn=100*PREV*c,100*(1-PREV)*a,100*(1-PREV)*(1-a),100*PREV*(1-c)
    d={n:r[...,j] for j,n in enumerate(RAW)}
    d.update({"likelihood ratio, flagged (LR+)":c/a,"likelihood ratio, cleared (LR-)":(1-c)/(1-a),"per 100: flags in all":tp+fp,"per 100: flags that are right":tp,"per 100: typical children flagged":fp,"share of flags that are right":tp/(tp+fp),
      "per 100: cleared in all":tn+fn,"per 100: cleared and really typical":tn,"per 100: impaired children missed":fn,"share of cleared that are really typical":tn/(tn+fn)})
    if r.shape[-1]>5:
        for j,n in enumerate(("typical flagged","impaired caught","AUC")): b,w=r[...,5+j],r[...,8+j]; d.update({f"Black children, {n}":b,f"white children, {n}":w,f"gap Black minus white, {n}":b-w})
    return d
def job(a):
    w,shuf=a; t0=time.time(); rng=np.random.default_rng(x.SEED+shuf); S=sets(w); c=w.split("_")[0]; ids=sorted({i for _,b in S for i in b.id}); lab0={i:int(b.y[j]) for _,b in S for j,i in enumerate(b.id)}
    if not shuf:                                        # array code against the tool itself, one setup
        k,b=S[0]; su=x.draw(b,rng,quota=Q[c]); te=left(b,su); pl=x.ss.setup([k[i] for i in su],use=x.VERSIONS["T2"]); r=[x.ss.score(k[i],pl) for i in te]
        chk=(np.allclose(b.score(b.z(su),"T2",te),[np.nan if q[0] is None else q[0] for q in r],equal_nan=True), np.array_equal(b.flags(su,"T2",te),[np.nan if q[2] is None else float(q[2]) for q in r],equal_nan=True))
    else: chk=None
    V,B,nans=[],[],0; sz=[]
    for _ in range(60 if shuf else D):
        if shuf:
            p=dict(zip(ids,rng.permutation([lab0[i] for i in ids])))
            for _k,b in S: b.y=np.array([p[i] for i in b.id])
        P=[]
        for k,b in S:
            su=x.draw(b,rng,quota=Q[c]); te=left(b,su); Z=b.z(su); f=b.flags(su,"T2",te); nans+=np.isnan(f).sum(); sz.append(len(su))
            P.append((b.id[te],b.y[te],b.score(Z,"T2",te),b.score(Z,"sentence",te),f,np.array([q["eth"] for q in k],object)[te] if c=="Gillam" else None))
        V.append(np.mean([raw(*q[1:]) for q in P],0))
        for _ in range(1 if shuf else T):              # test children resampled by child, same draw for both ENNI sets
            m=dict(zip(ids,np.bincount(rng.integers(0,len(ids),len(ids)),minlength=len(ids)))); v=[]
            for q in P: i=np.repeat(np.arange(len(q[0])),[m[z] for z in q[0]]); v.append(raw(*[None if u is None else u[i] for u in q[1:]]))
            B.append(np.mean(v,0))
    V,B=np.array(V),np.array(B); pt=derive(V.mean(0)); bo=derive(B)
    n=[dict(typical=int(((b.y==0)&b.scorable).sum()),impaired=int(((b.y==1)&b.scorable).sum()),**({f"{g} {t}":int(sum(q["eth"]==e and b.y[i]==yy and b.scorable[i] for i,q in enumerate(k))) for g,e in ETH.items() for yy,t in ((0,"typical"),(1,"impaired"))} if c=="Gillam" else {})) for k,b in S]
    print(w,"SHUFFLED" if shuf else "",n,"setup",set(sz),"unjudged",nans,"matches tool",chk,f"{time.time()-t0:.0f}s",flush=True)
    return [dict(data=w+(" shuffled labels" if shuf else ""),what=q,value=pt[q],lo=np.nanpercentile(bo[q],2.5),hi=np.nanpercentile(bo[q],97.5)) for q in pt]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as p: R=[r for rs in p.map(job,[(w,s) for s in (0,1) for w in ("ENNI","Gillam","Gillam_all3")]) for r in rs]
    d=pd.DataFrame(R).round(4); d.to_csv(os.path.join(OUT,"story_screen_ranges.csv"),index=False)
    for r in d.itertuples(): print(f"{r.data:28}{r.what:48}{r.value:8.3f} [{r.lo:.3f}, {r.hi:.3f}]")
