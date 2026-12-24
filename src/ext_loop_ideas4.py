#!/usr/bin/env python3
# FirstWords - round 2 of the Dec 24 loop (code by Claude). PRACTICE on children used before: not in the tally. Totals only; children's
# words stay on this laptop and are never printed. Rules written before running:
# MARKS  What does word surprise react to? Experts marked mistakes in the Canadian and first US lab transcripts ([* ...] codes). For each
#        child with a mark: how often is a marked word more surprising than another word of the SAME child (0.50 = no difference)?
#        FINDS MISTAKES if the average is at least 0.65 with the lower end of its 95% range above 0.60 in both labs, and marked verbs
#        against the same child's other verbs at least 0.60 with the lower end above 0.50 in both labs.
#        Also reported, no rule: a marked word among the child's 5 most surprising words against chance; the score with marked words left out.
# TWINS  Can dialect grammar alone cause false flags? Typical children's stories (white children in the first US lab, all typical in Canada)
#        are copied and changed by fixed rules that published work describes for African American English: he runs > he run; he is
#        running > he running; they were > they was; the boy's dog > the boy dog. Three copies: at every chance, at 1 chance in 4, and a
#        control that changes only the tense at the same verbs, in correct standard English (runs > ran, is > was, were > are).
#        CAUSE SHOWN if every-chance copies are flagged at least 5 points more than the same children's own stories, range above 0, in both
#        labs, and the tense copies move the flags less than half as much. The line comes from 60 typical children with unchanged stories.
#        Limits: machine-made copies, four grammar forms only, nobody uses them at every chance. It shows what could happen, not why
#        real Black children are flagged. Small model (Qwen2.5-0.5B), which gave the same scores as the larger one.
#   .venv/bin/python src/ext_loop_ideas4.py texts   |   (torch environment) python src/ext_loop_ideas4.py words   |   .venv ... run
import os,sys,re,io,glob,pickle,builtins,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
W=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; FILE=W+"loop4.pkl"; MARK="zzq"; COPIES=["own","every chance","1 in 4","tense only"]; KEEP={"it's","that's","what's","there's","here's","let's","who's","where's","how's"}
def once(o):                                                  # same as ext_richer_prep.once, on (word, tag, marked)
    out=[]
    for x in o:
        out.append(x); ch=True
        while ch:
            ch=False; w=[z[0] for z in out]
            for k in (4,3,2,1):
                if len(w)>=2*k and w[-k:]==w[-2*k:-k]: del out[-k:]; ch=True; break
    return out
