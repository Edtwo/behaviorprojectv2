#!/usr/bin/env python3
# FirstWords - is version 2's 0.92 on recordings only mishearing? Make typical children just as hard to hear.   (code by Claude, 2026-12-24)
# RULES, written and committed before any recording was changed. Practice: these children were used before. Not in the tally.
#   Why: the machine misheard 33% of words for DLD and 14% for typical children, and that alone scores 0.90. Matching children on mishearing (round 8)
#   lost half of the children with DLD and gave 0.80 with a range of 0.65 to 0.93, too wide to settle it. Here nobody is dropped.
#   What: hiss shaped like children's speech is added to TYPICAL children's recordings only. Recordings of children with DLD get no hiss.
#       Both groups are transcribed again with this same program: 1 of 8 saved transcripts checked came from an earlier run and differed.
#   Loudness of the hiss: ONE level for everybody, chosen on the 61 tuning recordings only (never in the test), where typical children are
#       misheard as often, for their age, as the children with DLD. It does not change after a test recording has been transcribed.
#   Same recogniser, settings, sentence breaks and version 2 as before. Who is talking and where the silences are come from the clean recording,
#       so the hiss changes only which words are heard. The 60 setup children have hiss too, like a school where everybody is hard to hear.
#   VALID only if mishearing alone now scores 0.60 or less. If not, nothing is claimed either way.
#   If valid: MORE THAN MISHEARING if version 2 scores at least 0.80, the lower end of its 95% range is at least 0.72, and its lead over sentence
#       length and word variety has a 95% range above 0.   LEANS ON MISHEARING if it scores below 0.75 or has no lead.   Otherwise NOT SETTLED.
#   Also reported, no rule: sentence length alone and the lead over it. One run.
#   Where it is reported, decided by Mihir before the run: in the logbook whatever it shows, on the board only if it helps.
#       The matched 0.80 from round 8 stays on the board next to 0.92 either way.
#   Limit to say: hiss is not the same as unclear speech, so this shows what happens at equal mishearing, not why the children were misheard.
#   PRIVACY: children's voices. Nothing leaves this laptop, nothing a child said is printed, everything is saved in folders git ignores.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_equal_mishearing.py check | tune | noisy | texts | run   ("words" in the torch environment)
import os,sys,json,time,pickle,zlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from difflib import SequenceMatcher
B=os.environ.get("FIRSTWORDS_WORK","data/private_work").rstrip("/")+"/"; F=B+"equal_mishearing.pkl"; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=os.path.join(ROOT,"results/equal_mishearing.csv"); LEVELS=(10,5,0)
def wrong(k): A,D=[w.lower() for w in k["A_words"]],[w.lower() for w in k["D_words"]]; return sum(max(j-i,q-p) for t,i,j,p,q in SequenceMatcher(None,A,D,autojunk=False).get_opcodes() if t!="equal")/len(A)
def load():
    import ext_enni_audio as ea; d=ea.children(); d=d[d.ok].reset_index(drop=True); t=ea.split(d); S=json.load(open(os.path.join(ea.CACHE,"settings.json"))); return ea,d,t,S
def child_parts(ea,r,a): return [a[int(s*ea.SR):int(e*ea.SR)] for c,s,e,w in ea.human(r.cha) if c and e-s>.3]
def shape(ea,d,t):                                            # average spectrum of tuning children's speech
    p=os.path.join(ea.CACHE,"hiss.npy")
    if os.path.exists(p): return np.load(p)
    S=[]
    for r in d[t].itertuples():
        x=np.concatenate(child_parts(ea,r,ea.load_audio(r.audio))); n=len(x)//1024; Z=np.abs(np.fft.rfft(x[:n*1024].reshape(n,1024)*np.hanning(1024),axis=1))**2; S.append(Z.mean(0)/Z.mean())
    s=np.sqrt(np.mean(S,0)); np.save(p,s); return s
