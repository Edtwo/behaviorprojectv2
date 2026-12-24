#!/usr/bin/env python3
# FirstWords - figures for the board after the improved version (code written by Claude, 2026-12-23).
# Reads only totals: results/simple_version.csv (ext_simple_version.py), detector_board.csv, detector_followups.csv, enni_audio.csv.
#   .venv/bin/python src/poster_figures_v2.py   -> results/poster/fig47 to fig52
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,poster_figures_board48 as b
plt,B,K,RED,canvas,save,words=b.plt,b.BLUE,b.DARK,b.RED,b.canvas,b.save,b.words; G,D="#8A8A8A","#595959"; DASH=(0,(4,3))
T=pd.read_csv("results/simple_version.csv"); g=lambda p,w: T[(T.place==p)&(T.what==w)].iloc[0]; PL=["new US children","first US lab","Canada"]
d=pd.read_csv("results/detector_board.csv"); N=d[(d.place=="USA, new children")&(d.what=="AUC")].iloc[0]; a=pd.read_csv("results/enni_audio.csv"); a=a[(a.version=="D fully automatic")&(a.screen=="AS IS")].iloc[0]
# 47 version 1: tests with a pass mark set first, run once
fig,ax=canvas(2188,520); fig.subplots_adjust(left=.02,right=.995,top=.98,bottom=.2)
for y,(n,s,v,lo,hi,r) in zip((2,1,0),(("Canada, recordings","290 children, same lab it learned from",a.auc,a.lo,a.hi,"PASSED"),("USA, new children","403 children, never used before",N.value,N.lo,N.hi,"MISSED"),("Netherlands, in Dutch","120 children",.724,.629,.812,"MISSED"))):
    ax.plot([lo,hi],[y,y],color=B,lw=8,solid_capstyle="butt"); ax.plot(v,y,"o",ms=27,color=B); ax.text(.945,y,f"{v:.2f}",va="center",fontsize=46,fontweight="bold",color=B); ax.text(1.02,y,r,va="center",fontsize=36,fontweight="bold",color=K if r=="PASSED" else RED)
    ax.text(.17,y+.17,n,va="center",fontsize=37,fontweight="bold"); ax.text(.17,y-.24,s,va="center",fontsize=29)
ax.axvline(.75,ymin=.02,color=K,lw=3,ls=DASH); ax.plot([.5,.5],[-.5,2.5],color=K,lw=2.5); ax.set_xlim(.17,1.12); ax.set_ylim(-.5,2.55); ax.set_yticks([]); ax.set_xticks([.5,.75]); ax.set_xticklabels(["0.50\ncoin flip","0.75\npass mark"],fontsize=31); fig.text(.99,.06,"Sorting score (AUC), 95% ranges",ha="right",fontsize=28); save(fig,"fig47_version1_tests.png")
# 48 version 2: with and without word surprise, 60 local children
fig=plt.figure(figsize=(2188/b.PX,640/b.PX))
for j,(w,t,lim) in enumerate((("score","Sorting score (AUC)",(.66,.97)),("caught","Problem caught",(0,1.12)))):
    ax=fig.add_axes([.235+j*.41,.03,.35,.76]); ax.set_yticks([]); ax.set_xticks([]); ax.set_xlim(*lim); ax.set_ylim(-.5,2.55); f=(lambda v:f"{v:.2f}") if j==0 else (lambda v:f"{v:.0%}")
    for i,p in enumerate(PL):
        y=2-i; o,n=g(p,f"old {w}"),g(p,f"new {w}")
        if j==0:
            ax.plot([n.lo,n.hi],[y-.27,y-.27],color=B,lw=4); ax.annotate("",(n.value-.004,y),(o.value+.004,y),arrowprops=dict(arrowstyle="-|>,head_width=.45,head_length=.6",lw=7,color=B,shrinkA=13,shrinkB=15)); ax.plot(o.value,y,"o",ms=25,mfc="white",mec=G,mew=6); ax.plot(n.value,y,"o",ms=31,color=B)
            ax.text(o.value-.018,y,f(o.value),ha="right",va="center",fontsize=38,color=D,fontweight="bold"); ax.text(n.value+.018,y,f(n.value),va="center",fontsize=48,color=B,fontweight="bold")
        else:
            for v,dy,c in ((o,.2,"#A6A6A6"),(n,-.2,B)): ax.barh(y+dy,v.value,height=.37,color=c); ax.plot([v.lo,v.hi],[y+dy]*2,color=K,lw=2.5); ax.text(v.hi+.02,y+dy,f(v.value),va="center",fontsize=38,fontweight="bold")
        if j==0: ax.text(-.02,y+.14,{"new US children":"USA, new children","first US lab":"USA, first lab","Canada":"Canada"}[p],transform=ax.get_yaxis_transform(),ha="right",va="center",fontsize=37,fontweight="bold"); ax.text(-.02,y-.23,f"{int(g(p,'n problem').value)} with a problem, {int(g(p,'n typical').value)} typical",transform=ax.get_yaxis_transform(),ha="right",va="center",fontsize=27)
    if j==1: ax.axvline(0,color=K,lw=2.5)
    fig.text(.235+j*.41,.845,t,fontsize=34,fontweight="bold",va="center")
