#!/usr/bin/env python3
# FirstWords - round 7 (code by Claude, 2026-12-24). PRACTICE, children used before, not in the tally. Totals only, never a child's words.
# Rules written and committed before anything below was run. One try each.
#
# F  WHEN IT SAYS "SURE", DOES A SECOND STORY AGREE? The first half of each child's words is story 1, the rest is story 2. Version 2 is set up on 60
#    typical local children for each half. "Sure" = story 1's score is further from its line than k standard deviations of how much those 60
#    children's scores move from story 1 to story 2. Canada alone picks k: the smallest of 0.25, 0.5, 0.75, 1, 1.25, 1.5 that meets the rule there.
#    KEEP if both US groups, with that k unchanged, meet the same rule: at least half of all children get a sure answer (93 typical : 7 problem),
#    story 2 gives the same answer for at least 90% of the sure ones, and that is at least 10 points more than for the "not sure" ones.
#    Already known: over everybody the two halves agree for 86% (Canada), 77% and 73% (US groups).
# G  IS IT ONLY MISHEARING? The computer hears children with DLD worse, and that alone scores 0.90 on the 290 recordings. So compare each child with
#    DLD only with typical children misheard about equally often (share of wrong words within 5 points). CHECKED AFTERWARDS on saved scores.
#    If version 2 still scores 0.80 or more there AND beats length and variety with a 95% range above 0, we may say mishearing is not the whole
#    story. If not, the board must say the recordings result cannot be told apart from mishearing. Reported whatever comes out.
# H  DOES STOPPING EARLY MAKE THE FAIRNESS GAP WORSE? Black and white typical children flagged, stopping early (setting 2) against the whole story. No way
#    to win here: if the gap grows by more than 2 points in either US group, the board must say so.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_round7.py   -> results/round7.csv, once
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_richer_model as m,ext_simple_version as v,ext_round4 as r4
OUT=os.path.join(m.ROOT,"results/round7.csv"); KS=[.25,.5,.75,1,1.25,1.5]; TOP=r4.TOP
def two(job):   # the three measures for each half, cut at the sentence end nearest the middle word
    s,z=job; e=np.cumsum([len(q) for q in s]); w=[x for q in s for x in q]
    if len(s)<2: return [[np.nan]*3]*2
    c=min(max(int(np.argmin(abs(e-e[-1]/2)))+1,1),len(s)-1); n=e[c-1]; f=lambda k,x,q:(-len(x)/k,-r4.mattr(x),np.mean(q)) if len(x)>=10 else (np.nan,)*3
    return [f(c,w[:n],z[:n]),f(len(s)-c,w[n:],z[n:])]
def partF(job):
    H,a,y,g,seed,B,boot,ks=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        i,p,q=r4.draw(r,y,60,boot); d=[]
        for h in (0,1): s=r4.std(H[:,h],a,i).mean(1); d.append(s-np.quantile(s[i],.8))
        sd=(d[0][i]-d[1][i]).std(); same=(d[0]>0)==(d[1]>0)
        for k in ks:
            ok=np.abs(d[0])>k*sd; W=np.zeros(len(y)); np.add.at(W,p,.07/len(p)); np.add.at(W,q,.93/len(q)); av=lambda x,c:(W[c]*x[c]).sum()/W[c].sum() if W[c].sum()>0 else np.nan
            o=dict(k=k,sure=av(ok,W>0),same_sure=av(same,ok),same_not_sure=av(same,~ok),same_all=av(same,W>0),problem_sure_flag=(ok&(d[0]>0))[p].mean(),problem_sure_no_flag=(ok&(d[0]<=0))[p].mean(),problem_not_sure=(~ok)[p].mean(),typical_sure_flag=(ok&(d[0]>0))[q].mean(),typical_sure_no_flag=(ok&(d[0]<=0))[q].mean(),typical_not_sure=(~ok)[q].mean())
            for h in ("Black","white"):
                if (g[q]==h).any(): o[f"typical {h} not sure"]=(~ok)[q[g[q]==h]].mean(); o[f"typical {h} sure flag"]=(ok&(d[0]>0))[q[g[q]==h]].mean()
            out.append(o|dict(gain=o["same_sure"]-o["same_not_sure"]))
    return pd.DataFrame(out)
def partG(job):
    old,new,mis,a,y,c,seed,B,boot=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        t=r.permutation(np.flatnonzero(y==0)); i=t[:60]; q=t[60:][~np.isin(c[t[60:]],c[i])]; p=np.flatnonzero(y==1)
        if boot: p,q=r.choice(p,len(p)),r.choice(q,len(q))
        near=np.abs(mis[p][:,None]-mis[q][None])<=.05; use=near.sum(1)>=3; o=dict(dld_with_match=use.mean(),typical_per_child=near.sum(1)[use].mean())
        for n,X in (("version 2",new),("length and variety",old),("heard badly alone",mis[:,None])):
            s=v.one(X,a,i)[0]; w=(s[p][:,None]>s[q][None])+.5*(s[p][:,None]==s[q][None]); o[n+", all"]=w.mean(); o[n+", matched"]=np.mean([(w[k][near[k]]).mean() for k in np.flatnonzero(use)])
        out.append(o|dict(gain_matched=o["version 2, matched"]-o["length and variety, matched"]))
    return pd.DataFrame(out)
