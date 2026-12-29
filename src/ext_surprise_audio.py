#!/usr/bin/env python3
# FirstWords - does version 2 (with word surprise) work from RECORDINGS, with nobody helping?   (code by Claude, 2026-12-24)
# RULES, written and committed before word surprise was computed for any machine transcript:
#   - the same 290 Canadian test recordings, machine words, sentence breaks and speaker choices as ISS-41 (version D). Nothing is
#     transcribed again. These children were used before, typed and recorded, so this is a PLANNED CHECK ON USED CHILDREN,
#     not a test on unseen ones. The recogniser may "correct" a child's grammar, which would hide word surprise.
#   - version 2 exactly as in ext_simple_version.py: sentence length, word variety, word surprise (Qwen2.5-1.5B), 60 typical
#     children from these same recordings for setup, straight line by age, equal weights, flag line = top 1 in 5 of the 60.
#     500 random setups; the 60 are never scored. Fillers and repeated runs of words are dropped as in version 2.
#   - too little speech found: scored as an average typical child, as in ISS-41
#   TEST 1, it works: score (AUC) at least 0.80 and lower end of its 95% range at least 0.70
#   TEST 2, word surprise still helps: at least +0.02 over length and variety alone, with the 95% range above 0
#   Also reported, no pass mark: the same from typed stories, sentence length alone, caught, flagged.
#   One run. Both tests go in the tally (docs/EVERY_TEST.md), pass or fail.
#   1  FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_surprise_audio.py texts     (private file, words never printed)
#   2  FIRSTWORDS_WORK=data/private_work python src/ext_surprise_audio.py words                (environment with torch)
#   3  FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_surprise_audio.py run        -> results/surprise_audio.csv, once
import os,sys,json,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
B=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; F=B+"surprise_audio.pkl"; OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"results/surprise_audio.csv")
def texts():
    import ext_enni_audio as ea,ext_fresh_us as f,ext_richer_prep as p
    d=ea.children(); d=d[d.ok].reset_index(drop=True); t=ea.split(d); S=json.load(open(os.path.join(ea.CACHE,"settings.json"))); R=[ea.Rec(r,S["size"]) for r in d.itertuples()]; clf=ea.speaker_model([r for r,i in zip(R,t) if i]); T=[r for r,i in zip(R,t) if not i]; assert len(T)==290
    out=[]
    for r,x in zip(T,d[~t].itertuples()):
        v=ea.versions(r,ea.word_speaker(r,clf),tuple(S["cfg"])); k=dict(child=str(x.child),y=int(x.y),age=float(x.age))
        for a in "AD": m=ea.feats(v[a],x.age); k|={a+"_len":m[0],a+"_var":m[1],a+"_words":[w for u in v[a] for w in p.once([z for z in u if z not in f.FILL])]}
        out.append(k)
    pickle.dump(out,open(F,"wb")); print("recordings",len(out),"| children",len({k["child"] for k in out}),"| with a disorder",sum(k["y"] for k in out),"| words found, typed and machine",*(sum(len(k[a+"_words"]) for k in out) for a in "AD"),"| too little speech",sum(np.isnan(k["D_len"]) for k in out))
def words():
    import ext_fair_surprise as s; K=pickle.load(open(F,"rb")); Z=s.each_word([k[a+"_words"] for k in K for a in "DA"])
    for i,k in enumerate(K): k["D_each"],k["A_each"]=Z[2*i],Z[2*i+1]
    pickle.dump(K,open(F,"wb")); print("saved")
def run(K=None,n=500,save=True):
    import pandas as pd,ext_simple_version as v; m=v.m
    if save and os.path.exists(OUT): sys.exit("already run once: "+OUT)
    K=K or pickle.load(open(F,"rb")); y=np.array([k["y"] for k in K]); a=np.array([k["age"] for k in K]); c=np.array([k["child"] for k in K]); M={}
    for z,name in (("D","recording"),("A","typed")):
        X=np.array([[-k[z+"_len"],-k[z+"_var"],np.mean(k[z+"_each"]) if len(k[z+"_words"])>=10 else np.nan] for k in K]); q=np.nanmean(X[y==0],0); X=np.where(np.isnan(X),q,X); M|={(name,"version 2"):X,(name,"length and variety"):X[:,:2],(name,"length only"):X[:,:1]}
    r=np.random.default_rng(0); ty=np.flatnonzero(y==0); pr=np.flatnonzero(y==1); A,Q=[],[]
    for _ in range(n):
        t=r.permutation(ty); i=t[:60]; rest=t[60:][~np.isin(c[t[60:]],c[i])]; S={k:v.one(X,a,i) for k,X in M.items()}
        for L,(p,o) in ((A,(pr,rest)),(Q,(r.choice(pr,len(pr)),r.choice(rest,len(rest))))):
            yy=np.r_[np.ones(len(p),int),np.zeros(len(o),int)]; d={}
            for (s,w),(z,k) in S.items(): d|={(s,w,"score"):m.auc(yy,np.r_[z[p],z[o]]),(s,w,"caught"):(z[p]>k).mean(),(s,w,"flagged"):(z[o]>k).mean()}
            for s in ("recording","typed"): d[s,"version 2","gain over length and variety"]=d[s,"version 2","score"]-d[s,"length and variety","score"]
            d["recording","version 2","recording minus typed"]=d["recording","version 2","score"]-d["typed","version 2","score"]; L.append(d)
    A,Q=pd.DataFrame(A),pd.DataFrame(Q); T=pd.DataFrame([dict(source=s,measures=w,what=q,value=A[s,w,q].mean(),lo=Q[s,w,q].quantile(.025),hi=Q[s,w,q].quantile(.975)) for s,w,q in A.columns]); g=lambda w:T[(T.source=="recording")&(T.measures=="version 2")&(T.what==w)].iloc[0]
    s,h=g("score"),g("gain over length and variety"); T["test 1 works"]="PASSED" if s.value>=.80 and s.lo>=.70 else "FAILED"; T["test 2 surprise helps"]="PASSED" if h.value>=.02 and h.lo>0 else "FAILED"
    print(T.round(3).to_string(index=False))
    if save: T.round(4).to_csv(OUT,index=False)
if __name__=="__main__":
    k=sys.argv[1] if len(sys.argv)>1 else ""
    if k=="fake":                                             # made-up numbers, to check the code before the real run
        r=np.random.default_rng(1); run([dict(child=str(i),y=int(i<60),age=r.uniform(48,120),**{z+"_len":r.normal(8-(i<60),1.5) for z in "AD"},**{z+"_var":r.normal(.7,.05) for z in "AD"},**{z+"_words":["x"]*50 for z in "AD"},**{z+"_each":r.gamma(2,1.6+.3*(i<60),50) for z in "AD"}) for i in range(290)],60,False)
    elif k in ("texts","words","run"): globals()[k]()
    else: sys.exit("texts, words or run")
