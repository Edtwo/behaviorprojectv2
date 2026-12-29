#!/usr/bin/env python3
# FirstWords - what happens if the flag line is moved so fewer children are missed?   (code by Claude, 2026-12-24)
# Why: a speech-language pathologist we emailed said missing a child worries them more than flagging a child who is fine (one person's advice, not data).
# PRACTICE: children used before, no pass mark, not in the tally. It describes a choice; the locked test (docs/PLAN_VERSION2_NEW_CHILDREN.md) keeps 1 in 5.
# Version 2, 60 typical local children for setup (never scored in that round), 500 rounds; ranges redraw the children 1,000 times. Totals only.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_flag_line.py   -> results/flag_line.csv
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd,ext_simple_version as v
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHARE=(.1,.2,.25,.3,.35,.4,.5); LAB=dict(canada="Canada",usa1="USA, first group",usa2="USA, second group")
def part(job):
    X,a,y,g,seed,B,boot=job; r=np.random.default_rng(seed); out=[]
    for _ in range(B):
        t=r.permutation(np.flatnonzero(y==0)); i=t[:60]; sets=dict(caught=np.flatnonzero(y==1),flagged=t[60:],between=np.flatnonzero(y==-1)); s=v.one(X,a,i)[0]; o={}
        if boot: sets={k:(r.choice(w,len(w)) if len(w) else w) for k,w in sets.items()}
        for q in SHARE:
            f=s>np.quantile(s[i],1-q)
            for k,w in sets.items(): o[q,k]=f[w].mean() if len(w) else np.nan
            for n in ("Black","white"): w=sets["flagged"]; w=w[g[w]==n]; o[q,"flagged "+n]=f[w].mean() if len(w)>5 else np.nan
        out.append(o)
    return pd.DataFrame(out)
if __name__=="__main__":
    F=v.data(); rows=[]; S=np.array([-1,-1,1])
    with ProcessPoolExecutor(4) as ex:
        for lab in LAB:
            d=F[F.lab==lab]; arg=(d[["mluw","mattr50","surprise"]].to_numpy(float)*S,d.age.to_numpy(float),d.y.to_numpy(),d.g.to_numpy()); A=pd.concat(ex.map(part,[(*arg,s,125,False) for s in range(4)])); Q=pd.concat(ex.map(part,[(*arg,s+9,250,True) for s in range(4)])); n=(d.y==0).sum(),(d.y==-1).sum()
            for c in A: rows.append(dict(place=LAB[lab],line=c[0],what=c[1],value=A[c].mean(),lo=Q[c].quantile(.025),hi=Q[c].quantile(.975)))
    T=pd.DataFrame(rows); T.round(4).to_csv(os.path.join(ROOT,"results/flag_line.csv"),index=False); T["s"]=[f"{100*a:.0f} [{100*b:.0f}, {100*c:.0f}]" if a==a else "" for a,b,c in zip(T.value,T.lo,T.hi)]; print(T.pivot_table(index=["place","line"],columns="what",values="s",aggfunc="first").to_string())
    u=T[T.place=="USA, second group"].pivot_table(index="line",columns="what",values="value"); print("\nof 100 US children, 7 with a problem:"); [print(f"  line {q:.0%}: catches {7*r['caught']:.1f} of 7, flags {93*(353*r['flagged']+164*r['between'])/517:.0f} others") for q,r in u.iterrows()]
