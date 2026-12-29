#!/usr/bin/env python3
# FirstWords - round 3 (code by Claude). PRACTICE on children used before: not in the tally. Totals only; no child's words are printed.
# Idea: when the tool flags a child, it also lists the 5 most surprising words, so a specialist knows where to look first.
# Round 2 already showed a mistake marked by an expert is in that list for 66% (Canada) and 42% (first US lab) of children who have one.
# Question here: is the language model needed, or would the child's 5 RAREST words do as well? Rarity = how few of that lab's typical
# children's words are this word, the child itself left out, ties in random order (average of 200 orders). Rules written before running:
# LOOK HERE IS KEPT if, in both labs, the surprise list holds a marked mistake for at least 10 points more children than the rarity list,
#           with the 95% range of the difference above 0. If not, it does not go on the board.
# Reported without a rule: only children with a language problem, the share of the 5 words that are marked, lists of 3 and 10, and chance.
#   FIRSTWORDS_WORK=data/private_work .venv/bin/python src/ext_look_here.py
import os,pickle,collections
import numpy as np,pandas as pd
W=os.environ["FIRSTWORDS_WORK"].rstrip("/")+"/"; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); r=np.random.default_rng(3)
D=pickle.load(open(W+"kids.pkl","rb")).reset_index(drop=True); Z=pickle.load(open(W+"loop4.pkl","rb"))["sent"]; S=pickle.load(open(W+"word_surprise_en.pkl","rb"))["surprise"]
ci=lambda x: [np.mean(x),*np.quantile([np.mean(r.choice(x,len(x))) for _ in range(4000)],[.025,.975])]; R=[]; keep=[]
for l,name in (("canada","Canada"),("usa1","first US lab")):
    ids=[i for i in Z if D.lab[i]==l]; words={i:[z[0] for q in Z[i] for z in q] for i in ids}; total=collections.Counter(w for i in ids if D.y[i]==0 for w in words[i]); rows=[]
    for i in ids:
        k=np.array([z[2] for q in Z[i] for z in q]); s=S[i]; assert len(k)==len(s)
        if not k.any(): continue
        own=collections.Counter(words[i]) if D.y[i]==0 else {}; c=np.array([total[w]-(own[w] if own else 0) for w in words[i]]); d=dict(y=D.y[i])
        for n in (3,5,10):
            top=np.argsort(-s)[:n]; d["surprise",n,"hit"]=k[top].any(); d["surprise",n,"share"]=k[top].mean(); a=[k[np.lexsort((r.random(len(c)),c))[:n]] for _ in range(200)]; d["rarity",n,"hit"]=np.mean([x.any() for x in a]); d["rarity",n,"share"]=np.mean([x.mean() for x in a])
            d["chance",n,"hit"]=1-np.prod([(len(k)-k.sum()-j)/(len(k)-j) for j in range(n)]); d["chance",n,"share"]=k.mean()
        rows.append(d)
    n_all={g:sum(D.y[i]==g for i in ids) for g in (0,1)}
    for who,f in (("all with a marked mistake",lambda d:True),("with a language problem",lambda d:d["y"]==1),("typical",lambda d:d["y"]==0)):
        X=[d for d in rows if f(d)]
        for n in (3,5,10):
            for what in ("hit","share"):
                for m in ("surprise","rarity","chance"): z=ci(np.array([d[m,n,what] for d in X],float)); R.append(dict(place=name,who=who,children=len(X),words=n,what=what,method=m,value=z[0],lo=z[1],hi=z[2]))
                z=ci(np.array([d["surprise",n,what]-d["rarity",n,what] for d in X],float)); R.append(dict(place=name,who=who,children=len(X),words=n,what=what,method="surprise minus rarity",value=z[0],lo=z[1],hi=z[2]))
                if (who,n,what)==("all with a marked mistake",5,"hit"): keep.append(z[0]>=.10 and z[1]>0)
    print(name,"children with a mark, by group (0 typical, 1 problem):",{g:f"{sum(d['y']==g for d in rows)} of {n_all[g]}" for g in (0,1)})
print("LOOK HERE KEPT:",all(keep),keep); T=pd.DataFrame(R); T.round(4).to_csv(os.path.join(ROOT,"results/look_here.csv"),index=False); q=T[(T.words==5)]; print(q.round(3).to_string(index=False)); print(T[(T.words!=5)&(T.what=="hit")&(T.who=="all with a marked mistake")].round(3).to_string(index=False))
