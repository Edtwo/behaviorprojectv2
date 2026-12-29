#!/usr/bin/env python3
# FirstWords - version 2 as a tool you can run (code by Claude, 2026-12-24). Everything runs on this laptop, nothing is sent anywhere.
# Sentence length, word variety and word surprise, compared with 60 typical Canadian children cut to the same number of words, and the
# "stop once it is sure" rule from round 5 (2 standard deviations). Same sums as src/ext_round4.py and src/ext_round5.py.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/version2.py setup   -> models/version2_setup.json: averages only, no child's words
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/version2.py check   -> do the word scores match the saved research ones? totals only
# The language model is Qwen2.5-1.5B (3 GB, already on this laptop), run through mlx on a Mac's graphics chip.
import os,sys,re,json,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SETUP=os.path.join(ROOT,"models/version2_setup.json"); STEP,TOP,SURE=50,16,2
FILL=set("uh um uhm ehm eh hm mm mhm uhu er erm".split()); _M=None
def model():
    global _M
    if _M: return _M
    import mlx.core as mx; from tokenizers import Tokenizer
    p=sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B/snapshots/*/model.safetensors")))
    if not p: raise SystemExit("The language model is not on this laptop. It needs Qwen/Qwen2.5-1.5B from Hugging Face (3 GB).")
    d=os.path.dirname(p[0]); c=json.load(open(d+"/config.json")); w={k:v.astype(mx.float16) for k,v in mx.load(p[0]).items()}; mx.eval(w); _M=(mx,Tokenizer.from_file(d+"/tokenizer.json"),c,w); return _M
def logits(ids):                                              # one pass of the Qwen2 network over one row of tokens
    mx,_,c,w=model(); H,K=c["num_attention_heads"],c["num_key_value_heads"]; D=c["hidden_size"]//H; n=len(ids); x=w["model.embed_tokens.weight"][mx.array(ids)][None]; eps=c["rms_norm_eps"]
    for l in range(c["num_hidden_layers"]):
        g=lambda k: w[f"model.layers.{l}.{k}"]; h=mx.fast.rms_norm(x,g("input_layernorm.weight"),eps)
        q,k,v=((h@g(f"self_attn.{z}_proj.weight").T+g(f"self_attn.{z}_proj.bias")).reshape(1,n,m,D).transpose(0,2,1,3) for z,m in (("q",H),("k",K),("v",K)))
        q,k=(mx.fast.rope(z,D,traditional=False,base=c["rope_theta"],scale=1.0,offset=0) for z in (q,k))
        x=x+mx.fast.scaled_dot_product_attention(q,k,v,scale=D**-.5,mask="causal").transpose(0,2,1,3).reshape(1,n,-1)@g("self_attn.o_proj.weight").T
        h=mx.fast.rms_norm(x,g("post_attention_layernorm.weight"),eps); up=h@g("mlp.up_proj.weight").T; gate=h@g("mlp.gate_proj.weight").T; x=x+(gate*mx.sigmoid(gate)*up)@g("mlp.down_proj.weight").T
    return (mx.fast.rms_norm(x,w["model.norm.weight"],eps)@w["model.embed_tokens.weight"].T)[0].astype(mx.float32)
def surprise(words):                                          # one number per word; windows of 110 words, 10 of them only as a lead-in
    mx,tk,_,_=model(); out=np.zeros(len(words)); enc=lambda t: tk.encode(t).ids
    for i in range(0,len(words),100):
        a=max(0,i-10); ids=enc("\n"); own=[-1]*len(ids)
        for j,x in enumerate(words[a:i+100]): t=enc(" "+x); ids+=t; own+=[a+j]*len(t)
        z=logits(ids); y=mx.array(ids[1:]); s=np.array(mx.logsumexp(z[:-1],axis=-1)-mx.take_along_axis(z[:-1],y[:,None],axis=-1)[:,0])
        for j,v in zip(own[1:],s):
            if j>=i: out[j]+=v
    return out
def once(q):                                                  # drop a run of 1-4 words that repeats the words just before it
    o=[]
    for w in q:
        o.append(w); ch=True
        while ch:
            ch=False
            for k in (4,3,2,1):
                if len(o)>=2*k and o[-k:]==o[-2*k:-k]: del o[-k:]; ch=True; break
    return o
def segs(s):                                                  # one automatic sentence rule for everyone, same as the research code
    out=[]
    for q in s:
        c=[]
        for w in q:
            if w in ("and","then","so","but") and len(c)>=6: out.append(c); c=[]
            c.append(w)
            if len(c)>=30: out.append(c); c=[]
        if c: out.append(c)
    return out
def sentences(text): return segs([q for q in (once([w for w in re.findall(r"[a-z]+(?:'[a-z]+)*",l.lower().replace("\u2019","'")) if w not in FILL]) for l in re.split(r"[\n.!?]+",text)) if q])
def mattr(w,n=50): return len(set(w))/len(w) if len(w)<=n else np.mean([len(set(w[i:i+n]))/n for i in range(len(w)-n+1)])
def early(s,z):                                               # the three measures after every 50 words; higher always means more like DLD
    e=np.cumsum([len(q) for q in s]); w=[x for q in s for x in q]; out=[]
    for c in range(1,TOP+1): j=min(np.searchsorted(e,c*STEP),len(e)-1) if c<TOP else len(e)-1; n=int(e[j]); out.append((-n/(j+1),-mattr(w[:n]),float(np.mean(z[:n])),n))
    return np.array(out,float)
def setup():
    import pickle; W=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; D=pickle.load(open(W+"kids2.pkl","rb")).reset_index(drop=True); Z=pickle.load(open(W+"word_surprise_en.pkl","rb"))["surprise"]
    k=np.flatnonzero((D.lab=="canada")&(D.y==0)); k=np.random.default_rng(60).permutation(k)[:60]; a=D.age.to_numpy(float)[k]; E=np.array([early(D.g[i],Z[i]) for i in k]); A=np.c_[np.ones(60),a]; full=E[:,-1,3]; P={}; d={}
    for c in range(TOP):
        b=np.linalg.lstsq(A,E[:,c,:3],rcond=None)[0]; r=E[:,c,:3]-A@b; sd=r.std(0); o=dict(level=b[0].tolist(),per_month=b[1].tolist(),spread=sd.tolist())
        for n,m in (("new",3),("old",2)): s=(r/sd)[:,:m].mean(1); o["line_"+n]=float(np.quantile(s,.8)); d[n,c]=s-o["line_"+n]
        P[c]=o
    for c in range(TOP-1):
        go=full>E[:,c,3]
        for n in ("new","old"): P[c]["wobble_"+n]=float((d[n,TOP-1][go]-d[n,c][go]).std()) if go.sum()>=10 else None
    json.dump(dict(note="Learned from 60 typical Canadian children (ENNI, TalkBank). Averages only.",ages=[float(a.min()),float(a.max())],after=[P[c] for c in range(TOP)]),open(SETUP,"w"),indent=0); print("saved; ages",a.min(),"to",a.max(),"| typical story, words",np.median(full))
def check(age,text):
    P=json.load(open(SETUP)); s=sentences(text); w=[x for q in s for x in q]
    if len(w)<STEP: return dict(words=len(w),need=STEP)
    z=surprise(w); E=early(s,z); steps=[]
    for c in range(min(TOP-1,len(w)//STEP)):
        p=P["after"][c]; r=(E[c,:3]-np.array(p["level"])-age*np.array(p["per_month"]))/np.array(p["spread"]); o=dict(words=int(E[c,3]),parts=(-r*np.array([1,1,-1])).round(2).tolist())   # plus = longer, more different words, more surprising
        for n,m in (("new",3),("old",2)): x=r[:m].mean()-p["line_"+n]; q=p["wobble_"+n]; o[n]=dict(past=round(float(x),3),band=None if q is None else round(SURE*q,3),sure=bool(q is not None and abs(x)>SURE*q))
        steps.append(o)
    say=lambda n: next(((o["words"],"flag" if o[n]["past"]>0 else "no flag") for o in steps if o[n]["sure"]),None)
    return dict(words=len(w),each=[(x,round(float(v),1)) for x,v in zip(w,z)],average=round(float(z.mean()),2),steps=steps,new=say("new"),old=say("old"),ages=P["ages"])
if __name__=="__main__":
    k=sys.argv[1] if len(sys.argv)>1 else ""
    if k=="setup": setup()
    elif k=="check":
        import pickle,time; S=pickle.load(open(os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/word_surprise_en.pkl","rb")); r=np.random.default_rng(1).permutation(len(S["words"]))[:25]; t=time.time(); model(); print("model ready in",round(time.time()-t,1),"s"); t=time.time(); G=[surprise(S["words"][i]) for i in r]
        D=np.concatenate([np.abs(g-S["surprise"][i]) for g,i in zip(G,r)]); print("25 children,",len(D),"words in",round(time.time()-t,1),"s | typical difference per word",round(float(np.median(D)),4),"largest",round(float(D.max()),3),"| largest difference in a child's average",round(max(abs(g.mean()-np.mean(S["surprise"][i])) for g,i in zip(G,r)),4))
    else: sys.exit("setup or check")
