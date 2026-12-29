#!/usr/bin/env python3
# FirstWords - at the same language test score, does version 2 still read Black children as weaker?   (code by Claude, 2026-12-24)
# RULES, written and committed before any of these numbers were computed. Practice: these children were used before. Not in the tally.
#   Children: the new US group (LDbase), Black, white and other, with an oral language test score (WJ IV), in-between children included.
#   Seen before writing this: only column names, group sizes, and how many children have each code for mother's education (1 to 7).
#   Already known: typical Black children are flagged 28% against 19% here (first US lab: 42% against 17%).
#   Score: version 2, 500 setups of 60 typical children who are not scored in that setup, averaged per child, in spreads (SD) of typical children.
#   RULE A: straight-line model, score = test score + age + group. "Leftover" = Black minus white at the same test score and age.
#       SAME LEVEL if its whole 95% range is between -0.33 and +0.33 spreads.  READS BLACK CHILDREN AS WEAKER if the range is above 0.
#       Neither: NOT SETTLED. Both can be true: then it is a small but real difference, and that is what we say.
#   RULE B: "typical" redefined the first lab's way (no school plan and no parent's concern, test score ignored), setup children too.
#       LABELS WIDEN THE GAP if the Black-white gap in false flags grows by at least 4 points and the 95% range of the growth is above 0.
#   Also reported, no rule: A with a curve for test score, with mother's education, with the test treated as only 90% reliable (an imperfect
#       test cannot remove all of a real difference), and for sentence length alone and length and variety.
#   Must be said with any result: the test may itself be unfair to Black children, so this can explain the gap but not excuse it.
#       Never say that flagged typical Black children "really have" a disorder.
#   .venv/bin/python src/ext_same_score.py fake ; FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_same_score.py run   -> results/same_score.csv, totals only
import os,sys,csv,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=os.path.join(ROOT,"results/same_score.csv")
SETS={"version 2":["mluw","mattr50","surprise"],"length and variety":["mluw","mattr50"],"length alone":["mluw"]}
def one(M,a,i): b=np.linalg.lstsq(np.c_[np.ones(len(i)),a[i]],M[i],rcond=None)[0]; R=M-np.c_[np.ones(len(a)),a]@b; s=(R/R[i].std(0)).mean(1); return s,np.quantile(s[i],.8)
def per_child(X,cols,typical,n=500):                          # average score (in SDs of typical children) and how often each child is flagged
    M=X[cols].to_numpy(float)*[-1 if c!="surprise" else 1 for c in cols]; a=X.age.to_numpy(float); t=np.flatnonzero(typical); r=np.random.default_rng(0); S,K=[],[]
    for _ in range(n):
        i=r.choice(t,60,replace=False); s,k=one(M,a,i); f=(s>k).astype(float); s=s.copy(); s[i]=f[i]=np.nan; S.append(s); K.append(f)
    s=np.nanmean(S,0); return (s-s[t].mean())/s[t].std(),np.nanmean(K,0)
def leftover(X,s,extra=(),curve=False):
    o=(X.oral-100)/15; Z=[np.ones(len(X)),X.g=="Black",X.g=="other",o,X.age/12]+([o**2] if curve else [])+[X.edu==e for e in extra]
    return np.linalg.lstsq(np.column_stack(Z).astype(float),s,rcond=None)[0][1]
