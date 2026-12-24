#!/usr/bin/env python3
# FirstWords - can word surprise flag fewer typical Black children? (code written by Claude, 2026-12-24)
# PRACTICE: every child here was scored before. No pass mark, not in the tally. Totals only; never prints a child's words.
# Fixes written down before any was tried; every one is reported:
#   now       average surprise of every word (version 2 as it is)
#   content   leaves out small grammar words (is, are, the ...), where dialects differ most
#   middle    each child's middle word, not the average, so a few odd words count less
#   capped    no word counts for more than the 90th percentile of the 60 local typical children's words
#   local     each word against how surprising that same word usually is for the 60 local typical children (seen 5+ times)
# A fix is worth keeping only if it flags fewer typical Black children in BOTH US groups, and loses no more than 0.01 of the
# average score and no more than 3 points caught.
#   1  (environment with torch) FIRSTWORDS_WORK=data/private_work python src/ext_fair_surprise.py words   -> private file, about 30 minutes
#   2  FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_fair_surprise.py run                    -> results/fair_surprise.csv
import os,sys,time,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
B=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"
def each_word(full,name="Qwen2.5-1.5B"):                     # full = one list of words per story set; same windows as ext_richer_prep.lm, keeps every word's own number
    import torch; from transformers import AutoTokenizer,AutoModelForCausalLM
    m="Qwen/"+name; tk=AutoTokenizer.from_pretrained(m,local_files_only=True); M=AutoModelForCausalLM.from_pretrained(m,dtype=torch.float16,local_files_only=True).to("mps").eval(); BS=16; t0=time.time(); W=[]
    out=[np.full(len(w),np.nan) for w in full]
    for k,w in enumerate(full):
        for i in range(0,len(w),100): a=max(0,i-10); W.append((k,w[a:i+100],i-a,a))
    W.sort(key=lambda z:sum(map(len,z[1]))); bos=tk.encode("\n"); memo={}
    enc=lambda x: memo.setdefault(x,tk.encode(" "+x))
    with torch.no_grad():
        for b in range(0,len(W),BS):
            X=[];O=[]
            for k,w,lead,a0 in W[b:b+BS]:
                ids=list(bos); own=[-1]*len(ids)
                for j,x in enumerate(w): t=enc(x); ids+=t; own+=[j]*len(t)
                X.append(ids); O.append(own)
            T=max(map(len,X)); x=torch.full((len(X),T),tk.pad_token_id or 0); a=torch.zeros_like(x)
            for r,i in enumerate(X): x[r,:len(i)]=torch.tensor(i); a[r,:len(i)]=1
            x=x.to("mps"); z=M.model(input_ids=x,attention_mask=a.to("mps"),use_cache=False).last_hidden_state
            lp=np.concatenate([torch.nn.functional.cross_entropy(M.lm_head(z[r:r+2,:-1]).float().flatten(0,1),x[r:r+2,1:].flatten(),reduction="none").view(-1,T-1).cpu().numpy() for r in range(0,len(X),2)])
            for r,(k,w,lead,a0) in enumerate(W[b:b+BS]):
                own=np.array(O[r]); sp=np.zeros(len(w)); np.add.at(sp,own[1:][own[1:]>=0],lp[r,:len(own)-1][own[1:]>=0]); out[k][a0+lead:a0+len(w)]=sp[lead:]
            if b//BS%20==0: print(b,"of",len(W),round(time.time()-t0),"s",flush=True)
    return out
def words(name="Qwen2.5-1.5B"):
    D=pickle.load(open(B+"kids.pkl","rb")); full=[[x for q in s for x in q] for s in D.s]; out=each_word(full,name)
    old=np.load(B+f"lm_{name}.npz")["surprise"]; new=np.array([np.mean(s) for s in out]); print("missing",int(sum(np.isnan(s).sum() for s in out)),"| largest change from the saved averages",float(np.abs(old-new).max()))
    pickle.dump(dict(words=full,surprise=out),open(B+"word_surprise_en.pkl","wb"))
if __name__=="__main__":
    k=sys.argv[1] if len(sys.argv)>1 else ""
    if k=="words": words()
    elif k=="run": import ext_fair_surprise_run as r; r.main()
    else: sys.exit("words or run")