def partH(job):
    M,a,y,g,seed,B,boot=job; r=np.random.default_rng(seed); out=[]; n=M[:,:,3]; full=n[:,-1]; ix=np.arange(len(y))
    for _ in range(B):
        i,p,q=r4.draw(r,y,60,boot); d=np.empty(n.shape); sd=np.full(TOP,np.inf)
        for c in range(TOP): s=r4.std(M[:,c,:3],a,i).mean(1); d[:,c]=s-np.quantile(s[i],.8)
        for c in range(TOP-1):
            go=i[full[i]>n[i,c]]
            if len(go)<10: break
            sd[c]=(d[go,-1]-d[go,c]).std()
        ok=np.abs(d)>2*sd; ok[:,-1]=True; ans=d[ix,ok.argmax(1)]>0; whole=d[:,-1]>0; o={}
        for h in ("Black","white"): z=q[g[q]==h]; o[f"early, flagged {h}"]=ans[z].mean(); o[f"whole, flagged {h}"]=whole[z].mean()
        o["early gap"]=o["early, flagged Black"]-o["early, flagged white"]; o["whole gap"]=o["whole, flagged Black"]-o["whole, flagged white"]; out.append(o|dict(gap_change=o["early gap"]-o["whole gap"]))
    return pd.DataFrame(out)
if __name__=="__main__":
    if os.path.exists(OUT): sys.exit("already run once: "+OUT)
    from difflib import SequenceMatcher
    F=v.data(); D=pickle.load(open(r4.W+"kids2.pkl","rb")); Z=pickle.load(open(r4.W+"word_surprise_en.pkl","rb"))["surprise"]; K=pickle.load(open(r4.W+"surprise_audio.pkl","rb")); L={}; US=m.LABS[1:]; rows=[]
    def wrong(k): A,B=[w.lower() for w in k["A_words"]],[w.lower() for w in k["D_words"]]; return sum(max(j-i,q-p) for t,i,j,p,q in SequenceMatcher(None,A,B,autojunk=False).get_opcodes() if t!="equal")/len(A)
    mis=np.array([wrong(k) for k in K]); y=np.array([k["y"] for k in K]); a=np.array([k["age"] for k in K]); c=np.array([k["child"] for k in K]); old=-np.array([[k["D_len"],k["D_var"]] for k in K],float); new=np.c_[old,[np.mean(k["D_each"]) for k in K]]
    with ProcessPoolExecutor(6) as ex:
        H=np.array(list(ex.map(two,zip(D.g,Z),chunksize=40)),float); E=np.array(list(ex.map(r4.early,zip(D.g,Z),chunksize=40)))
        for l in m.LABS: o=((F.lab==l)&(F.y>=0)).to_numpy()&~np.isnan(H).any((1,2)); G=F[o]; L[l]=(H[o],E[o],G.age.to_numpy(float),G.y.to_numpy(),G.g.to_numpy())
        go=lambda fn,arg,B,b,*x:[ex.submit(fn,(*arg,s,B,b,*x)) for s in range(4)]; res=lambda q:pd.concat([x.result() for x in q])
        half=lambda l:(L[l][0],*L[l][2:]); c0=res(go(partF,half("canada"),125,False,KS)).groupby("k").mean(); meets=lambda t:(t.sure>=.5)&(t.same_sure>=.9)&(t.gain>=.1)
        print("F, Canada only, picking k\n"+c0[["sure","same_sure","same_not_sure","same_all"]].round(3).to_string()); z=meets(c0); k=z.idxmax() if z.any() else None; print("picked:",k)
        for t in c0.reset_index().itertuples(): rows+=[dict(part="F",place="Canada",what=f"{w}, k {t.k}",value=getattr(t,w)) for w in ("sure","same_sure","same_not_sure")]
        jobs={("F",l,b):go(partF,half(l),125,b,[k]) for l in m.LABS for b in (False,True)} if k else {}
        jobs|={("G","recordings",b):go(partG,(old,new,mis,a,y,c),125,b) for b in (False,True)}|{("H",l,b):go(partH,(L[l][1],*L[l][2:]),75,b) for l in US for b in (False,True)}
        R={q:res(x) for q,x in jobs.items()}
    for (part,l,b),A in R.items():
        if b: continue
        Q=R[part,l,True]; rows+=[dict(part=part,place=m.NAME.get(l,l),what=w,value=A[w].mean(),lo=Q[w].quantile(.025),hi=Q[w].quantile(.975)) for w in A.columns]
    T=pd.DataFrame(rows); T.round(4).to_csv(OUT,index=False); print("\n".join(f"{r.part} {r.place:16s} {r.what:32s} {r.value:.3f}"+("" if pd.isna(r.lo) else f" [{r.lo:.3f}, {r.hi:.3f}]") for r in T.itertuples() if ", k " not in r.what))
    f=[bool(meets(R["F",l,False].mean())) for l in m.LABS] if k else [False]*3; A,Q=R["G","recordings",False].mean(),R["G","recordings",True]
    print("\nF keep:",all(f[1:]),"| each group:",f,"\nG mishearing is not the whole story:",bool(A["version 2, matched"]>=.8 and Q.gain_matched.quantile(.025)>0),"\nH gap grows by more than 2 points:",{l:bool(R["H",l,False].gap_change.mean()>.02) for l in US})
