#!/usr/bin/env python3
# FirstWords - ideas from the Dec 24 research agents (code by Claude). PRACTICE on children used before: not in the tally. Totals only.
# Rules written before running:
# CONTENT  a story content score that teaches itself: the list = content words (not small grammar words) that at least half of the
#          60 local typical children say; a child's score = share of the list they say (setup children: list from the other 59).
#          Added to version 2 as a fourth measure, equal weight. KEEP if the average score rises by at least 0.02 with the 95% range
#          above 0, it beats adding the plain number of words instead, and the Black-white gap widens by no more than 2 points.
# CARD     how sure is the setup? With n typical children (10, 15, 20, 30, 60), 1,000 random setups each: does the real share of other
#          typical children flagged match what plain math predicts, k/(n+1) with its spread? HOLDS if the average is within
#          3 points and the spread within 5 points in all three groups.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_loop_ideas.py content|card
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_simple_version as v
m=v.m; W=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; LABS=["usa1","usa2","canada"]; V2=["mluw","mattr50","surprise"]; SIGN=np.array([-1,-1,1.])
def load():
    F=v.data(); D=pickle.load(open(W+"kids2.pkl","rb")); assert (F.cid.values==D.cid.values).all(); F["words"]=[[w for q in s for w in q] for s in D.s]; return F[F.y>=0]
def summary(yy,s,k,g,p,q):
    d=dict(score=m.auc(yy,np.r_[s[p],s[q]]),caught=(s[p]>k).mean(),flagged=(s[q]>k).mean())
    if (g[q]=="Black").any() and (g[q]=="white").any(): d["flagged Black"]=(s[q[g[q]=="Black"]]>k).mean(); d["flagged white"]=(s[q[g[q]=="white"]]>k).mean(); d["gap"]=d["flagged Black"]-d["flagged white"]
    return d
def content(job):
    X,seed,n,boot=job; r=np.random.default_rng(seed); y=X.y.to_numpy(); a=X.age.to_numpy(); g=X.g.to_numpy(); M=X[V2].to_numpy(float)*SIGN; ty,pr=(np.flatnonzero(y==z) for z in (0,1)); out=[]
    vo=sorted({w for q in X.words for w in q if w not in m.SMALL and len(w)>2}); ix={w:j for j,w in enumerate(vo)}; Z=np.zeros((len(X),len(vo)),bool)
    for i,q in enumerate(X.words): Z[i,[ix[w] for w in set(q) if w in ix]]=True
    nw=np.log([len(q) for q in X.words]); Z=Z.astype(np.float32)
    for _ in range(n):
        t=r.permutation(ty); i,rest=t[:60],t[60:]; p,q=(r.choice(pr,len(pr)),r.choice(rest,len(rest))) if boot else (pr,rest); c=Z[i].sum(0); L=c>=30; s=Z[:,L].mean(1)
        ci=c-Z[i]; Li=ci>=29.5; s[i]=(Z[i]*Li).sum(1)/Li.sum(1); d={}; yy=np.r_[np.ones(len(p),int),np.zeros(len(q),int)]
        for f,Q in (("version 2",M),("+ content",np.c_[M,-s]),("+ number of words",np.c_[M,-nw]),("content alone",-s[:,None])): sc,k=v.one(Q,a,i); d|={(f,w):x for w,x in summary(yy,sc,k,g,p,q).items()}
        d["list","words"]=L.sum()
        for f in ("+ content","+ number of words"):
            for w in ("score","caught","gap"):
                if (f,w) in d: d[f,w+" change"]=d[f,w]-d["version 2",w]
        out.append(d)
    return pd.DataFrame(out)
def card(job):
    X,n,seed,R=job; r=np.random.default_rng(seed); y=X.y.to_numpy(); a=X.age.to_numpy(); M=X[V2].to_numpy(float)*SIGN; ty,pr=(np.flatnonzero(y==z) for z in (0,1)); out=[]; k=int(.2*(n+1))
    for _ in range(R):
        t=r.permutation(ty); i,rest=t[:n],t[n:]; A=np.c_[np.ones(n),a[i]]; H=A@np.linalg.pinv(A); b=np.linalg.lstsq(A,M[i],rcond=None)[0]; e=M[i]-A@b; sd=np.sqrt((e**2).sum(0)/(n-2)); loo=(e/(1-np.diag(H))[:,None]/sd).mean(1); s=((M-np.c_[np.ones(len(a)),a]@b)/sd).mean(1); line=np.sort(loo)[-k]
        out.append(((s[rest]>=line).mean(),(s[pr]>=line).mean()))
    return np.array(out)
if __name__=="__main__":
    F=load(); K=sys.argv[1]; G={l:F[F.lab==l].reset_index(drop=True) for l in LABS}
    if K=="content":
        J=[(G[l],s,50,b) for l in LABS for b in (False,True) for s in range(4)]
        with ProcessPoolExecutor(6) as ex: Q=list(ex.map(content,J))
        R=[]; B={l:pd.concat(Q[8*j+4:8*j+8]) for j,l in enumerate(LABS)}
        for j,l in enumerate(LABS): A=pd.concat(Q[8*j:8*j+4]); R+=[dict(place=m.NAME[l],version=f,what=w,value=A[f,w].mean(),lo=B[l][f,w].quantile(.025),hi=B[l][f,w].quantile(.975)) for f,w in A.columns]
        T=pd.DataFrame(R); T.round(4).to_csv(os.path.join(m.ROOT,"results/loop_content.csv"),index=False); print(T.pivot_table(index=["what","version"],columns="place",values="value").round(3).to_string())
        for f in ("+ content","+ number of words"): z=sum(B[l][f,"score change"].to_numpy() for l in LABS)/3; print(f,"average change",round(T[(T.version==f)&(T.what=="score change")].value.mean(),4),np.percentile(z,[2.5,97.5]).round(3))
    if K=="card":
        N=(10,15,20,30,60); J=[(G[l],n,0,1000) for l in LABS for n in N]
        with ProcessPoolExecutor(6) as ex: Q=list(ex.map(card,J))
        R=[]
        for (X,n,_,_),q in zip(J,Q):
            k=int(.2*(n+1)); e=k/(n+1); rest=(X.y==0).sum()-n; sd=np.sqrt(e*(1-e)*(1/(n+2)+(1/rest)*(1-1/(n+2)))); R.append(dict(place=m.NAME[X.lab[0]],n=n,predicted=e,flagged=q[:,0].mean(),predicted_spread=sd,spread=q[:,0].std(),lo=np.quantile(q[:,0],.025),hi=np.quantile(q[:,0],.975),caught=q[:,1].mean(),caught_lo=np.quantile(q[:,1],.025),caught_hi=np.quantile(q[:,1],.975)))
        T=pd.DataFrame(R); T["holds"]=((T.flagged-T.predicted).abs()<=.03)&((T.spread-T.predicted_spread).abs()<=.05); T.round(4).to_csv(os.path.join(m.ROOT,"results/loop_card.csv"),index=False); print(T.round(3).to_string(index=False)); print("HOLDS everywhere:",bool(T.holds.all()))
