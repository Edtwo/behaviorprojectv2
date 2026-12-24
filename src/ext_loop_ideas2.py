#!/usr/bin/env python3
# FirstWords - more ideas from the Dec 24 research agents (code by Claude). PRACTICE on children used before: not in the tally. Totals only.
# Rules written before running:
# RARITY   a sham for word surprise: how rare each word is among the 60 local typical children, with no language model.
#          Word surprise EARNS ITS PLACE if version 2 beats the same tool with rarity instead by at least 0.02 in two of three groups.
# GRAMMAR  grammar judged by what is normal locally: a grammar corrector's change (for example "adds is") counts as a mistake only if
#          fewer than 1 in 4 of the 60 local typical children have it. Score = share of sentences with no counted change, added to
#          version 2 as a fourth measure. KEEP if the average score in the two US groups rises by at least 0.02 with the 95% range
#          above 0 AND the Black-white gap is no bigger in either group. Compared with counting every change.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_loop_ideas2.py
import os,sys,re,pickle,difflib,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,scipy.sparse as sp,ext_loop_ideas as L
v,m=L.v,L.m
def kinds(a,b):                                               # the set of change types in one sentence
    out=set()
    if m.SAME("".join(a),"".join(b)): return out
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=="equal": continue
        x,y=a[i:j],b[k:l]
        while x and y:
            p,q=x.pop(0),y.pop(0)
            if m.SAME(p,q): continue
            if m.stem(p,q): out.add("ending "+(re.sub("^"+re.escape(os.path.commonprefix([p,q])),"",p) or "none")+">"+(q[len(os.path.commonprefix([p,q])):] or "none"))
            elif p in m.SMALL|m.BE or q in m.SMALL|m.BE: out.add(p+">"+q)
            else: out.add("other word")
        out|={"adds "+(w if w in m.SMALL|m.BE else "a word") for w in y}|{"drops "+(w if w in m.SMALL|m.BE else "a word") for w in x}
    return out
def prep(F):
    P=pickle.load(open(L.W+"fixed.pkl","rb")); D=pickle.load(open(L.W+"kids2.pkl","rb")).loc[F.index]; memo={}; out=[]
    def nice(c): t=" ".join("I" if w=="i" else "I'"+w[2:] if w.startswith("i'") else w for w in c); return t[0].upper()+t[1:]+"."
    for g in D.g:
        k=[]
        for s in g:
            if len(s)<3: continue
            z=nice(s)
            if z not in memo: memo[z]=kinds(m.tok(z),m.tok(P[z]))
            k.append(memo[z])
        out.append(k)
    return out
def part(job):
    X,seed,n,boot=job; r=np.random.default_rng(seed); y=X.y.to_numpy(); a=X.age.to_numpy(); g=X.g.to_numpy(); M=X[L.V2].to_numpy(float)*L.SIGN; ty,pr=(np.flatnonzero(y==z) for z in (0,1)); out=[]
    vo={w:j for j,w in enumerate(sorted({w for q in X.words for w in q}))}; ro=np.repeat(np.arange(len(X)),[len(q) for q in X.words]); co=np.array([vo[w] for q in X.words for w in q]); N=sp.csr_matrix((np.ones(len(co)),(ro,co)),(len(X),len(vo))); nw=np.asarray(N.sum(1)).ravel(); V=len(vo)
    ks=sorted({z for q in X.kinds for s in q for z in s}); kx={z:j for j,z in enumerate(ks)}; H=np.zeros((len(X),len(ks)),np.float32)
    for i,q in enumerate(X.kinds): H[i,[kx[z] for s in q for z in s]]=1
    S=[[[kx[z] for z in s] for s in q] for q in X.kinds]; every=np.array([np.mean([not s for s in q]) for q in S])
    for _ in range(n):
        t=r.permutation(ty); i,rest=t[:60],t[60:]; p,q=(r.choice(pr,len(pr)),r.choice(rest,len(rest))) if boot else (pr,rest); d={}; yy=np.r_[np.ones(len(p),int),np.zeros(len(q),int)]
        T=np.asarray(N[i].sum(0)).ravel(); f=lambda c,s: -np.log2((c+.5)/(s+.5*V)); rare=N@f(T,T.sum())/nw; Ni=N[i].toarray(); rare[i]=(Ni*f(T-Ni,(T.sum()-nw[i])[:,None])).sum(1)/nw[i]
        h=H[i].sum(0); ok=h>=15; loc=np.array([np.mean([all(ok[z] for z in s) for s in q]) for q in S])
        for b,k in enumerate(i): o=(h-H[k])>=14.75; loc[k]=np.mean([all(o[z] for z in s) for s in S[k]])
        for w,Q in (("length and variety",M[:,:2]),("version 2",M),("rarity instead",np.c_[M[:,:2],rare]),("+ local grammar",np.c_[M,-loc]),("+ all changes",np.c_[M,-every])): sc,c=v.one(Q,a,i); d|={(w,z):x for z,x in L.summary(yy,sc,c,g,p,q).items()}
        d["version 2","score minus rarity"]=d["version 2","score"]-d["rarity instead","score"]; d["rules","change types forgiven"]=ok.sum()
        for w in ("+ local grammar","+ all changes"):
            for z in ("score","caught","gap"):
                if (w,z) in d: d[w,z+" change"]=d[w,z]-d["version 2",z]
        out.append(d)
    return pd.DataFrame(out)
if __name__=="__main__":
    F=L.load(); F["kinds"]=prep(F); G={l:F[F.lab==l].reset_index(drop=True) for l in L.LABS}; J=[(G[l],s,40,b) for l in L.LABS for b in (False,True) for s in range(4)]
    with ProcessPoolExecutor(6) as ex: Q=list(ex.map(part,J))
    R=[]; B={l:pd.concat(Q[8*j+4:8*j+8]) for j,l in enumerate(L.LABS)}
    for j,l in enumerate(L.LABS): A=pd.concat(Q[8*j:8*j+4]); R+=[dict(place=m.NAME[l],version=f,what=w,value=A[f,w].mean(),lo=B[l][f,w].quantile(.025),hi=B[l][f,w].quantile(.975)) for f,w in A.columns]
    T=pd.DataFrame(R); T.round(4).to_csv(os.path.join(m.ROOT,"results/loop_grammar_rarity.csv"),index=False); K=T.assign(t=[f"{a:.3f} [{b:.2f},{c:.2f}]" for a,b,c in zip(T.value,T.lo,T.hi)])
    print(K[~K.what.isin(["flagged","flagged Black","flagged white"])].pivot(index=["what","version"],columns="place",values="t").to_string())
    for w in ("+ local grammar","+ all changes"): z=(B["usa1"][w,"score change"].to_numpy()+B["usa2"][w,"score change"].to_numpy())/2; print(w,"US average change",round(T[(T.version==w)&(T.what=="score change")&(T.place!="Canada")].value.mean(),4),np.percentile(z,[2.5,97.5]).round(3))
