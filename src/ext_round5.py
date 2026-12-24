#!/usr/bin/env python3
# FirstWords - round 5 (code by Claude, 2026-12-24). PRACTICE, children used before, not in the tally. Totals only, never a child's words.
# Written after seeing round 4 (results/round4.csv) and before running this. Each part gets one try.
#
# A2 LISTEN ONLY AS LONG AS NEEDED, second try. Round 4 stopped at 1 standard deviation and missed too many children. Now Canada alone picks how sure
#    to be: the smallest of 1, 1.5, 2, 2.5, 3 that meets round 4's rule there. It is then used unchanged on both US groups.
#    KEEP if both US groups meet the same rule: 30% fewer words, caught at most 3 points lower, flagged at most 3 points higher, and more
#    agreement with the whole story than one fixed length with the same number of words. One automatic sentence rule is used everywhere,
#    because the new US lab's own sentence marks are not in its story files (round 4 mixed the two).
# D  IS ROUND 4'S PICK A BETTER VERSION? (length + variety + grammar mistakes + surprise of small grammar words). Already seen: it scores about 0.025
#    higher than version 2 on average. KEEP as a candidate only if that gain has a 95% range above 0 AND the Black-white gap in typical children
#    flagged is at most 2 points larger than version 2's in both US groups.
# E  A FAIRER MIX, CHOSEN HONESTLY. Of the 63 mixes, take those that sort at least as well as version 2 in the other two groups, and of those the one
#    with the smallest gap in the other US group. Score it on the US group left out, both ways round. KEEP if the gap is at least 5 points
#    smaller than version 2's and sorting at most 0.01 lower, in both.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_round5.py   -> results/round5.csv
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_richer_model as m,ext_simple_version as v,ext_round4 as r4
SURE=[1,1.5,2,2.5,3]; TOP=r4.TOP; P1=r4.MIX.index((0,1,3,5))
def partA(job):
    M,a,y,g,seed,B,boot,sure=job; r=np.random.default_rng(seed); out=[]; n=M[:,:,3]; full=n[:,-1]; ix=np.arange(len(y))
    for _ in range(B):
        i,p,q=r4.draw(r,y,60,boot); d=np.empty(n.shape)
        for c in range(TOP): s=r4.std(M[:,c,:3],a,i).mean(1); d[:,c]=s-np.quantile(s[i],.8)
        sd=np.full(TOP,np.inf)
        for c in range(TOP-1):
            go=i[full[i]>n[i,c]]
            if len(go)<10: break
            sd[c]=(d[go,-1]-d[go,c]).std()
        w=lambda x:.07*x[p].mean()+.93*x[q].mean(); whole=d[:,-1]>0; mean=np.array([w(n[:,c]) for c in range(TOP)]); same=np.array([w((d[:,c]>0)==whole) for c in range(TOP)])
        for z in sure:
            ok=np.abs(d)>z*sd; ok[:,-1]=True; stop=ok.argmax(1); ans=d[ix,stop]>0; used=n[ix,stop]
            o=dict(sure=z,words=w(used),whole_words=w(full),saved=1-w(used)/w(full),caught=ans[p].mean(),whole_caught=whole[p].mean(),flagged=ans[q].mean(),whole_flagged=whole[q].mean(),agree=w(ans==whole),fixed_agree=np.interp(w(used),mean,same),done_by_100=w(used<=np.maximum(n[:,1],0)))
            o|=dict(caught_change=o["caught"]-o["whole_caught"],flagged_change=o["flagged"]-o["whole_flagged"],agree_gain=o["agree"]-o["fixed_agree"]); out.append(o)
    return pd.DataFrame(out)
def partD(job):   # sorting for all 63 mixes, and typical Black and white children flagged, caught overall
    X,a,y,g,seed,B,boot=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        i,p,q=r4.draw(r,y,60,boot); s=r4.std(X,a,i)@r4.PICK; k=np.quantile(s[i],.8,axis=0); j=np.r_[p,q]; f=s>k; nb,nw=q[g[q]=="Black"],q[g[q]=="white"]; z=np.full(63,np.nan)
        out.append((r4.aucs(y[j],s[j]),f[p].mean(0),f[q].mean(0),f[nb].mean(0) if len(nb) else z,f[nw].mean(0) if len(nw) else z))
    return np.array(out)
