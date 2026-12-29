#!/usr/bin/env python3
# FirstWords - round 4 (code by Claude, 2026-12-24). PRACTICE: every child was scored before. Not in the tally. Totals only, never a child's words.
# Rules written and committed before anything below was run. All use version 2's setup: local typical children, line at their top 1 in 5.
#
# A  LISTEN ONLY AS LONG AS NEEDED. Every 50 words the tool scores the story so far. It stops once the score is further from the line than the
#    score usually still moves (1 standard deviation, measured on the 60 local typical children whose stories go on). Otherwise it keeps listening.
#    KEEP if, in ALL THREE groups: at least 30% fewer words are needed (93 typical : 7 problem), caught is at most 3 points lower and typical
#    flagged at most 3 points higher than with whole stories, and it agrees with the whole-story answer more often than stopping every child
#    at one fixed length that uses the same number of words.
# B  WOULD WE HAVE PICKED VERSION 2 WITHOUT SEEING THE ANSWER? All 63 mixes of six measures. Pick the best mix using two groups, score it on the
#    third, take turns. KEEP if the pick includes word surprise all three times, and on the group left out it beats length and variety
#    by 0.03 or more on average with a 95% range above 0.
# C  WRONG SORTING OR WRONG LINE? For Black and white children apart, in both US groups. KEEP as an explanation if, in BOTH: sorting among Black
#    children is at most 0.05 below sorting among white children, and with a line from 30 typical children of the same group the gap in
#    typical children flagged is 5 points or less while Black children with a problem are caught at most 10 points less often than white ones.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_round4.py   -> results/round4.csv
import os,sys,pickle,itertools; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_richer_model as m,ext_simple_version as v
from scipy.stats import rankdata
W=os.environ.get("FIRSTWORDS_WORK","").rstrip("/")+"/"; STEP=50; TOP=16; SIX=["mluw","mattr50","surprise","mistakes","fair","small"]; SIGN=np.array([-1,-1,1,1,1,1.])
MIX=[c for k in range(1,7) for c in itertools.combinations(range(6),k)]; PICK=np.array([[1/len(c) if j in c else 0 for c in MIX] for j in range(6)]); OLD,V2=MIX.index((0,1)),MIX.index((0,1,2))
def mattr(w,n=50): return len(set(w))/len(w) if len(w)<=n else np.mean([len(set(w[i:i+n]))/n for i in range(len(w)-n+1)])
def early(job):   # the three measures and the words used, at every checkpoint; a finished story keeps its last values
    s,z=job; e=np.cumsum([len(q) for q in s]); w=[x for q in s for x in q]; out=[]
    for c in range(1,TOP+1): j=min(np.searchsorted(e,c*STEP),len(e)-1) if c<TOP else len(e)-1; n=e[j]; out.append((-n/(j+1),-mattr(w[:n]),np.mean(z[:n]),n))
    return out
def std(M,a,i): b=np.linalg.lstsq(np.c_[np.ones(len(i)),a[i]],M[i],rcond=None)[0]; R=M-np.c_[np.ones(len(a)),a]@b; return R/R[i].std(0)
def aucs(y,S): r=rankdata(S,axis=0); p=y.sum(); return (r[y==1].sum(0)-p*(p+1)/2)/(p*(len(y)-p))
def draw(r,y,k,boot,pool=None):
    t=r.permutation(np.flatnonzero(y==0) if pool is None else pool); i,rest=t[:k],np.setdiff1d(np.flatnonzero(y==0),t[:k]); p=np.flatnonzero(y==1); return (i,r.choice(p,len(p)),r.choice(rest,len(rest))) if boot else (i,p,rest)
