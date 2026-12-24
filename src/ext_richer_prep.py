#!/usr/bin/env python3
# FirstWords - prepares the private files for ext_richer_model.py (code written by Claude, 2026-12-23)
# Runs only on this computer: the two models are downloaded once from Hugging Face, no child's words go anywhere.
# The files it writes hold children's words. Keep them in a folder git ignores (FIRSTWORDS_WORK). Prints totals only.
#   1  .venv/bin/python src/ext_richer_prep.py texts         cleaned sentences, English and Dutch -> kids.pkl, kids_nl.pkl
#   2  python src/ext_richer_prep.py fix                     grammar corrections (vennify/t5-base-grammar-correction)
#   3  python src/ext_richer_prep.py lm en|nl MODEL          word surprise (Qwen2.5-1.5B is the planned one, Qwen2.5-0.5B the repeat)
# Steps 2 and 3 need torch and transformers (a separate environment) and a Mac graphics chip; about 15 and 35 minutes.
import os,sys,re,io,glob,csv,time,pickle,collections,contextlib
import numpy as np, pandas as pd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+"/src"); B=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; csv.field_size_limit(10**8)
def once(q):                      # drop a run of 1-4 words that repeats the words just before it
    o=[]
    for w in q:
        o.append(w); ch=True
        while ch:
            ch=False
            for k in (4,3,2,1):
                if len(o)>=2*k and o[-k:]==o[-2*k:-k]: del o[-k:]; ch=True; break
    return o
def segs(s):                       # same rule everywhere, so typists' sentence habits matter less
    out=[]
    for q in s:
        c=[]
        for w in q:
            if w in ("and","then","so","but") and len(c)>=6: out.append(c); c=[]
            c.append(w)
            if len(c)>=30: out.append(c); c=[]
        if c: out.append(c)
    return out
def nice(c): t=" ".join("I" if w=="i" else "I'"+w[2:] if w.startswith("i'") else w for w in c); return t[0].upper()+t[1:]+"."
SMALL=set("a an the this that these those is are was were am be been being do does did have has had will would can could shall should may might must to of in on at by for with from up down out off over under into he she it they we you i him her them us me his their its our your my and but or so because if when while then not there".split())

def texts():
    global os
    import ext_fresh_us as f, poster_figures_detector as P, stage3_delay_classifier as s3, ext_fairness_ethnicity as ef; os.chdir(R)
    def sents(path): 
        u=[[x for x in w if x not in f.FILL] for w,_ in f.chi(path)]; return [x for x in u if x]
    out=[]
    E,LEX,FIN=f.old_children(); e=s3.load_enni().reset_index(drop=True); assert len(e)==len(E) and (e.child_id.astype(str).values==E.cid.values).all()
    for r,x in zip(e.itertuples(),E.itertuples()): out.append(dict(lab="canada",cid=x.cid,y=int(x.y),age=x.age,mluw=x.mluw,mattr50=x.mattr50,eth=None,s=sents("data/childes/"+r.file)))
    files={os.path.basename(x):x for x in glob.glob(os.path.join(ef.GILLAM,"**","*.cha"),recursive=True)}
    for x in P.gillam().itertuples(): out.append(dict(lab="usa1",cid=x.cid,y=int(x.y),age=x.age,mluw=x.mluw,mattr50=x.mattr50,eth=x.eth,s=sents(files[x.cid])))
    # new US: same linking as new_children, but keep the typed sentence marks. Capture by wrapping words()
    store={}; old=f.words
    def cut(t):
        t=re.sub(r"\([^()]*\)"," ",t.replace("\x92","'").replace("\u2019","'")); out=[[]]
        for x in t.split():                                   # same word rule as ext_fresh_us.words, sentence ends kept
            w="".join(c for c in x if c.isalpha() or c in "'-").lower().strip("'-")
            if w and not re.fullmatch(r"x+",w) and w not in f.FILL: out[-1].append(w)
            if re.search(r"[.?!][\"')]*$",x): out.append([])
        return [q for q in out if q]
    cur=[]
    def spy(t): cur.append(cut(t)); return old(t)
    f.words=spy; m0=f.s2.mattr
    def mat(w):
        store[id(w)]=None; mat.hold.append((tuple(w),[q for z in cur for q in z])); cur.clear(); return m0(w)
    mat.hold=[]; f.s2.mattr=mat
    d=f.new_children(LEX,FIN); f.words=old; f.s2.mattr=m0
    # children below 50 words never reach mattr(), so their text would stay in cur: match on the word list itself
    H={}
    for w,s in mat.hold:
        n=len(w); flat=[]; k=len(s)
        while k>0 and sum(map(len,flat))<n: k-=1; flat.insert(0,s[k])
        assert [x for q in flat for x in q]==list(w); H[(n,round(m0(list(w)),9))]=flat
    for x in d.itertuples(): out.append(dict(lab="usa2",cid=x.cid,y=int(x.y),age=x.age,mluw=x.mluw,mattr50=x.mattr50,eth=x.eth,y85=int(x.y_score85),s=H[(x.nw,round(x.mattr50,9))]))
    D=pd.DataFrame(out); D["s"]=[[once(q) for q in s] for s in D.s]; pickle.dump(D,open(B+"kids.pkl","wb"))
    for l,g in D.groupby("lab",sort=False): print(l,"children",len(g),"words",sum(len(q) for s in g.s for q in s))