def shrink(X,rel=.9): o=X.oral.groupby(X.g).transform("mean"); return X.assign(oral=o+rel*(X.oral-o))
def analyse(X,B=2000,save=False):
    X=X.reset_index(drop=True); q=np.random.default_rng(1); rows=[]; H=X[X.oral.notna()].reset_index(drop=True); lo_hi=lambda v:np.nanpercentile(v,[2.5,97.5])
    add=lambda what,v,b=None,n=None:(rows.append(dict(what=what,value=v,lo=(lo_hi(b)[0] if b is not None else np.nan),hi=(lo_hi(b)[1] if b is not None else np.nan),n=n)))
    for g in ("Black","white"): add(f"children with a test score, {g}",(H.g==g).sum()); add(f"average test score, {g}",H.oral[H.g==g].mean())
    J=[q.integers(0,len(H),len(H)) for _ in range(B)]; E=[e for e in sorted(H.edu.unique()) if e!="mid"]; main=None
    for name,c in SETS.items():
        s=per_child(H,c,H.y==0)[0]; b,w=(H.g=="Black").to_numpy(),(H.g=="white").to_numpy()
        add(f"{name}: difference before allowing for test score",s[b].mean()-s[w].mean(),[s[j][b[j]].mean()-s[j][w[j]].mean() for j in J])
        T=[("LEFTOVER at the same test score",{},H)]+([("leftover, curve for test score",dict(curve=True),H),("leftover, mother's education too",dict(extra=E),H),("leftover, test only 90% reliable",{},shrink(H))] if name=="version 2" else [])
        for what,k,D in T:
            z=[leftover(D.iloc[j],s[j],**k) for j in J]; v=leftover(D,s,**k); add(f"{name}: {what}",v,z)
            if main is None: main=(v,*lo_hi(z))
    old,new=(X.y==0).to_numpy(),((X.iep==0)&(X.worry==0)).to_numpy(); F={}
    for n,t in (("test score needed",old),("test score ignored",new)): F[n]=per_child(X,SETS["version 2"],t)[1]; add(f"typical children, {n}: Black",(t&(X.g=="Black")).sum()); add(f"typical children, {n}: white",(t&(X.g=="white")).sum())
    G=X.g.to_numpy(); gap=lambda f,t,j:f[j][t[j]&(G[j]=="Black")].mean()-f[j][t[j]&(G[j]=="white")].mean(); L=np.arange(len(X)); JJ=[q.integers(0,len(X),len(X)) for _ in range(B)]
    g1,g2=[[gap(F[n],t,j) for j in [L]+JJ] for n,t in (("test score needed",old),("test score ignored",new))]; g1,g2=np.array(g1),np.array(g2)
    add("gap in false flags, test score needed",g1[0],g1[1:]); add("gap in false flags, test score ignored",g2[0],g2[1:]); d=g2-g1; add("GAP GROWS BY",d[0],d[1:])
    T=pd.DataFrame(rows); v,l,h=main; a=" and ".join(x for x,ok in (("SAME LEVEL",l>-.33 and h<.33),("READS BLACK CHILDREN AS WEAKER",l>0)) if ok) or "NOT SETTLED"; b="LABELS WIDEN THE GAP" if d[0]>=.04 and lo_hi(d[1:])[0]>0 else "LABELS DO NOT EXPLAIN IT"
    T["rule"]=""; T.loc[T.what.str.startswith("version 2: LEFTOVER"),"rule"]=a; T.loc[T.what=="GAP GROWS BY","rule"]=b; print(T.round(3).to_string(index=False))
    if save: T.round(4).to_csv(OUT,index=False)
    return a,b
def fake(bias,seed=0,n=560):                                  # made-up children: language level drives the score, plus a set bias
    r=np.random.default_rng(seed); g=r.choice(["Black","white","other"],n,p=[.32,.36,.32]); lev=r.normal(0,1,n)-.5*(g=="Black"); o=100+15*(lev*.95+r.normal(0,.31,n)); p=r.random(n)<1/(1+np.exp(3*(lev+1.3)))
    m=lambda k:k*lev-bias*(g=="Black")+r.normal(0,.8,n); y=np.where((o<=85)&p,1,np.where((o>85)&~p,0,-1)); return pd.DataFrame(dict(g=g,y=y,age=r.uniform(60,119,n),oral=o,iep=p*1,worry=0,edu="mid",mluw=m(.5),mattr50=m(.4),surprise=-m(.5)))
def real():
    import ext_simple_version as v,ext_fresh_us as f; F=v.data(); F=F[F.lab=="usa2"].copy(); _,LEX,FIN=f.old_children(); d=f.new_children(LEX,FIN); F["cid"]=F.cid.astype(str); d["cid"]=d.cid.astype(str)
    X=F.merge(d[["cid","oral","iep","worry"]],on="cid",how="left",validate="1:1"); assert len(X)==len(F)==567 or print("children",len(X)); C=collections.defaultdict(set)
    for r in csv.DictReader(open(os.path.join(ROOT,"data/ldbase/test.csv"),encoding="utf-8-sig",errors="replace")): C[r["Child ID#"].strip()].add(r["mother_edu"].strip())
    e=lambda c:(lambda s:next(iter(s)) if len(s)==1 else "none")(C[c]-{"","---"}); X["edu"]=[{"1":"low","2":"low","3":"low","4":"mid","5":"five","6":"six"}.get(e(c),"none") for c in X.cid]
    print("children",len(X),"| with a test score",int(X.oral.notna().sum()),"| education known",int((X.edu!="none").sum())); return X
if __name__=="__main__":
    k=sys.argv[1] if len(sys.argv)>1 else ""
    if k=="fake": [print("\n=== made-up bias",b,"->",analyse(fake(b),300)) for b in (0,.6)]
    elif k=="run":
        if os.path.exists(OUT): sys.exit("already run: "+OUT)
        analyse(real(),save=True)
    else: sys.exit("fake or run")