words(fig,.945,((.235,"\u25CF  Length and variety only",G),(.56,"\u25CF  With word surprise",B)),36); save(fig,"fig48_version2.png")
# 49 word surprise on a made-up sentence; bars are the real model's scores (Qwen2.5-1.5B) for "the boy was sad and then he runned to his mom"
V=[("then",5.3),("he",1.0),("runned",10.1),("to",2.2),("his",1.2),("mom",2.8)]; RAN=4.2
fig=plt.figure(figsize=(1040/b.PX,540/b.PX)); ax=fig.add_axes([0,.01,1,.98]); ax.axis("off"); ax.set_xlim(0,1040); ax.set_ylim(-3.6,13.2); x=8
for w,h in V:
    W=dict(runned=232).get(w,150 if w in("then","mom") else 118); c=RED if w=="runned" else B; ax.bar(x+W/2,h,width=W-6,color=c); ax.text(x+W/2,h+.25,f"{h:.1f}",ha="center",va="bottom",fontsize=33,fontweight="bold",color=c); ax.text(x+W/2,-.25,w,ha="center",va="top",fontsize=38,fontweight="bold",color=c if w=="runned" else K)
    if w=="runned": ax.plot([x+3,x+W-3],[RAN,RAN],color="white",lw=5,ls=DASH); ax.text(x+W/2,RAN-.3,"\u201cran\u201d would\nscore 4.2",ha="center",va="top",fontsize=27,color="white",fontweight="bold",linespacing=1.05); 
    x+=W+12
ax.plot([0,1040],[0,0],color=K,lw=2.5); ax.text(0,-2.75,"Higher bar = the computer expected that word less.",fontsize=32,va="center")
save(fig,"fig49_word_surprise.png")
# 50 flag line: borrowed from Canada against local, version 1
fig=plt.figure(figsize=(1430/b.PX,430/b.PX)); q=lambda p,w: d[(d.place==p)&(d.what==w)].iloc[0]; fr=pd.read_csv("results/fresh_us.csv").set_index("what").value
for j,(w,t) in enumerate((("flagged","Typical, flagged"),("caught","Problem, caught"))):
    ax=fig.add_axes([.235+j*.39,.02,.37,.66]); ax.set_yticks([]); ax.set_xticks([]); ax.set_xlim(0,1.3); ax.set_ylim(-.5,1.5); ax.axvline(0,color=K,lw=2.5)
    for i,(p,n) in enumerate((("USA, new children","USA, new"),("USA, first lab","USA, first lab"))):
        for l,dy,c in (("borrowed",.2,"#A6A6A6"),("reset",-.2,B)):
            v=q(p,f"{w}, {l} line"); val=fr[f"reset line, {w}"] if l=="reset" and p=="USA, new children" else v.value; y=1-i+dy; ax.barh(y,val,height=.37,color=c); ax.plot([v.lo,v.hi],[y,y],color=K,lw=2.5); ax.text(max(v.hi+.03,.27) if j==0 else v.hi+.03,y,f"{val:.0%}",va="center",fontsize=36,fontweight="bold")
        if j==0: ax.text(-.04,1-i,n,va="center",ha="right",fontsize=33,fontweight="bold")
    if j==0: ax.plot([.2,.2],[-.45,1.45],color=K,lw=3,ls=DASH); ax.text(.72,1.2,"aim: 20%",fontsize=30,va="center")
    fig.text(.235+j*.39,.765,t,fontsize=32,fontweight="bold",va="center")