def partA(job):
    M,a,y,g,seed,B,boot=job; r=np.random.default_rng(seed); out=[]; n=M[:,:,3]; full=n[:,-1]
    for _ in range(B):
        i,p,q=draw(r,y,60,boot); d=np.empty(n.shape)
        for c in range(TOP): s=std(M[:,c,:3],a,i).mean(1); d[:,c]=s-np.quantile(s[i],.8)
        stop=np.full(len(y),TOP-1); open_=np.ones(len(y),bool)
        for c in range(TOP-1):
            go=i[full[i]>n[i,c]]
            if len(go)<10: break
            now=open_&(np.abs(d[:,c])>(d[go,-1]-d[go,c]).std()); stop[now]=c; open_&=~now
        ix=np.arange(len(y)); ans=d[ix,stop]>0; whole=d[:,-1]>0; used=n[ix,stop]; w=lambda x:.07*x[p].mean()+.93*x[q].mean(); mean=np.array([w(n[:,c]) for c in range(TOP)]); same=np.array([w((d[:,c]>0)==whole) for c in range(TOP)])
        o=dict(words=w(used),whole_words=w(full),saved=1-w(used)/w(full),caught=ans[p].mean(),whole_caught=whole[p].mean(),flagged=ans[q].mean(),whole_flagged=whole[q].mean(),agree=w(ans==whole),fixed_agree=np.interp(w(used),mean,same))
        o|=dict(caught_change=o["caught"]-o["whole_caught"],flagged_change=o["flagged"]-o["whole_flagged"],agree_gain=o["agree"]-o["fixed_agree"])
        for h in ("Black","white"):
            if (g[q]==h).any(): o[f"flagged {h}"]=ans[q[g[q]==h]].mean()
        out.append(o)
    return pd.DataFrame(out)
def partB(job):
    X,a,y,seed,B,boot=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B): i,p,q=draw(r,y,60,boot); j=np.r_[p,q]; out.append(aucs(y[j],(std(X,a,i)@PICK)[j]))
    return np.array(out)
def partC(job):
    X,a,y,g,seed,B,boot=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        o={}; i,p,q=draw(r,y,30,boot); s=std(X,a,i).mean(1); k=np.quantile(s[i],.8)
        for h in ("Black","white"):
            P,Q=p[g[p]==h],q[g[q]==h]; j=np.r_[P,Q]; o[f"sorting {h}"]=aucs(y[j],s[j]); o[f"mixed line flagged {h}"]=(s[Q]>k).mean(); o[f"mixed line caught {h}"]=(s[P]>k).mean()
            i2,p2,q2=draw(r,y,30,boot,np.flatnonzero((y==0)&(g==h))); P,Q=p2[g[p2]==h],q2[g[q2]==h]; s2=std(X,a,i2).mean(1); k2=np.quantile(s2[i2],.8); o[f"own line flagged {h}"]=(s2[Q]>k2).mean(); o[f"own line caught {h}"]=(s2[P]>k2).mean()
        for t in ("sorting","mixed line flagged","mixed line caught","own line flagged","own line caught"): o[t+" gap"]=o[t+" Black"]-o[t+" white"]
        out.append(o)
    return pd.DataFrame(out)
