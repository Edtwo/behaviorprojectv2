#!/usr/bin/env python3
# FirstWords - language model ideas from the Dec 24 research agents (code by Claude). PRACTICE on children used before: not in the
# tally. Totals only; children's words stay on this laptop. The small model (Qwen2.5-0.5B) is used for speed. Rules written first:
# SHUFFLED     the same words in random order inside each sentence. If real order beats shuffled by at least 0.02 in two of three
#              groups we may say "unexpected in context"; if not, only "unusual words and word forms".
# LOCAL FIRST  before scoring a child, the model reads 80 words from each of 6 local typical children (picked by lot, then left out
#              of everything). KEEP if (a) the average score rises by at least 0.02, range above 0, gap no wider in either US group,
#              or (b) the Black-white gap is smaller in both US groups, by at least a quarter in the first, and the average score
#              is not more than 0.01 lower.
# HALVES       version 2 on the first and second half of each child's words, 60 typical children for setup. STEADY if the two scores
#              correlate at 0.70 or more and the two flags agree at kappa 0.50 or more, in all three groups. (Uses Qwen2.5-1.5B.)
#   (torch environment) python src/ext_loop_ideas3.py words      then  .venv/bin/python src/ext_loop_ideas3.py run|halves
import os,sys,time,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
W=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; LABS=["usa1","usa2","canada"]; FILE=W+"loop3.pkl"
def score_all(jobs,name="Qwen2.5-0.5B",limit=None):           # jobs: {label: (texts, words to read first)} -> each child's average surprise
    import torch; from transformers import AutoTokenizer,AutoModelForCausalLM,DynamicCache
    k="Qwen/"+name; tk=AutoTokenizer.from_pretrained(k,local_files_only=True); M=AutoModelForCausalLM.from_pretrained(k,dtype=torch.float16,local_files_only=True).to("mps").eval(); memo={}; enc=lambda x: memo.setdefault(x,tk.encode(" "+x)); res={}; BS=24
    with torch.no_grad():
        for lab,(T,first) in jobs.items():
            t0=time.time(); pre=tk.encode("\n")+[z for q in first for z in [i for x in q for i in enc(x)]+tk.encode("\n")]; P=len(pre)
            kv=M.model(input_ids=torch.tensor([pre]).to("mps"),use_cache=True).past_key_values; kv=[(l.keys,l.values) for l in kv.layers]; last=M.model(input_ids=torch.tensor([pre]).to("mps"),use_cache=False).last_hidden_state[:,-1:]
            win=[(c,w[max(0,i-10):i+100],i-max(0,i-10)) for c,w in enumerate(T) for i in range(0,len(w),100)]; win.sort(key=lambda z:sum(map(len,z[1]))); win=win[:limit]; A=np.zeros((len(T),2))
            for b in range(0,len(win),BS):
                Z=win[b:b+BS]; X=[[i for x in w for i in enc(x)] for _,w,_ in Z]; O=[[j for j,x in enumerate(w) for _ in enc(x)] for _,w,_ in Z]; L=max(map(len,X)); x=torch.zeros((len(X),L),dtype=torch.long); a=torch.zeros((len(X),P+L),dtype=torch.long); a[:,:P]=1
                for r,i in enumerate(X): x[r,:len(i)]=torch.tensor(i); a[r,P:P+len(i)]=1
                x=x.to("mps"); c=DynamicCache()
                for n,(p,q) in enumerate(kv): c.update(p.expand(len(X),-1,-1,-1),q.expand(len(X),-1,-1,-1),n)
                h=M.model(input_ids=x,attention_mask=a.to("mps"),past_key_values=c,use_cache=True).last_hidden_state; h=torch.cat([last.expand(len(X),-1,-1),h[:,:-1]],1)
                lp=np.concatenate([torch.nn.functional.cross_entropy(M.lm_head(h[r:r+4]).float().flatten(0,1),x[r:r+4].flatten(),reduction="none").view(-1,L).cpu().numpy() for r in range(0,len(X),4)])
                for r,(c_,w,lead) in enumerate(Z): s=np.zeros(len(w)); np.add.at(s,O[r],lp[r,:len(O[r])]); A[c_]+=[s[lead:].sum(),len(w)-lead]
            res[lab]=A[:,0]/np.maximum(A[:,1],1); print(lab,"windows",len(win),"read first",P,"pieces |",round(time.time()-t0),"s",flush=True)
    return res
def words(limit=None):
    D=pickle.load(open(W+"kids.pkl","rb")).reset_index(drop=True); r=np.random.default_rng(24); flat=lambda s:[x for q in s for x in q]; jobs={}; pick={}
    for l in LABS:
        k=np.flatnonzero((D.lab==l)&(D.y>=0)); ty=k[(D.y[k]==0).to_numpy()]; ty=[i for i in ty if len(flat(D.s[i]))>=80]; pick[l]=sorted(r.choice(ty,6,replace=False).tolist())
        jobs[l,"real"]=([flat(D.s[i]) for i in k],[]); jobs[l,"shuffled"]=([flat([list(r.permutation(q)) for q in D.s[i]]) for i in k],[]); jobs[l,"local first"]=([flat(D.s[i]) for i in k],[flat(D.s[i])[:80] for i in pick[l]])
    if limit: jobs={k:jobs[k] for k in list(jobs)[:3]}
    R=score_all(jobs,limit=limit)
    if not limit: pickle.dump(dict(scores=R,left_out=pick),open(FILE,"wb"))