def hiss(n,s,seed): w=np.random.default_rng(seed).standard_normal(n); f=np.fft.rfft(w); f*=np.interp(np.linspace(0,1,len(f)),np.linspace(0,1,len(s)),s); w=np.fft.irfft(f,n); return (w/w.std()).astype(np.float32)
def hear(ea,rows,size,level,s,tag):                           # level = child's speech minus hiss, in decibels; None = no hiss
    import mlx.core as mx,mlx_whisper; from faster_whisper.vad import get_speech_timestamps,VadOptions,SpeechTimestampsMap
    D=os.path.join(ea.CACHE,tag); os.makedirs(D,exist_ok=True); todo=[r for r in rows if not os.path.exists(os.path.join(D,r.id+".npz"))]; t0,sec=time.time(),0; print(f"{tag}: {len(rows)-len(todo)} done, {len(todo)} to go",flush=True)
    for n,r in enumerate(todo,1):
        a=ea.load_audio(r.audio); sec+=len(a)/ea.SR; ch=get_speech_timestamps(a,VadOptions()); b=a
        if level is not None: x=np.concatenate(child_parts(ea,r,a)); b=a+hiss(len(a),s,zlib.crc32(r.id.encode()))*float(np.sqrt(np.mean(x**2)))*10**(-level/20)
        speech=np.concatenate([b[c["start"]:c["end"]] for c in ch]) if ch else b; back=SpeechTimestampsMap(ch,ea.SR) if ch else None; mx.random.seed(ea.SEED); W=[]
        o=mlx_whisper.transcribe(speech.astype(np.float32),path_or_hf_repo=f"mlx-community/whisper-{size}-mlx",language="en",word_timestamps=True,condition_on_previous_text=False,verbose=None)
        for j,g in enumerate(o["segments"]):
            for w in g.get("words",[]):
                if not ea.norm(w["word"]): continue
                x,y=float(w["start"]),float(w["end"])
                if back: i=back.get_chunk_index((x+y)/2); x,y=back.get_original_time(x,i),back.get_original_time(y,i)
                W.append((x,max(x,y),w["word"].strip(),j))
        p=os.path.join(D,r.id+".npz"); np.savez_compressed(p+".tmp.npz",start=[w[0] for w in W],end=[w[1] for w in W],word=np.array([w[2] for w in W],dtype=str),seg=[w[3] for w in W]); os.replace(p+".tmp.npz",p)
        if n%10==0 or n==len(todo): el=time.time()-t0; print(f"  {n}/{len(todo)}  {sec/el:.0f}x real time, about {el/n*(len(todo)-n)/60:.0f} min left",flush=True)
def noisy_rec(ea,r,size,tag): q=ea.Rec(r,size); z=np.load(os.path.join(ea.CACHE,tag,r.id+".npz")); q.s,q.e,q.w,q.seg=z["start"],z["end"],[str(x) for x in z["word"]],z["seg"]; return q
def words_of(ea,q,clf,S,x):
    import ext_fresh_us as f,ext_richer_prep as p; v=ea.versions(q,ea.word_speaker(q,clf),tuple(S["cfg"])); k=dict(child=str(x.child),y=int(x.y),age=float(x.age))
    for a in "AD": m=ea.feats(v[a],x.age); k|={a+"_len":m[0],a+"_var":m[1],a+"_words":[w for u in v[a] for w in p.once([z for z in u if z not in f.FILL])]}
    return k
def check():                                                  # no hiss must give the saved words back; two tuning recordings
    ea,d,t,S=load(); T=list(d[t].itertuples())[:2]; hear(ea,T,S["size"],None,None,"no_hiss_check")
    for r in T: a=[str(w) for w in np.load(os.path.join(ea.CACHE,S["size"],r.id+".npz"))["word"]]; b=[str(w) for w in np.load(os.path.join(ea.CACHE,"no_hiss_check",r.id+".npz"))["word"]]; print("same words as saved:",a==b,len(a),len(b))
def tune():
    ea,d,t,S=load(); T=d[t]; s=shape(ea,d,t); ty=T[T.y==0]; ty=ty.iloc[np.sort(np.random.default_rng(ea.SEED).choice(len(ty),24,replace=False))]; R=[ea.Rec(r,S["size"]) for r in T.itertuples()]; clf=ea.speaker_model(R)
    clean=[words_of(ea,q,clf,S,x) for q,x in zip(R,T.itertuples())]; D=list(T[T.y==1].itertuples()); hear(ea,D,S["size"],None,None,"clean_dld"); dl=[words_of(ea,noisy_rec(ea,r,S["size"],"clean_dld"),clf,S,r) for r in D]; res={}; print("misheard, clean tuning recordings: typical %.2f, DLD %.2f"%(np.mean([wrong(k) for k in clean if not k["y"]]),np.mean([wrong(k) for k in dl])),"| DLD",len(dl))
    for L in LEVELS:
        tag=f"hiss_tune_{L}"; hear(ea,list(ty.itertuples()),S["size"],L,s,tag); K=[words_of(ea,noisy_rec(ea,r,S["size"],tag),clf,S,r) for r in ty.itertuples()]; w=np.array([wrong(k) for k in K]); a=np.array([k["age"] for k in K]); c=np.polyfit(a,w,1)
        res[L]=float(np.mean([wrong(k)-np.polyval(c,k["age"]) for k in dl])); print(f"hiss level {L}: typical misheard {w.mean():.2f} | DLD minus typical, same age {res[L]:+.3f}",flush=True)
    x=sorted(res); y=[res[i] for i in x]; print(x,[round(v,3) for v in y]); assert min(y)<=0<=max(y),"equal point is outside the levels tried"
    g=np.linspace(x[0],x[-1],1001); L=float(round(g[np.argmin(np.abs(np.interp(g,x,y)))],2)); json.dump(dict(level=L,tuning=res),open(os.path.join(ea.CACHE,"hiss.json"),"w")); print("chosen level:",L)