if __name__=="__main__":
    F=v.data(); K=pickle.load(open(W+"kids.pkl","rb")); Z=pickle.load(open(W+"word_surprise_en.pkl","rb"))["surprise"]; rows=[]
    with ProcessPoolExecutor(6) as ex:
        E=np.array(list(ex.map(early,zip(K.s,Z),chunksize=40))); f=E[:,-1]; print("largest difference from the saved measures",[float(np.abs(x-F[c]).max().round(6)) for x,c in ((-f[:,0],"mluw"),(-f[:,1],"mattr50"),(f[:,2],"surprise"))])
        L={}
        for l in m.LABS: o=((F.lab==l)&(F.y>=0)).to_numpy(); G=F[o]; L[l]=(E[o],G[SIX].to_numpy(float)*SIGN,G.age.to_numpy(float),G.y.to_numpy(),G.g.to_numpy())
        A={(l,b):[ex.submit(partA,(L[l][0],*L[l][2:],s,75,b)) for s in range(4)] for l in m.LABS for b in (False,True)}
        S={(l,b):[ex.submit(partB,(*L[l][1:4],s,150,b)) for s in range(4)] for l in m.LABS for b in (False,True)}
        C={(l,b):[ex.submit(partC,(L[l][1][:,:3],*L[l][2:],s,250,b)) for s in range(4)] for l in m.LABS[1:] for b in (False,True)}
        A,S,C=({k:[x.result() for x in q] for k,q in T.items()} for T in (A,S,C))
    def put(part,l,a,b): rows.extend(dict(part=part,place=m.NAME.get(l,l),what=w,value=a[w].mean(),lo=b[w].quantile(.025),hi=b[w].quantile(.975)) for w in a.columns)
    for l in m.LABS: put("A",l,pd.concat(A[l,False]),pd.concat(A[l,True]))
    for l in m.LABS[1:]: put("C",l,pd.concat(C[l,False]),pd.concat(C[l,True]))
    P={l:np.concatenate(S[l,False]).mean(0) for l in m.LABS}; Q={l:np.concatenate(S[l,True]) for l in m.LABS}; gains=[]; name=lambda k:" + ".join(SIX[j] for j in MIX[k]); picks=[]
    for l in m.LABS:
        two=[x for x in m.LABS if x!=l]; k=int(np.argmax(sum(P[x] for x in two))); picks.append(k); d=Q[l][:,k]-Q[l][:,OLD]; gains.append(d); bk=np.argmax(sum(Q[x] for x in two),1)
        for w,x,lo,hi in ((f"pick: {name(k)}",P[l][k],*np.quantile(Q[l][:,k],[.025,.975])),("length and variety",P[l][OLD],*np.quantile(Q[l][:,OLD],[.025,.975])),("version 2",P[l][V2],*np.quantile(Q[l][:,V2],[.025,.975])),("gain of pick",P[l][k]-P[l][OLD],*np.quantile(d,[.025,.975])),("pick has word surprise, share of redraws",np.mean([2 in MIX[z] for z in bk]),None,None),("version 2 place among 63 on the two groups",1+(sum(P[x] for x in two)>sum(P[x][V2] for x in two)).sum(),None,None)): rows.append(dict(part="B",place=m.NAME[l],what=w,value=x,lo=lo,hi=hi))
    g=np.mean([P[l][k]-P[l][OLD] for l,k in zip(m.LABS,picks)]); lo,hi=np.quantile(np.mean(gains,0),[.025,.975]); rows.append(dict(part="B",place="average",what="gain of pick",value=g,lo=lo,hi=hi))
    T=pd.DataFrame(rows); T.to_csv(os.path.join(m.ROOT,"results/round4.csv"),index=False); pd.set_option("display.width",250)
    for part in "ACB": X=T[T.part==part]; print("\n",part); print("\n".join(f"{r.place:16s} {r.what:52s} {r.value:.3f}"+("" if pd.isna(r.lo) else f" [{r.lo:.3f}, {r.hi:.3f}]") for r in X.itertuples()) if part=="B" else X.assign(t=[f"{r.value:.3f} [{r.lo:.3f}, {r.hi:.3f}]" for r in X.itertuples()]).pivot(index="what",columns="place",values="t").to_string())
    h=lambda p,l,w:T[(T.part==p)&(T.place==m.NAME.get(l,l))&(T.what==w)].value.iloc[0]
    print("\nA keep:",all(h("A",l,"saved")>=.3 and h("A",l,"caught_change")>=-.03 and h("A",l,"flagged_change")<=.03 and h("A",l,"agree_gain")>0 for l in m.LABS))
    print("B keep:",all(2 in MIX[k] for k in picks) and g>=.03 and lo>0)
    print("C keep:",all(h("C",l,"sorting gap")>=-.05 and h("C",l,"own line flagged gap")<=.05 and h("C",l,"own line caught gap")>=-.10 for l in m.LABS[1:]))
