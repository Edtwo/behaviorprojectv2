#!/usr/bin/env python3
# FirstWords - trying to break the version 2 recordings result (0.923)   (code by Claude, 2026-12-24)
# CHECKED AFTERWARDS: written after seeing the score. No pass mark, not in the tally. It can only make the claim smaller.
# Worry: "surprise" on machine words may just measure how badly the machine heard the child (noise, unclear speech), not language.
#   heard badly alone : share of words the machine got wrong, used as the only measure (after age)
#   right words only  : surprise averaged only over words the machine heard exactly as typed (surprise still uses the machine's context)
#   errors taken out  : share of wrong words removed from all three measures with a straight line learned from the 60 typical children
#   one per child     : only the first recording of each child
# FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_surprise_audio_check.py   -> results/surprise_audio_check.csv (totals only)
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,ext_simple_version as v; from difflib import SequenceMatcher; from scipy.stats import spearmanr
m=v.m; K=pickle.load(open(os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/surprise_audio.pkl","rb")); y=np.array([k["y"] for k in K]); a=np.array([k["age"] for k in K]); c=np.array([k["child"] for k in K])
W,R,share=[],[],[]
for k in K:
    A,D=[w.lower() for w in k["A_words"]],[w.lower() for w in k["D_words"]]; e=np.array(k["D_each"]); assert len(e)==len(D); ok=np.zeros(len(D),bool); bad=0
    for t,i,j,p,q in SequenceMatcher(None,A,D,autojunk=False).get_opcodes():
        if t=="equal": ok[p:q]=True
        else: bad+=max(j-i,q-p)
    W.append(bad/len(A)); R.append(e[ok].mean()); share.append(ok.mean())
W,R=np.array(W),np.array(R); col=lambda n:np.array([k[n] for k in K],float); mean=lambda z:np.array([np.mean(k[z]) for k in K])
old=np.c_[-col("D_len"),-col("D_var")]; new=np.c_[old,mean("D_each")]
print("wrong words, middle child: typical %.3f, disorder %.3f | words heard right %.2f"%(np.median(W[y==0]),np.median(W[y==1]),np.mean(share)))
for g,n in ((0,"typical"),(1,"disorder")): print(n,"| surprise by machine against typed, rank correlation %.2f | machine minus typed %.3f"%(spearmanr(mean("D_each")[y==g],mean("A_each")[y==g])[0],(mean("D_each")-mean("A_each"))[y==g].mean()))
first=~pd.Series(c).duplicated().to_numpy(); print("one per child:",first.sum(),"recordings,",y[first].sum(),"with a disorder")
def go(boot,B,seed):
    r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        t=r.permutation(np.flatnonzero(y==0)); i=t[:60]; q=t[60:][~np.isin(c[t[60:]],c[i])]; p=np.flatnonzero(y==1)
        if boot: p,q=r.choice(p,len(p)),r.choice(q,len(q))
        def s(X,p=p,q=q,wer=False):
            if wer: L=np.c_[np.ones(len(a)),W]; X=X-L@np.linalg.lstsq(L[i],X[i],rcond=None)[0]
            z,k=v.one(X,a,i); return m.auc(np.r_[np.ones(len(p),int),np.zeros(len(q),int)],np.r_[z[p],z[q]])
        P,Q=p[first[p]],q[first[q]]; RR=np.c_[old,R]; d={"as tested, version 2":s(new),"as tested, length and variety":s(old),"surprise alone":s(new[:,2:]),"heard badly alone":s(W[:,None]),"right words only, version 2":s(RR),"errors taken out, version 2":s(new,wer=True),"errors taken out, length and variety":s(old,wer=True),"one per child, version 2":s(new,P,Q),"one per child, length and variety":s(old,P,Q)}
        d["gain, as tested"]=d["as tested, version 2"]-d["as tested, length and variety"]; d["gain, right words only"]=d["right words only, version 2"]-d["as tested, length and variety"]; d["gain, errors taken out"]=d["errors taken out, version 2"]-d["errors taken out, length and variety"]; d["gain, one per child"]=d["one per child, version 2"]-d["one per child, length and variety"]; out.append(d)
    return pd.DataFrame(out)
A,Q=go(False,500,0),go(True,1000,1); T=pd.DataFrame(dict(value=A.mean(),lo=Q.quantile(.025),hi=Q.quantile(.975))); print(T.round(3).to_string()); T.round(4).to_csv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"results/surprise_audio_check.csv"))