def texts():
    import ext_fresh_us as f,stage3_delay_classifier as s3,ext_fairness_ethnicity as ef
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); D=pickle.load(open(W+"kids.pkl","rb")).reset_index(drop=True); e=s3.load_enni().reset_index(drop=True); G={os.path.basename(x):x for x in glob.glob(os.path.join(ef.GILLAM,"**","*.cha"),recursive=True)}
    can=D.index[D.lab=="canada"]; assert len(can)==len(e); path={i:"data/childes/"+q for i,q in zip(can,e.file)}|{i:G[D.cid[i]] for i in D.index[D.lab=="usa1"]}
    f.open=lambda p,*a,**k: io.StringIO(re.sub(r"([A-Za-z'\-]+)(@\S*)?((?:\s*\[:+[^\]]*\])?(?:\s*\[\*[^\]]*\])+)",lambda z:z[1]+MARK+(z[2] or "")+z[3],re.sub(r"\n\t"," ",builtins.open(p,encoding="utf-8",errors="ignore").read())))
    past=collections.defaultdict(collections.Counter); out={}; bad=collections.Counter(); aligned=[0,0]
    for i,p in path.items():
        S=[]
        for w,m in f.chi(p):
            ok=bool(m) and len(m)==len(w); aligned[0]+=ok; aligned[1]+=1; q=[(x[:-3] if x.endswith(MARK) else x,m[j] if ok else "",x.endswith(MARK)) for j,x in enumerate(w)]
            for x,t,_ in q:
                if t.startswith("verb|") and "~" not in t and "-Fin-Ind-Past" in t: past[t.split("|")[1].split("-")[0]][x]+=1
            q=[z for z in q if z[0] not in f.FILL]
            if q: S.append(once(q))
        if [[z[0] for z in q] for q in S]!=D.s[i]: bad[D.lab[i]]+=1; continue
        out[i]=S
    print("children matched exactly",len(out),"of",len(path),"| not matched",dict(bad),"| sentences with usable word tags",round(aligned[0]/aligned[1],3))
    past={k:c.most_common(1)[0][0] for k,c in past.items()}; r=np.random.default_rng(24); T={}; n=collections.Counter()
    def twin(q,how):
        o=[]
        for j,(w,t,_) in enumerate(q):
            P=t.split("~"); lem=P[0].split("|")[1].split("-")[0] if "|" in P[0] else ""; new=None; ten=w; be="|be-" in P[-1] and "-Pres-" in P[-1]; mid=0<j<len(q)-1
            if len(P)==1 and be and w in ("is","are") and mid: new,ten,kind="",{"is":"was","are":"were"}[w],"is or are left out"
            elif len(P)==2 and be and w.endswith(("'s","'re")) and w not in KEEP and j<len(q)-1: new,kind=w.rsplit("'",1)[0],"is or are left out"
            elif len(P)==1 and t.startswith("verb|") and "-Pres-S3" in t and lem!="be" and w.endswith("s") and lem.isalpha() and lem!=w: new,ten,kind=lem,past.get(lem,w),"verb without -s"
            elif w=="were" and "-Past-P3" in t: new,ten,kind="was","are","was for were"
            elif len(P)==2 and P[0].split("|")[0] in ("noun","propn") and P[1].startswith("part|") and w.endswith("'s") and j<len(q)-1: new,kind=w[:-2],"no possessive 's"
            if new is None or how=="own" or (how=="1 in 4" and r.random()>.25): o.append(w); continue
            z=ten if how=="tense only" else new
            if how=="every chance": n[kind]+=1; hit[0]+=1
            if z: o.append(z)
        return o
    for i in out:
        if D.y[i]!=0 or (D.lab[i]=="usa1" and D.eth[i]!="European American"): continue
        hit=[0]; T[i]={h:[z for z in (twin(q,h) for q in out[i]) if z] for h in COPIES}; T[i]["edits"]=hit[0]
    print("typical children copied",collections.Counter(D.lab[i] for i in T),"| changes",dict(n),"| per 100 words",{l:round(100*sum(T[i]["edits"] for i in T if D.lab[i]==l)/sum(len(x) for i in T if D.lab[i]==l for x in T[i]["own"]),2) for l in ("usa1","canada")}); print("children with a marked mistake",collections.Counter(D.lab[i] for i in out if any(z[2] for q in out[i] for z in q)),"marks",sum(z[2] for S in out.values() for q in S for z in q))
    pickle.dump(dict(sent=out,twins=T),open(FILE,"wb"))
def words():
    import ext_loop_ideas3 as L; Z=pickle.load(open(FILE,"rb")); D=pickle.load(open(W+"kids.pkl","rb")).reset_index(drop=True); T=Z["twins"]; ix=list(T)
    R=L.score_all({h:([[x for q in T[i][h] for x in q] for i in ix],[]) for h in COPIES}); Z["scores"]={h:dict(zip(ix,R[h])) for h in COPIES}; pickle.dump(Z,open(FILE,"wb"))