def dutch():
    src=open(R+"/src/ext_dutch_transfer.py").read().split("W = [")[0]
    g={"__file__":R+"/src/ext_dutch_transfer.py","__name__":"x"}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,"nl","exec"),g)
    D=g["D"]; D=D[(D.cohort!="456")&(D.t=="T1")].reset_index(drop=True)
    import os
    D["s"]=[[once(q) for q in g["utts"](os.path.join(g["ZW"],*r.cid.split("/")[:2],r.cid.split("/")[2]+"_T1.cha"))] for r in D.itertuples()]
    D=D.rename(columns={"age_months":"age"}); D["lab"]="dutch"; 
    pickle.dump(D[["lab","cid","y","age","mluw","mattr50","cohort","s"]],open(B+"kids_nl.pkl","wb")); print("Dutch children",len(D),"with DLD",int(D.y.sum()))
def fix():
    import torch; from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
    D=pickle.load(open(B+"kids.pkl","rb")); D["g"]=[segs(s) for s in D.s]; pickle.dump(D,open(B+"kids2.pkl","wb")); S=sorted({nice(c) for g in D.g for c in g if len(c)>=3},key=len); out={}
    m="vennify/t5-base-grammar-correction"; tk=AutoTokenizer.from_pretrained(m); M=AutoModelForSeq2SeqLM.from_pretrained(m,dtype=torch.float16).to("mps").eval()
    with torch.no_grad():
        for i in range(0,len(S),192):
            b=S[i:i+192]; e=tk(["grammar: "+x for x in b],return_tensors="pt",padding=True).to("mps"); o=M.generate(**e,max_new_tokens=int(e.input_ids.shape[1]*1.2)+4,num_beams=1,do_sample=False); out.update(zip(b,tk.batch_decode(o,skip_special_tokens=True)))
    pickle.dump(out,open(B+"fixed.pkl","wb")); print("pieces corrected",len(out))
def lm(lang,name):
    import torch; from transformers import AutoTokenizer,AutoModelForCausalLM
    D=pickle.load(open(B+("kids_nl.pkl" if lang=="nl" else "kids.pkl"),"rb")); m="Qwen/"+name; tk=AutoTokenizer.from_pretrained(m); M=AutoModelForCausalLM.from_pretrained(m,dtype=torch.float16).to("mps").eval(); L=M.config.num_hidden_layers; t0=time.time(); BS=16; mid={}
    M.model.layers[L//2-1].register_forward_hook(lambda a,b,o: mid.__setitem__("h",(o[0] if isinstance(o,tuple) else o)))
    W=[]                                                      # windows of 110 words, 10 of them only as a lead-in
    for k,s in enumerate(D.s):
        w=[x for q in s for x in q]; i=0
        while i<len(w):
            a=max(0,i-10); W.append((k,w[a:i+100],i-a)); i+=100
    W.sort(key=lambda z:sum(map(len,z[1]))); n=len(D); A=np.zeros((n,4)); H=np.zeros((n,M.config.hidden_size)); C=np.zeros(n); bos=tk.encode("\n")
    with torch.no_grad():
        for b in range(0,len(W),BS):
            X=[];O=[]
            for k,w,lead in W[b:b+BS]:
                ids=list(bos); own=[-1]*len(ids)
                for j,x in enumerate(w): t=tk.encode(" "+x); ids+=t; own+=[j]*len(t)
                X.append(ids); O.append(own)
            T=max(map(len,X)); x=torch.full((len(X),T),tk.pad_token_id or 0); a=torch.zeros_like(x)
            for r,i in enumerate(X): x[r,:len(i)]=torch.tensor(i); a[r,:len(i)]=1
            x=x.to("mps"); z=M.model(input_ids=x,attention_mask=a.to("mps"),use_cache=False).last_hidden_state; h=mid["h"].float().cpu().numpy()
            lp=np.concatenate([torch.nn.functional.cross_entropy(M.lm_head(z[r:r+2,:-1]).float().flatten(0,1),x[r:r+2,1:].flatten(),reduction="none").view(-1,T-1).cpu().numpy() for r in range(0,len(X),2)])
            for r,(k,w,lead) in enumerate(W[b:b+BS]):
                own=np.array(O[r]); sp=np.zeros(len(w)); np.add.at(sp,own[1:][own[1:]>=0],lp[r,:len(own)-1][own[1:]>=0]); keep=np.arange(len(w))>=lead; sm=np.array([z in SMALL for z in w])
                A[k]+=[sp[keep].sum(),keep.sum(),sp[keep&sm].sum(),(keep&sm).sum()]; p=np.flatnonzero(own>=lead); H[k]+=h[r,p].sum(0); C[k]+=len(p)
            if b//BS%20==0: print(b,"of",len(W),round(time.time()-t0),"s",flush=True)
    np.savez(B+("lm_nl_" if lang=="nl" else "lm_")+name+".npz",surprise=A[:,0]/A[:,1],small=A[:,2]/A[:,3],inner=H/C[:,None]); print("done, missing",int(np.isnan(A[:,0]).sum()))
if __name__=="__main__":
    k=sys.argv[1] if len(sys.argv)>1 else ""
    if k=="texts": texts(); dutch()
    elif k=="fix": fix()
    elif k=="lm": lm(*sys.argv[2:4])
    else: sys.exit(__doc__ or "texts, fix or lm")
