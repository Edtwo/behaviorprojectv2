# Step 2 of ext_fair_surprise.py (code by Claude, 2026-12-24). Fixes and the rule for keeping one are listed there. Totals only.
import os,pickle; from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,scipy.sparse as sp,ext_simple_version as v
m=v.m; FIX=["none","now","content","middle","capped","local"]                  # none = length and variety only
def capped(o,c): k=np.searchsorted(o[0],c); return (o[1][k]+c*(len(o[0])-k))/len(o[0])
def part(job):
    X,ws,wd,seed,n,boot=job; r=np.random.default_rng(seed); y=X.y.to_numpy(); a=X.age.to_numpy(); g=X.g.to_numpy(); ty,pr=(np.flatnonzero(y==z) for z in (0,1)); out=[]
    base=-X[["mluw","mattr50"]].to_numpy(float); sm=[np.array([w in m.SMALL for w in q]) for q in wd]
    fixed=dict(now=np.array([s.mean() for s in ws]),content=np.array([s[~k].mean() for s,k in zip(ws,sm)]),middle=np.array([np.median(s) for s in ws])); so=[(np.sort(s),np.r_[0,np.cumsum(np.sort(s))]) for s in ws]
    vo={w:j for j,w in enumerate(sorted({w for q in wd for w in q}))}; ro=np.repeat(np.arange(len(wd)),[len(q) for q in wd]); co=np.array([vo[w] for q in wd for w in q]); sh=(len(wd),len(vo))
    S=sp.csr_matrix((np.concatenate(ws),(ro,co)),sh); N=sp.csr_matrix((np.ones(len(co)),(ro,co)),sh)
    for _ in range(n):
        t=r.permutation(ty); i,rest=t[:60],t[60:]; p,q=(r.choice(pr,len(pr)),r.choice(rest,len(rest))) if boot else (pr,rest); d={}
        c=np.quantile(np.concatenate([ws[k] for k in i]),.9); T,C=np.asarray(S[i].sum(0)).ravel(),np.asarray(N[i].sum(0)).ravel(); ok=C>=5; mu=np.where(ok,T/np.maximum(C,1),0); loc=(S@ok-N@mu)/np.maximum(N@ok,1)
        Si,Ni=S[i].toarray(),N[i].toarray(); Ct=C-Ni; oi=Ct>=5; mi=np.where(oi,(T-Si)/np.maximum(Ct,1),0); loc[i]=((Si*oi).sum(1)-(Ni*mi).sum(1))/np.maximum((Ni*oi).sum(1),1)   # a setup child is never compared with their own words
        M=fixed|dict(capped=np.array([capped(o,c) for o in so]),local=loc)
        for f in FIX:
            s,k=v.one(base if f=="none" else np.c_[base,M[f]],a,i); yy=np.r_[np.ones(len(p),int),np.zeros(len(q),int)]
            d|={(f,"score"):m.auc(yy,np.r_[s[p],s[q]]),(f,"caught"):(s[p]>k).mean(),(f,"flagged"):(s[q]>k).mean()}
            for w in ("Black","white"):
                if (g[q]==w).any() and (g[p]==w).any(): d|={(f,f"flagged {w}"):(s[q[g[q]==w]]>k).mean(),(f,f"caught {w}"):(s[p[g[p]==w]]>k).mean()}
            if (f,"flagged Black") in d and (f,"flagged white") in d: d[f,"gap"]=d[f,"flagged Black"]-d[f,"flagged white"]
            for w in ("score","caught","flagged Black","gap"):
                if f not in ("none","now") and (f,w) in d and ("now",w) in d: d[f,w+" change"]=d[f,w]-d["now",w]
        out.append(d)
    return pd.DataFrame(out)
def main():
    F=v.data(); Z=pickle.load(open(os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/word_surprise_en.pkl","rb")); assert len(F)==len(Z["surprise"]) and np.allclose([s.mean() for s in Z["surprise"]],F.surprise,atol=.05); J=[]; L=["usa1","usa2","canada"]
    for l in L:
        k=np.flatnonzero((F.lab==l)&(F.y>=0)); X=F.iloc[k].reset_index(drop=True); ws=[Z["surprise"][j] for j in k]; wd=[Z["words"][j] for j in k]; J+=[(X,ws,wd,s,75,b) for b in (False,True) for s in range(4)]
    with ProcessPoolExecutor(6) as ex: Q=list(ex.map(part,J))
    R=[]
    for j,l in enumerate(L):
        A,B=(pd.concat(Q[8*j+4*z:8*j+4*z+4]) for z in (0,1)); R+=[dict(place=m.NAME[l],fix=f,what=w,value=A[f,w].mean(),lo=B[f,w].quantile(.025),hi=B[f,w].quantile(.975)) for f,w in A.columns]
    T=pd.DataFrame(R); T.to_csv(os.path.join(m.ROOT,"results/fair_surprise.csv"),index=False)
    for w in ("score","caught","flagged","flagged Black","flagged white","gap","caught Black","caught white"): print("\n"+w+"\n"+T[T.what==w].pivot(index="fix",columns="place",values="value").reindex(FIX).round(3).to_string())
    print("\nchange from now, with range"); print(T[T.what.str.contains("change")].assign(t=lambda q:[f"{a:+.3f} [{b:+.3f}, {c:+.3f}]" for a,b,c in zip(q.value,q.lo,q.hi)]).pivot(index=["what","fix"],columns="place",values="t").to_string())
    P=T.pivot_table(index="fix",columns=["what","place"],values="value"); us=[m.NAME["usa1"],m.NAME["usa2"]]
    for f in FIX[2:]: fewer=all(P.loc[f,("flagged Black",u)]<P.loc["now",("flagged Black",u)] for u in us); ds,dc=(P.loc[f,w].mean()-P.loc["now",w].mean() for w in ("score","caught")); print(f"{f:8s} fewer in both US groups: {fewer} | average score {ds:+.3f} | caught {100*dc:+.1f} points | KEEP: {bool(fewer and ds>=-.01 and dc>=-.03)}")