words(fig,.92,((.235,"\u25A0  Line from Canada",G),(.54,"\u25A0  Set on 60 local children",B)),33); save(fig,"fig50_flag_line_local.png")
# 45b how many local children
z=pd.read_csv("results/detector_followups.csv"); z=z[(z.part=="steady")&(z.how=="plain")&(z.place=="USA, new children")&z.k.isin([10,20,40,60,100,150])]; fig=plt.figure(figsize=(730/b.PX,430/b.PX)); ax=fig.add_axes([.02,.25,.97,.56])
for x,r in enumerate(z.itertuples()): c=B if r.k==60 else "#A6A6A6"; ax.bar(x,r.hi-r.lo,bottom=r.lo,width=.62,color=c); ax.text(x,r.hi+.015,f"{r.hi:.0%}",ha="center",fontsize=26,fontweight="bold"); ax.text(x,r.lo-.015,f"{r.lo:.0%}",ha="center",va="top",fontsize=26,fontweight="bold")
ax.axhline(.2,color=K,lw=3,ls=DASH); ax.set_xticks(range(len(z))); ax.set_xticklabels([int(k) for k in z.k],fontsize=29); ax.set_xlabel("Local typical children used",fontsize=29); ax.set_ylim(-.03,.55); ax.set_yticks([]); ax.set_xlim(-.5,6.35); ax.text(5.5,.235,"aim\n20%",fontsize=25,va="bottom",linespacing=.95); fig.text(.02,.92,"New US, typical flagged (9 in 10 tries)",fontsize=26,fontweight="bold",va="center"); save(fig,"fig51_how_many_local.png")
# 42b of 100 US children, version 2 (353 typical and 164 in between count as others)
hit=round(7*g("new US children","new caught").value); false=round(93*(353*g("new US children","new flagged").value+164*g("new US children","new between").value)/517); print("of 100: caught",hit,"missed",7-hit,"others flagged",false)
fig=plt.figure(figsize=(1040/b.PX,690/b.PX)); ax=fig.add_axes([0,0,1,1]); ax.axis("off"); ax.set_xlim(0,1040); ax.set_ylim(690,0); col=dict(hit=(RED,RED),miss=("white",RED),false=(D,D),ok=("#D9D9D9","#D9D9D9"))
for i,k in enumerate(["hit"]*hit+["miss"]*(7-hit)+["false"]*false+["ok"]*(93-false)): cx,cy=30+(i%10)*54,34+(i//10)*68; ax.add_patch(plt.Circle((cx,cy-12),10,fc=col[k][0],ec=col[k][1],lw=4)); ax.add_patch(b.FancyBboxPatch((cx-12,cy+5),24,25,boxstyle="round,pad=0,rounding_size=9",fc=col[k][0],ec=col[k][1],lw=4))
for y,n,t,c in ((50,hit,"problem, flagged",RED),(215,7-hit,"problem, missed",RED),(380,false,"others, flagged",D),(545,93-false,"others, not flagged",G)): ax.text(590,y,n,fontsize=62,fontweight="bold",color=c,va="center"); ax.text(590,y+62,t,fontsize=33,va="center")
save(fig,"fig52_flag_100_v2.png")
# 43b typical children flagged by group, without and with word surprise
fig,ax=canvas(1040,560); fig.subplots_adjust(left=.225,right=.99,top=1,bottom=0); ax.axis("off"); ax.set_xlim(0,.78); ax.set_ylim(-.55,6.55)
for y,p,w in ((4.75,"first US lab","Black"),(3.7,"first US lab","white"),(1.4,"new US children","Black"),(.35,"new US children","white")):
    for v,dy,c in ((g(p,f"old flagged {w}"),.22,"#BDBDBD"),(g(p,f"new flagged {w}"),-.22,B)): ax.barh(y+dy,v.value,height=.42,color=c); ax.plot([v.lo,v.hi],[y+dy]*2,color=K,lw=2.2); ax.text(v.hi+.012,y+dy,f"{v.value:.0%}",va="center",fontsize=30,fontweight="bold")
    ax.text(-.012,y,f"{w.capitalize()} ({int(g(p,'n typical '+w).value)})",ha="right",va="center",fontsize=30)
for y,t in ((5.55,"First US lab"),(2.2,"New US children")): ax.text(0,y,t,fontsize=31,fontweight="bold",va="center")
words(fig,.955,((.225,"\u25A0 Without",G),(.5,"\u25A0 With word surprise",B)),30); save(fig,"fig53_fairness_v2.png")
