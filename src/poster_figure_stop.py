#!/usr/bin/env python3
# FirstWords - board panel 7: "am I sure yet?" (code by Claude, 2026-12-24). The grey band is real: how far a score usually still moves by the end
# of the story (2 standard deviations), average of 200 sets of 60 typical Canadian children, typed stories. The two child lines are made up.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/poster_figure_stop.py   -> results/stop_band.csv, fig54_stop.png
import os,sys,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,ext_round4 as r4,ext_simple_version as v,poster_figures_v2 as f
CSV=os.path.join(v.m.ROOT,"results/stop_band.csv")
def band():
    F=v.data(); D=pickle.load(open(r4.W+"kids2.pkl","rb")); Z=pickle.load(open(r4.W+"word_surprise_en.pkl","rb"))["surprise"]; o=((F.lab=="canada")&(F.y==0)).to_numpy(); E=np.array([r4.early((s,z)) for s,z,k in zip(D.g,Z,o) if k]); a=F.age[o].to_numpy(float); r=np.random.default_rng(0); out=[]
    for _ in range(200):
        i=r.permutation(len(a))[:60]; d=np.stack([(lambda s:s-np.quantile(s[i],.8))(r4.std(E[:,c,:3],a,i).mean(1)) for c in range(r4.TOP)],1); out.append([2*(d[i,-1]-d[i,c])[E[i,-1,3]>E[i,c,3]].std() for c in range(8)])
    pd.DataFrame(dict(words=np.arange(1,9)*50,band=np.mean(out,0))).round(4).to_csv(CSV,index=False)
if __name__=="__main__":
    if not os.path.exists(CSV): band()
    T=pd.read_csv(CSV); x,w=T.words.to_numpy(),T.band.to_numpy(); print(T.T.round(2).to_string()); K,B,R=f.K,f.B,f.RED
    fig,ax=f.canvas(820,556); fig.subplots_adjust(left=.01,right=.99,top=.87,bottom=.2)
    ax.fill_between(x,-w,w,color="#D5D5D5",lw=0); ax.axhline(0,color=K,lw=3.5,ls=f.DASH)
    c1=np.array([-.8,-1.45]); c2=np.array([.45,.2,.38,.55,.52,.72]); k=int(np.argmax(c2>w[:6])) if (c2>w[:6]).any() else 5
    ax.plot(x[:2],c1,color=B,lw=7); ax.plot(x[1],c1[1],"o",ms=24,color=B); ax.plot(x[:k+1],c2[:k+1],color=R,lw=7); ax.plot(x[k],c2[k],"o",ms=24,color=R)
    ax.text(x[1]+13,c1[1],"Far from the line:\nsure at 100 words, stop",color=B,fontsize=30,fontweight="bold",va="center",linespacing=1.05); ax.text(120,1.38,f"Close call: keeps listening,\nsure at {x[k]} words, flag",color=R,fontsize=30,fontweight="bold",va="center",linespacing=1.05)
    ax.text(398,.06,"flag line",ha="right",fontsize=28,va="bottom"); ax.text(150,-.1,"gray: not sure yet",ha="left",va="top",fontsize=28)
    ax.set_xlim(36,416); ax.set_ylim(-2.05,1.8); ax.set_yticks([]); ax.set_xticks([50,100,200,300,400]); ax.tick_params(labelsize=28); ax.set_xlabel("Words heard so far (both children made up)",fontsize=28)
    for s in ("top","left","right"): ax.spines[s].set_visible(False)
    fig.text(.02,.935,"Every 50 words: am I sure yet?",fontsize=40,fontweight="bold",va="center",color=K); f.save(fig,"fig54_stop.png")