def noisy(): ea,d,t,S=load(); L=json.load(open(os.path.join(ea.CACHE,"hiss.json")))["level"]; hear(ea,list(d[~t&(d.y==1)].itertuples()),S["size"],None,None,"clean_dld"); hear(ea,list(d[~t&(d.y==0)].itertuples()),S["size"],L,shape(ea,d,t),"hiss_test")
def texts():
    ea,d,t,S=load(); clf=ea.speaker_model([ea.Rec(r,S["size"]) for r in d[t].itertuples()]); out=[words_of(ea,noisy_rec(ea,r,S["size"],"clean_dld" if r.y else "hiss_test"),clf,S,r) for r in d[~t].itertuples()]; pickle.dump(out,open(F,"wb"))
    O=pickle.load(open(B+"surprise_audio.pkl","rb")); print("recordings",len(out),"| DLD recordings with the same words as saved:",sum(a["D_words"]==b["D_words"] for a,b in zip(out,O) if a["y"]),"of",sum(k["y"] for k in out),"| too little speech",sum(len(k["D_words"])<10 for k in out))
def words():
    import ext_fair_surprise as s; K=pickle.load(open(F,"rb")); Z=s.each_word([k["D_words"] for k in K])
    for k,z in zip(K,Z): k["D_each"]=z
    pickle.dump(K,open(F,"wb")); print("saved")
def run():
    import pandas as pd,ext_simple_version as v
    if os.path.exists(OUT): sys.exit("already run once: "+OUT)
    K=pickle.load(open(F,"rb")); y,a,c=(np.array([k[n] for k in K]) for n in ("y","age","child")); W=np.array([wrong(k) for k in K]); X=np.array([[-k["D_len"],-k["D_var"],np.mean(k["D_each"]) if len(k["D_words"])>=10 else np.nan] for k in K]); q=np.nanmean(X[y==0],0); X=np.where(np.isnan(X),q,X)
    M={"version 2":X,"length and variety":X[:,:2],"length alone":X[:,:1],"mishearing alone":W[:,None]}
    def go(boot,n,seed):
        r=np.random.default_rng(seed); out=[]; pr=np.flatnonzero(y==1)
        for _ in range(n):
            t=r.permutation(np.flatnonzero(y==0)); i=t[:60]; o=t[60:][~np.isin(c[t[60:]],c[i])]; p=pr
            if boot: p,o=r.choice(p,len(p)),r.choice(o,len(o))
            yy=np.r_[np.ones(len(p),int),np.zeros(len(o),int)]; e={}
            for m,Z in M.items(): s,k=v.one(Z,a,i); e[m]=v.m.auc(yy,np.r_[s[p],s[o]]); e|={m+", caught":(s[p]>k).mean(),m+", flagged":(s[o]>k).mean()} if m=="version 2" else {}
            out.append(e|{"lead over length and variety":e["version 2"]-e["length and variety"],"lead over length alone":e["version 2"]-e["length alone"]})
        return pd.DataFrame(out)
    A,Q=go(False,500,0),go(True,1000,1); T=pd.DataFrame(dict(value=A.mean(),lo=Q.quantile(.025),hi=Q.quantile(.975))); g=T.loc; s,l,h=g["version 2"],g["lead over length and variety"],g["mishearing alone"].value
    z="NOT VALID" if h>.60 else "MORE THAN MISHEARING" if s.value>=.80 and s.lo>=.72 and l.lo>0 else "LEANS ON MISHEARING" if s.value<.75 or l.value<=0 else "NOT SETTLED"
    print("misheard words, average: typical with hiss %.2f, DLD %.2f"%(W[y==0].mean(),W[y==1].mean())); print(T.round(3).to_string()); print("VERDICT:",z); T.assign(verdict=z).round(4).to_csv(OUT)
if __name__=="__main__":
    k=sys.argv[1] if len(sys.argv)>1 else ""
    globals()[k]() if k in ("check","tune","noisy","texts","words","run") else sys.exit("check, tune, noisy, texts, words or run")