if __name__=="__main__":
    F=v.data(); D=pickle.load(open(r4.W+"kids2.pkl","rb")); Z=pickle.load(open(r4.W+"word_surprise_en.pkl","rb"))["surprise"]; rows=[]; L={}; US=m.LABS[1:]
    with ProcessPoolExecutor(6) as ex:
        E=np.array(list(ex.map(r4.early,zip(D.g,Z),chunksize=40)))
        for l in m.LABS: o=((F.lab==l)&(F.y>=0)).to_numpy(); G=F[o]; L[l]=(E[o],G[r4.SIX].to_numpy(float)*r4.SIGN,G.age.to_numpy(float),G.y.to_numpy(),G.g.to_numpy())
        run=lambda fn,l,k,B,b,*x:[ex.submit(fn,(L[l][k],*L[l][2:],s,B,b,*x)) for s in range(4)]
        D1={(l,b):run(partD,l,1,150,b) for l in m.LABS for b in (False,True)}
        c=pd.concat([x.result() for x in run(partA,"canada",0,75,False,SURE)]).groupby("sure").mean(); meets=lambda t:(t.saved>=.3)&(t.caught_change>=-.03)&(t.flagged_change<=.03)&(t.agree_gain>0)
        print("A2, Canada only, picking how sure to be\n"+c[["saved","caught_change","flagged_change","agree_gain","agree"]].round(3).to_string()); ok=meets(c); z=ok.idxmax() if ok.any() else None; print("picked:",z)
        for t in c.reset_index().itertuples(): rows+=[dict(part="A2",place="Canada",what=f"{w}, sure {t.sure}",value=getattr(t,w)) for w in ("saved","caught_change","flagged_change","agree_gain")]
        A={(l,b):run(partA,l,0,75,b,[z]) for l in m.LABS for b in (False,True)} if z else {}
        A,D1=({k:[x.result() for x in q] for k,q in T.items()} for T in (A,D1))
    keep=[]
    for l in m.LABS if A else []:
        a,b=pd.concat(A[l,False]),pd.concat(A[l,True]); rows+=[dict(part="A2",place=m.NAME[l],what=w,value=a[w].mean(),lo=b[w].quantile(.025),hi=b[w].quantile(.975)) for w in a.columns]; keep.append(bool(meets(a.mean())))
    P={l:np.concatenate(D1[l,False]).mean(0) for l in m.LABS}; Q={l:np.concatenate(D1[l,True]) for l in m.LABS}; V=r4.V2; q_=lambda x:np.nanquantile(x,[.025,.975])
    name=lambda k:" + ".join(r4.SIX[j] for j in r4.MIX[k])
    def tell(part,l,k,tag):
        for w,f in (("sorting",lambda T:T[...,0,:]),("caught",lambda T:T[...,1,:]),("flagged",lambda T:T[...,2,:]))+((("flagged Black",lambda T:T[...,3,:]),("flagged white",lambda T:T[...,4,:]),("gap",lambda T:T[...,3,:]-T[...,4,:])) if l in US else ()):
            p,b=f(P[l]),f(Q[l]); rows.append(dict(part=part,place=m.NAME[l],what=f"{tag}: {w}",value=p[k],lo=q_(b[:,k])[0],hi=q_(b[:,k])[1])); rows.append(dict(part=part,place=m.NAME[l],what=f"{tag}: {w}, change from version 2",value=p[k]-p[V],lo=q_(b[:,k]-b[:,V])[0],hi=q_(b[:,k]-b[:,V])[1]))
    for l in m.LABS: tell("D",l,V,"version 2"); tell("D",l,P1,"pick")
    d=np.mean([P[l][0,P1]-P[l][0,V] for l in m.LABS]); lo,hi=q_(np.mean([Q[l][:,0,P1]-Q[l][:,0,V] for l in m.LABS],0)); rows.append(dict(part="D",place="average",what="pick: sorting, change from version 2",value=d,lo=lo,hi=hi)); gap=lambda l,k:P[l][3,k]-P[l][4,k]
    okD=lo>0 and all(gap(l,P1)-gap(l,V)<=.02 for l in US); okE=[]
    for l in US:
        two=[x for x in m.LABS if x!=l]; o=[x for x in US if x!=l][0]; good=[k for k in range(63) if sum(P[x][0,k] for x in two)>=sum(P[x][0,V] for x in two)]; k=min(good,key=lambda k:gap(o,k)); tell("E",l,k,"fairer mix = "+name(k)); okE.append(gap(l,k)-gap(l,V)<=-.05 and P[l][0,k]-P[l][0,V]>=-.01)
    T=pd.DataFrame(rows); T.to_csv(os.path.join(m.ROOT,"results/round5.csv"),index=False)
    print("\n".join(f"{r.part:3s} {r.place:16s} {r.what:78s} {r.value:.3f}"+("" if pd.isna(r.lo) else f" [{r.lo:.3f}, {r.hi:.3f}]") for r in T.itertuples() if ", sure" not in r.what and not (r.what.startswith("version 2") and "change" in r.what)))
    print("\nA2 keep:",bool(keep) and all(keep[1:]),"| each group:",keep,"\nD keep:",bool(okD),"\nE keep:",all(okE),okE)