def part(job):
    import pandas as pd,ext_loop_ideas as L; X,cols,seed,n,boot=job; v,m=L.v,L.m; r=np.random.default_rng(seed); y,a,g=X.y.to_numpy(),X.age.to_numpy(),X.g.to_numpy(); M=-X[["mluw","mattr50"]].to_numpy(float); ty,pr=(np.flatnonzero(y==z) for z in (0,1)); out=[]
    for _ in range(n):
        t=r.permutation(ty); i,rest=t[:60],t[60:]; p,q=(r.choice(pr,len(pr)),r.choice(rest,len(rest))) if boot else (pr,rest); d={}; yy=np.r_[np.ones(len(p),int),np.zeros(len(q),int)]
        for c in cols: s,k=v.one(np.c_[M,X[c]],a,i); d|={(c,w):x for w,x in L.summary(yy,s,k,g,p,q).items()}
        for c in cols[1:]: d|={(c,w+" change"):d[c,w]-d["real",w] for w in ("score","caught","gap") if (c,w) in d}
        out.append(d)
    return pd.DataFrame(out)
def run():
    import pandas as pd,ext_loop_ideas as L; from concurrent.futures import ProcessPoolExecutor
    F=L.load(); Z=pickle.load(open(FILE,"rb")); cols=["real","shuffled","local first"]; G={}
    for l in LABS:
        X=F[F.lab==l].copy(); 
        for c in cols: X[c]=Z["scores"][l,c]
        assert np.corrcoef(X.real,X.surprise)[0,1]>.95; G[l]=X.drop(index=Z["left_out"][l]).drop(columns=["words"]).reset_index(drop=True)
    J=[(G[l],cols,s,125,b) for l in LABS for b in (False,True) for s in range(4)]
    with ProcessPoolExecutor(6) as ex: Q=list(ex.map(part,J))
    B={l:pd.concat(Q[8*j+4:8*j+8]) for j,l in enumerate(LABS)}; R=[]
    for j,l in enumerate(LABS): A=pd.concat(Q[8*j:8*j+4]); R+=[dict(place=L.m.NAME[l],version=f,what=w,value=A[f,w].mean(),lo=B[l][f,w].quantile(.025),hi=B[l][f,w].quantile(.975)) for f,w in A.columns]
    T=pd.DataFrame(R); T.round(4).to_csv(os.path.join(L.m.ROOT,"results/loop_language_model.csv"),index=False); K=T.assign(t=[f"{a:.3f} [{b:.2f},{c:.2f}]" for a,b,c in zip(T.value,T.lo,T.hi)]); print(K[K.what!="flagged"].pivot(index=["what","version"],columns="place",values="t").to_string())
    for c in cols[1:]: z=sum(B[l][c,"score change"].to_numpy() for l in LABS)/3; print(c,"average change",round(T[(T.version==c)&(T.what=="score change")].value.mean(),4),np.percentile(z,[2.5,97.5]).round(3))
def halves():
    import pandas as pd,ext_loop_ideas as L; from ext_fresh_us import s2; v,m=L.v,L.m; F=L.load(); D=pickle.load(open(W+"kids.pkl","rb")).reset_index(drop=True); Z=pickle.load(open(W+"word_surprise_en.pkl","rb"))["surprise"]; R=[]
    for l in LABS:
        X=F[F.lab==l]; H=[[],[]]
        for i in X.index:
            S=D.s[i]; n=np.cumsum([len(q) for q in S]); c=int(np.argmin(abs(n-n[-1]/2)))+1; c=min(max(c,1),max(len(S)-1,1)); u=n[c-1]
            for h,(q,z) in enumerate(((S[:c],Z[i][:u]),(S[c:],Z[i][u:]))): f=[w for t in q for w in t]; H[h].append([-np.mean([len(t) for t in q]) if q else np.nan,-s2.mattr(f) if len(f)>=10 else np.nan,np.mean(z) if len(z) else np.nan])
        H=[np.array(h) for h in H]; ok=~np.isnan(np.c_[H[0],H[1]]).any(1); H=[h[ok] for h in H]; y=X.y.to_numpy()[ok]; a=X.age.to_numpy()[ok]; r=np.random.default_rng(0); ty=np.flatnonzero(y==0)
        for name,c in (("length and variety",[0,1]),("version 2",[0,1,2])):
            o=[]
            for _ in range(500):
                i=r.permutation(ty)[:60]; te=np.setdiff1d(np.arange(len(y)),i); (s,k),(t,j)=(v.one(h[:,c],a,i) for h in H); A,B=s[te]>k,t[te]>j; e=A.mean()*B.mean()+(1-A.mean())*(1-B.mean()); o.append((np.corrcoef(s[te],t[te])[0,1],((A==B).mean()-e)/(1-e),(A==B).mean()))
            q=np.mean(o,0); R.append(dict(place=m.NAME[l],version=name,children=len(y),correlation=q[0],kappa=q[1],same_flag=q[2],whole_story_estimate=2*q[0]/(1+q[0])))
    T=pd.DataFrame(R); T.round(4).to_csv(os.path.join(m.ROOT,"results/loop_halves.csv"),index=False); print(T.round(3).to_string(index=False)); q=T[T.version=="version 2"]; print("STEADY:",bool((q.correlation>=.7).all() and (q.kappa>=.5).all()))
if __name__=="__main__":
    k=sys.argv[1]
    if k=="try": words(48)
    else: globals()[k]()
