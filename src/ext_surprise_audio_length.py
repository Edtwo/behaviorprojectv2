# FirstWords - on the 290 recordings, how much does version 2 add over sentence length ALONE?   (code by Claude, 2026-12-24)
# Checked afterwards, practice, no pass mark, not in the tally. Same data, seed and 500 setups as ext_surprise_audio.py. Totals only.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_surprise_audio_length.py
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np, ext_simple_version as v; m=v.m
K=pickle.load(open("data/private_work/surprise_audio.pkl","rb")); y=np.array([k["y"] for k in K]); a=np.array([k["age"] for k in K]); c=np.array([k["child"] for k in K])
X=np.array([[-k["D_len"],-k["D_var"],np.mean(k["D_each"]) if len(k["D_words"])>=10 else np.nan] for k in K]); q=np.nanmean(X[y==0],0); X=np.where(np.isnan(X),q,X)
M={"v2":X,"len+var":X[:,:2],"len":X[:,:1]}; r=np.random.default_rng(0); ty=np.flatnonzero(y==0); pr=np.flatnonzero(y==1); kids=np.unique(c[pr]); A,Q=[],[]
for _ in range(500):
    t=r.permutation(ty); i=t[:60]; rest=t[60:][~np.isin(c[t[60:]],c[i])]; S={k:v.one(Z,a,i)[0] for k,Z in M.items()}
    for L,(p,o) in ((A,(pr,rest)),(Q,(r.choice(pr,len(pr)),r.choice(rest,len(rest))))):
        yy=np.r_[np.ones(len(p),int),np.zeros(len(o),int)]; L.append([m.auc(yy,np.r_[S[k][p],S[k][o]]) for k in M])
A,Q=np.array(A),np.array(Q); print("scores",dict(zip(M,A.mean(0).round(3))))
for n,j in (("over length and variety",1),("over length alone",2)):
    d=Q[:,0]-Q[:,j]; print("gain",n,round((A[:,0]-A[:,j]).mean(),3),np.percentile(d,[2.5,97.5]).round(3))
