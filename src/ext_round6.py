#!/usr/bin/env python3
# FirstWords - round 6: does "listen only as long as needed" hold on REAL RECORDINGS? (code by Claude, 2026-12-24)
# Rules written before running, one try. PRACTICE, decided now whatever comes out: these are the Canadian children, and Canada is where the
# "how sure" setting (2 standard deviations) was picked, on their typed stories. So it is not a test on new children and not in the tally.
#   - the 290 recordings, words and speaker choices already saved for version 2's recordings test. Nothing is transcribed again.
#   - the same setting, 2, and the same rule as before: at least 30% fewer words, caught at most 3 points lower, flagged at most 3 points
#     higher than with the whole recording, and more agreement with the whole recording than one fixed length with the same number of words.
#   - also reported, no rule: recording minutes needed, from the start of the recording to the last word used.
#   - too little speech found (fewer than 10 words): counted as an average typical child at every point, as before.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_round6.py   -> results/round6.csv, once
import os,sys,json,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,ext_round4 as r4,ext_round5 as r5,ext_richer_model as m
OUT=os.path.join(m.ROOT,"results/round6.csv"); TOP=r4.TOP
def sentences(r,keep,cfg,norm,once,FILL):   # the same cut as ext_enni_audio.versions, keeping the time each sentence ends
    pause,punct,segm=cfg; out=[];cur=[];last=None;t=0
    for i in range(len(r.w)):
        if not keep[i]:
            if cur: out.append((cur,t)); cur=[]
            last=None; continue
        if cur and last is not None and ((r.s[i]-r.e[last]>pause) or (punct and r.w[last][-1:] in ".!?") or (segm and r.seg[i]!=r.seg[last])): out.append((cur,t)); cur=[]
        cur=cur+norm(r.w[i]); last=i; t=float(r.e[i])
    if cur: out.append((cur,t))
    return out
if __name__=="__main__":
    if os.path.exists(OUT): sys.exit("already run once: "+OUT)
    import ext_enni_audio as ea,ext_fresh_us as f,ext_richer_prep as p
    K=pickle.load(open(r4.W+"surprise_audio.pkl","rb")); d=ea.children(); d=d[d.ok].reset_index(drop=True); t=ea.split(d); S=json.load(open(os.path.join(ea.CACHE,"settings.json"))); R=[ea.Rec(r,S["size"]) for r in d.itertuples()]; clf=ea.speaker_model([r for r,i in zip(R,t) if i]); T=[r for r,i in zip(R,t) if not i]; assert len(T)==len(K)==290
    M=np.full((290,TOP,3),np.nan); N=np.zeros((290,TOP)); MIN=np.zeros((290,TOP)); same=0
    for k,(r,x) in enumerate(zip(T,K)):
        w=ea.word_speaker(r,clf); U=sentences(r,w,tuple(S["cfg"]),ea.norm,p.once,f.FILL); assert [u for u,_ in U]==ea.versions(r,w,tuple(S["cfg"]))["D"]
        U=[(p.once([z for z in u if z not in f.FILL]),e) for u,e in U]; U=[(u,e) for u,e in U if u]; same+=[z for u,_ in U for z in u]==x["D_words"]
        if len(x["D_words"])<10: continue
        E=np.array(r4.early(([u for u,_ in U],x["D_each"]))); M[k],N[k]=E[:,:3],E[:,3]; c=np.cumsum([len(u) for u,_ in U]); MIN[k]=[U[min(np.searchsorted(c,n),len(U)-1)][1]/60 for n in N[k]]
    print("word lists identical to the saved ones:",same,"of 290")
    y=np.array([k["y"] for k in K]); a=np.array([k["age"] for k in K]); child=np.array([k["child"] for k in K]); q0=np.nanmean(M[y==0],0); M=np.where(np.isnan(M),q0,M); full=N[:,-1]; ix=np.arange(290); A,Q=[],[]; r=np.random.default_rng(0)
    for _ in range(500):
        g=r.permutation(np.flatnonzero(y==0)); i,rest=g[:60],g[60:]; rest=rest[~np.isin(child[rest],child[i])]; d_=np.empty((290,TOP)); sd=np.full(TOP,np.inf)
        for c in range(TOP): s=r4.std(M[:,c],a,i).mean(1); d_[:,c]=s-np.quantile(s[i],.8)
        for c in range(TOP-1):
            go=i[full[i]>N[i,c]]
            if len(go)<10: break
            sd[c]=(d_[go,-1]-d_[go,c]).std()
        ok=np.abs(d_)>2*sd; ok[:,-1]=True; stop=ok.argmax(1); ans=d_[ix,stop]>0; whole=d_[:,-1]>0; pr=np.flatnonzero(y==1)
        for L,(P,O) in ((A,(pr,rest)),(Q,(r.choice(pr,len(pr)),r.choice(rest,len(rest))))):
            w=lambda x:.07*x[P].mean()+.93*x[O].mean(); mean=np.array([w(N[:,c]) for c in range(TOP)]); agree=np.array([w((d_[:,c]>0)==whole) for c in range(TOP)]); used=N[ix,stop]
            o=dict(words=w(used),whole_words=w(full),saved=1-w(used)/w(full),minutes=w(MIN[ix,stop]),whole_minutes=w(MIN[:,-1]),caught=ans[P].mean(),whole_caught=whole[P].mean(),flagged=ans[O].mean(),whole_flagged=whole[O].mean(),agree=w(ans==whole),fixed_agree=np.interp(w(used),mean,agree),whole_score=m.auc(np.r_[np.ones(len(P),int),np.zeros(len(O),int)],np.r_[d_[P,-1],d_[O,-1]]))
            L.append(o|dict(caught_change=o["caught"]-o["whole_caught"],flagged_change=o["flagged"]-o["whole_flagged"],agree_gain=o["agree"]-o["fixed_agree"]))
    A,Q=pd.DataFrame(A),pd.DataFrame(Q); z=A.mean(); keep=bool(z.saved>=.3 and z.caught_change>=-.03 and z.flagged_change<=.03 and z.agree_gain>0)
    R_=pd.DataFrame([dict(what=w,value=A[w].mean(),lo=Q[w].quantile(.025),hi=Q[w].quantile(.975)) for w in A.columns]); R_["rule"]="MET" if keep else "NOT MET"; R_.round(4).to_csv(OUT,index=False); print(R_.round(3).to_string(index=False))
