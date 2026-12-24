#!/usr/bin/env python3
# FirstWords - board panel 7, both charts (code by Claude, 2026-12-24).
# fig55: version 2 on the 290 recordings and the checks that tried to explain it away. Dots = score, lines = 95% range. All numbers read from results/.
# fig56: "am I sure yet?", small version of fig54. The gray band is real (results/stop_band.csv), the two child lines are made up.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/poster_figure_break.py
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,poster_figures_v2 as f
K,B,R,G=f.K,f.B,f.RED,"#6E6E6E"
S=pd.read_csv("results/surprise_audio.csv"); C=pd.read_csv("results/surprise_audio_check.csv",index_col=0); M=pd.read_csv("results/round8.csv",index_col=0)
def s(src,ms): r=S[(S.source==src)&(S.measures==ms)&(S.what=="score")].iloc[0]; return r.value,r.lo,r.hi
c=lambda T,k:tuple(T.loc[k,["value","lo","hi"]])
rows=[("Version 2, as tested",s("recording","version 2"),B),("Without word surprise",s("recording","length and variety"),G),("Mishearing alone",c(C,"heard badly alone"),R),("Typed by people instead",s("typed","version 2"),B),("Only words heard right",c(C,"right words only, version 2"),B),("Matched for mishearing",c(M,"version 2, matched"),B)]
fig,ax=f.canvas(1090,345); fig.subplots_adjust(left=.44,right=.9,top=.995,bottom=.12)
for i,(n,(v,lo,hi),q) in enumerate(rows):
    y=-i; ax.plot([lo,hi],[y,y],color=K,lw=3); ax.plot(v,y,"o",ms=21,color=q); ax.text(.606,y,n,ha="right",va="center",fontsize=33,color=q if q!=G else K,fontweight="bold" if i in (0,2) else "normal"); ax.text(.985,y,f"{v:.2f}",ha="left",va="center",fontsize=36,fontweight="bold",color=q)
ax.plot([.8,.8],[-5.5,.5],color=K,lw=3,ls=f.DASH,zorder=0); ax.text(.8,-5.62,"pass mark 0.80",ha="center",va="top",fontsize=28); ax.set_xlim(.6,.985); ax.set_ylim(-5.55,.5); ax.axis("off"); f.save(fig,"fig55_break.png")
T=pd.read_csv("results/stop_band.csv"); x,w=T.words.to_numpy(),T.band.to_numpy(); fig,ax=f.canvas(640,345); fig.subplots_adjust(left=.01,right=.99,top=.995,bottom=.25)
ax.fill_between(x,-w,w,color="#D5D5D5",lw=0); ax.axhline(0,color=K,lw=3,ls=f.DASH); c1=np.array([-.8,-1.45]); c2=np.array([.45,.2,.38,.55,.52,.72]); k=int(np.argmax(c2>w[:6]))
for q,n,col in ((c1,1,B),(c2,k,R)): ax.plot(x[:n+1],q[:n+1],color=col,lw=6); ax.plot(x[n],q[n],"o",ms=20,color=col)
ax.text(x[1]+15,-1.5,"Clear: stops at 100",color=B,fontsize=30,fontweight="bold",va="center"); ax.text(105,1.3,f"Close call: stops at {x[k]}",color=R,fontsize=30,fontweight="bold",va="center")
ax.text(404,.05,"flag line",ha="right",fontsize=27,va="bottom"); ax.text(140,-.08,"gray: not sure yet",ha="left",va="top",fontsize=27); ax.set_xlim(34,418); ax.set_ylim(-1.95,1.7); ax.set_yticks([]); ax.set_xticks([50,100,200,300,400]); ax.tick_params(labelsize=27); ax.set_xlabel("Words heard (made-up children)",fontsize=27,labelpad=2)
for z in ("top","left","right"): ax.spines[z].set_visible(False)
f.save(fig,"fig56_stop_small.png")