def run():
    import pandas as pd,ext_loop_ideas as L; from ext_fresh_us import s2; v,m=L.v,L.m; F=L.load(); D=pickle.load(open(W+"kids.pkl","rb")).reset_index(drop=True); Z=pickle.load(open(FILE,"rb")); S=pickle.load(open(W+"word_surprise_en.pkl","rb"))["surprise"]; R=[]; r=np.random.default_rng(0)
    au=lambda a,b: float(((a[:,None]>b).mean()+.5*(a[:,None]==b).mean())); ci=lambda x,n=2000: [np.mean(x),*np.quantile([np.mean(r.choice(x,len(x))) for _ in range(n)],[.025,.975])]
    for l in ("canada","usa1"):
        A,V,H,C,K,marks=[],[],[],[],[],0; no=F[F.lab==l].copy()
        for i in Z["sent"]:
            if D.lab[i]!=l: continue
            q=[z for s in Z["sent"][i] for z in s]; k=np.array([z[2] for z in q]); vb=np.array([z[1].startswith(("verb|","aux|")) for z in q]); s=S[i]; assert len(s)==len(q)
            if i in no.index: no.loc[i,"surprise"]=s[~k].mean()
            if not k.any(): continue
            marks+=k.sum(); A.append(au(s[k],s[~k])); K.append(D.y[i])
            if (k&vb).any() and (vb&~k).any(): V.append(au(s[k&vb],s[vb&~k]))
            H.append(k[np.argsort(-s)[:5]].any()); C.append(1-np.prod([(len(k)-k.sum()-j)/(len(k)-j) for j in range(5)]))
        for w,x in (("marked word more surprising than another word",A),("marked verb more surprising than another verb",V),("a marked word is in the top 5",H),("the same by chance",C)): R.append(dict(part="MARKS",place=m.NAME[l],what=w,children=len(x),value=ci(x)[0],lo=ci(x)[1],hi=ci(x)[2]))
        X=F[F.lab==l]; y=X.y.to_numpy(); a=X.age.to_numpy(); ty=np.flatnonzero(y==0); sc=[]
        for _ in range(300):
            t=r.permutation(ty); i,q=t[:60],np.r_[t[60:],np.flatnonzero(y==1)]; sc.append([m.auc(y[q],v.one(np.c_[-X.mluw,-X.mattr50,z],a,i)[0][q]) for z in (X.surprise.to_numpy(),no.surprise.to_numpy())])
        for w,z in zip(("version 2 score","version 2 score, marked words left out"),np.mean(sc,0)): R.append(dict(part="MARKS",place=m.NAME[l],what=w,children=len(X),value=z,lo=np.nan,hi=np.nan))
        print(l,"marks used",marks)
    ok=lambda w,a,b: all(x["value"]>=a and x["lo"]>b for x in R if x["what"]==w); print("FINDS MISTAKES:",ok("marked word more surprising than another word",.65,.60) and ok("marked verb more surprising than another verb",.60,.50))
    small=pickle.load(open(W+"loop3.pkl","rb"))["scores"]; good=[]
    for l in ("usa1","canada"):
        X=F[(F.lab==l)&(F.y==0)].copy(); k=np.flatnonzero((D.lab==l)&(D.y>=0)); X["surprise"]=pd.Series(small[l,"real"],index=k).loc[X.index]; ix=[i for i in Z["twins"] if D.lab[i]==l]; T=Z["twins"]; f=lambda q:(np.mean([len(s) for s in q]),s2.mattr([w for s in q for w in s])); b={i:f(T[i]["own"]) for i in ix}; pos=X.index.get_indexer(ix); assert (pos>=0).all(); a=X.age.to_numpy(); M=np.c_[-X.mluw,-X.mattr50,X.surprise]; E={}
        assert max(abs(Z["scores"]["own"][i]-X.surprise[i]) for i in ix)<.05
        for h in COPIES: q=np.array([f(T[i][h]) for i in ix])-np.array([b[i] for i in ix]); E[h]=M[pos]+np.c_[-q,[Z["scores"][h][i]-Z["scores"]["own"][i] for i in ix]]
        res={c:[] for c in ("all","no")}; per={c:np.zeros((len(ix),4,2)) for c in res}
        for _ in range(500):
            i=r.permutation(len(X))[:60]; out=~np.isin(pos,i)
            for c,cols in (("all",[0,1,2]),("no",[0,1])):
                Q=np.r_[M,*[E[h] for h in COPIES]][:,cols]; s,line=v.one(Q,np.r_[a,*[a[pos]]*4],i); g=(s[len(M):].reshape(4,-1)>line).T; per[c][out,:,0]+=g[out]; per[c][out,:,1]+=1
        for c,n in (("all","version 2"),("no","length and variety only")):
            p=per[c][:,:,0]/per[c][:,:,1]
            for j,h in enumerate(COPIES): z=ci(p[:,j]); R.append(dict(part="TWINS",place=m.NAME[l],what=f"{n}: flagged, {h}",children=len(ix),value=z[0],lo=z[1],hi=z[2]))
            for j,h in enumerate(COPIES[1:],1): z=ci(p[:,j]-p[:,0]); R.append(dict(part="TWINS",place=m.NAME[l],what=f"{n}: change, {h}",children=len(ix),value=z[0],lo=z[1],hi=z[2])); 
            if c=="all": d,t=ci(p[:,1]-p[:,0]),np.mean(p[:,3]-p[:,0]); good.append(d[0]>=.05 and d[1]>0 and abs(t)<d[0]/2)
        sd=np.std(M[:,2]-np.polyval(np.polyfit(a,M[:,2],1),a))
        for j,h in enumerate(COPIES[1:],1): z=ci((E[h]-E["own"])[:,2]/sd); R.append(dict(part="TWINS",place=m.NAME[l],what=f"word surprise change in typical spreads, {h}",children=len(ix),value=z[0],lo=z[1],hi=z[2]))
    print("CAUSE SHOWN:",all(good),good); T=pd.DataFrame(R); T.round(4).to_csv(os.path.join(m.ROOT,"results/loop_marks_twins.csv"),index=False); print(T.round(3).to_string(index=False))
if __name__=="__main__": globals()[sys.argv[1]]()
