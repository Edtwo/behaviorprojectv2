#!/usr/bin/env python3
# FirstWords - three charts for the cleaner board draft (code written by Claude, AI, 2026-12-24). Reads only totals already saved in results/.
#   .venv/bin/python src/poster_figures_clean.py   -> results/poster/fig60_controls.png, fig61_recordings.png, fig62_local_line.png
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pandas as pd,matplotlib.pyplot as plt,poster_figures_board48 as b
S,G,L=(pd.read_csv(f"results/{n}.csv") for n in ("simple_version","loop_grammar_rarity","loop_language_model")); PL=(("new US children","USA, second group"),("first US lab","USA, first group"),("Canada","Canada"))
s=lambda p,w:S[(S.place==p)&(S.what==w)].iloc[0]; o=lambda T,p,v:T[(T.place==p)&(T.version==v)&(T.what=="score")].iloc[0]
ROWS=(("Sentence length alone",lambda p:s(p,"length score"),"#A6A6A6"),("Length and word variety",lambda p:s(p,"old score"),"#A6A6A6"),("   + rare words",lambda p:o(G,p,"rarity instead"),"#A6A6A6"),("   + shuffled words",lambda p:o(L,p,"shuffled"),"#A6A6A6"),("   + word surprise",lambda p:s(p,"new score"),b.BLUE))
# 60 the main chart: what happens when word surprise is added, and when it is swapped for something simpler
fig=plt.figure(figsize=(2188/b.PX,830/b.PX))
for j,(p,n) in enumerate(PL):
    ax=fig.add_axes([.272+j*.243,.085,.236,.70]); ax.set_xlim(.5,1.07); ax.set_ylim(-.5,4.5); ax.set_yticks([]); ax.set_xticks([]); ax.axvline(.5,color=b.DARK,lw=2.5)
    for i,(t,f,c) in enumerate(ROWS):
        v=f(p); y=4-i; k=c==b.BLUE; ax.barh(y,v.value-.5,left=.5,height=.74,color=c); ax.plot([v.lo,v.hi],[y,y],color=b.DARK,lw=2.4); ax.text(v.hi+.012,y,f"{v.value:.2f}",va="center",fontsize=46 if k else 36,fontweight="bold",color=c if k else b.DARK)
        if j==0: fig.text(.262,.085+.70*(y+.5)/5,t.strip(),ha="right",va="center",fontsize=37,fontweight="bold",color=b.BLUE if k else b.DARK)
    fig.text(.272+j*.243,.895,n,fontsize=40,fontweight="bold",va="center"); fig.text(.272+j*.243,.825,f"{int(s(p,'n problem').value)} with a problem, {int(s(p,'n typical').value)} typical",fontsize=27,va="center")
fig.text(.272,.035,"Bars start at 0.50, a coin flip. Black lines: 95% ranges.",fontsize=28,va="center"); b.save(fig,"fig60_controls.png")
# 61 the recordings: version 2 with and without word surprise, and sentence length alone
A=pd.read_csv("results/surprise_audio.csv"); a=lambda m:A[(A.source=="recording")&(A.measures==m)&(A.what=="score")].iloc[0]
fig=plt.figure(figsize=(1180/b.PX,420/b.PX)); ax=fig.add_axes([.405,.14,.59,.85]); ax.set_xlim(.5,1.08); ax.set_ylim(-.5,2.5); ax.set_yticks([]); ax.set_xticks([]); ax.axvline(.5,color=b.DARK,lw=2.5)
for y,(m,n) in zip((2,1,0),(("version 2","With word surprise"),("length only","Sentence length alone"),("length and variety","Length and variety"))):
    v=a(m); c=b.BLUE if y==2 else "#A6A6A6"; ax.barh(y,v.value-.5,left=.5,height=.7,color=c); ax.plot([v.lo,v.hi],[y,y],color=b.DARK,lw=2.4); ax.text(v.hi+.012,y,f"{v.value:.2f}",va="center",fontsize=44 if y==2 else 34,fontweight="bold",color=c if y==2 else b.DARK); fig.text(.395,.14+.85*(y+.5)/3,n,ha="right",va="center",fontsize=31,fontweight="bold",color=c if y==2 else b.DARK)
ax.plot([.8,.8],[-.5,2.5],color="white",lw=4,ls=(0,(3,2))); ax.text(.8,-.62,"pass mark 0.80   (bars start at 0.50)",ha="center",va="top",fontsize=27); b.save(fig,"fig61_recordings.png")
# 62 flag line borrowed from Canada against one set on 60 local children, version 1 (same numbers as fig50, clearer group names)
d=pd.read_csv("results/detector_board.csv"); q=lambda p,w:d[(d.place==p)&(d.what==w)].iloc[0]; fr=pd.read_csv("results/fresh_us.csv").set_index("what").value; fig=plt.figure(figsize=(1430/b.PX,430/b.PX))
for j,(w,n) in enumerate((("flagged","Typical, flagged"),("caught","Problem, caught"))):
    ax=fig.add_axes([.295+j*.365,.02,.345,.66]); ax.set_yticks([]); ax.set_xticks([]); ax.set_xlim(0,1.3); ax.set_ylim(-.5,1.5); ax.axvline(0,color=b.DARK,lw=2.5)
    for i,(p,m) in enumerate((("USA, new children","USA, second group"),("USA, first lab","USA, first group"))):
        for l,dy,c in (("borrowed",.2,"#A6A6A6"),("reset",-.2,b.BLUE)):
            v=q(p,f"{w}, {l} line"); x=fr[f"reset line, {w}"] if l=="reset" and p=="USA, new children" else v.value; y=1-i+dy; ax.barh(y,x,height=.37,color=c); ax.plot([v.lo,v.hi],[y,y],color=b.DARK,lw=2.5); ax.text(max(v.hi+.03,.27) if j==0 else v.hi+.03,y,f"{x:.0%}",va="center",fontsize=36,fontweight="bold")
        if j==0: ax.text(-.04,1-i,m,va="center",ha="right",fontsize=31,fontweight="bold")
    if j==0: ax.plot([.2,.2],[-.45,1.45],color=b.DARK,lw=3,ls=(0,(4,3))); ax.text(.72,1.2,"aim: 20%",fontsize=30,va="center")
    fig.text(.295+j*.365,.765,n,fontsize=32,fontweight="bold",va="center")
b.words(fig,.92,((.295,"\u25A0  Line from Canada","#6E6E6E"),(.59,"\u25A0  Set on 60 local children",b.BLUE)),32); b.save(fig,"fig62_local_line.png")
