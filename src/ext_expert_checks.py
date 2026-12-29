#!/usr/bin/env python3
# FirstWords - checking what the experts told us, on children we already have (code by Claude, 2026-12-29).
# PRACTICE: children used before, no pass mark, not in the tally. Reported whatever it shows.
# Why: two researchers said to measure grammar (one: tense and agreement; one: percent of utterances with no errors), and one said to
# look at each racial group separately because a measure can work differently in each. (Advice, not data. See docs/EXPERT_ADVICE.md.)
#
# FIXED BEFORE THE FIRST RUN
#  Children: first US group (Gillam), typical or with a disorder, ages 5 to 11, all measures present.
#  length, variety: words per sentence and word variety, as in the rest of the project.
#  tense: of verbs whose subject is he, she or it, the share marked for past or third person (verb or its helper), read from the automatic
#         grammar tags and, for the present tense, the -s ending (the tags alone call "he eat" correct; found and fixed before any score was seen). Needs 5 or more such verbs. "He run" counts as unmarked, and that form is also part of African American English.
#  clean: share of complete sentences with no error or missing-word mark. The marks were typed by people who may have known the diagnosis,
#         so this is not something the tool could do alone.
#  Score: distance from what 60 random typical children predict for the child's age, averaged over the measures used. Line: lowest 1 in 5
#         of the 60, who are then left out. 2,000 random groups of 60, children redrawn each time for the 95% range.
#  Reported for all children, and for Black and white children separately: sorting score, caught, flagged.
#   python src/ext_expert_checks.py    -> results/expert_checks.csv, totals only
import os,sys,re,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,pylangacq
from scipy.stats import rankdata
import ext_crosscorpus as cc,ext_fairness_ethnicity as ef
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ERR=re.compile(r"\[\*|(?<![\w&])0[A-Za-z]")
EX=set(); SETS={"length + variety (now)":["mluw","mattr50"],"tense alone":["tense"],"clean sentences alone":["clean"],"length + variety + tense":["mluw","mattr50","tense"],"length + variety + clean sentences":["mluw","mattr50","clean"]}
def marked(t):   # the tagger calls "he eat" third person, so present-tense verbs are judged by their ending, not by the tag
    m=(t.mor or "").split("-"); w=re.sub(r"n['\u2019]?t$","",(t.word or "").lower())
    return True if "Past" in m or w=="hadta" else (w.endswith("s") if "Pres" in m and "Ind" in m else "Fin" in m)
def grammar(f):
    ok=n=good=tot=0
    for u in pylangacq.read_chat(f,strict=False).utterances():
        if u.participant!="CHI": continue
        T=[t for t in u.tokens if t.gra]; by={t.gra.dep:t for t in T}
        for t in T:
            if t.gra.rel!="NSUBJ" or (t.word or "").lower() not in ("he","she","it"): continue
            v=by.get(t.gra.head)
            if v is None: continue
            V=[v]+[a for a in T if a.gra.head==t.gra.head and a.gra.rel in ("AUX","COP")]; V=[a for a in V if a.pos in ("verb","aux")]
            if V: n+=1; k=any(marked(a) for a in V); ok+=k; k or EX.add(t.word+" "+" ".join(a.word for a in V[::-1]))
    raw=re.sub(r"\n\t"," ",open(f,encoding="utf8").read())
    for l in raw.split("\n"):
        if l.startswith("*CHI:") and re.search(r"[A-Za-z]{2}",l[5:]) and not re.search(r"\+(\.\.\.|/)",l): tot+=1; good+=not ERR.search(l)
    return (ok/n if n>=5 else np.nan),(good/tot if tot>=5 else np.nan),n
def load():
    P={os.path.basename(f):f for f in glob.glob(os.path.join(ef.GILLAM,"**","*.cha"),recursive=True)}
    g=cc.extract_corpus(ef.GILLAM); g=g[g.group.isin(["TD","SLI"])].reset_index(drop=True); g["eth"]=g.file.map(lambda b:ef.ethnicity(P[b])); g["y"]=(g.group=="SLI").astype(int)
    g[["tense","clean","n_verbs"]]=[grammar(P[b]) for b in g.file]; g["g"]=g.eth.map({"African American":"Black","European American":"white"}).fillna("other"); return g
def auc(p,q): r=rankdata(np.r_[p,q]); return (r[:len(p)].sum()-len(p)*(len(p)+1)/2)/(len(p)*len(q))
def main():
    G=load(); print("with a label:",len(G),"| missing",G[["mluw","mattr50","tense","clean","age_months"]].isna().sum().to_dict())
    if "count" in sys.argv: print(G[["tense","clean","n_verbs"]].describe().round(3)); print(sorted(EX)[:60]); return
    G=G.dropna(subset=["mluw","mattr50","tense","clean","age_months"]); G=G[G.age_months.between(60,143)].reset_index(drop=True)
    y,a,g=G.y.to_numpy(),G.age_months.to_numpy(float),G.g.to_numpy(); rows=[dict(measure="children",who=w,what=t,value=int(((y==v)&((g==w)|(w=="all"))).sum())) for w in ("all","Black","white") for t,v in (("typical",0),("with a disorder",1))]
    D={False:[],True:[]}; r=np.random.default_rng(0); ty,pr=np.flatnonzero(y==0),np.flatnonzero(y==1)
    for boot in D:
        for _ in range(2000):
            t=r.permutation(ty); i,q=t[:60],t[60:]; p=pr
            if boot: p,q=r.choice(p,len(p)),r.choice(q,len(q))
            d={}
            for n,c in SETS.items():
                M=G[c].to_numpy(float); b=np.linalg.lstsq(np.c_[np.ones(60),a[i]],M[i],rcond=None)[0]; R=-(M-np.c_[np.ones(len(a)),a]@b); s=(R/R[i].std(0)).mean(1); k=np.quantile(s[i],.8)
                for w in ("all","Black","white"):
                    P,Q=(x if w=="all" else x[g[x]==w] for x in (p,q)); d|={(n,w,"score"):auc(s[P],s[Q]),(n,w,"caught"):(s[P]>k).mean(),(n,w,"flagged"):(s[Q]>k).mean()}
                d[n,"Black minus white","flagged"]=d[n,"Black","flagged"]-d[n,"white","flagged"]
            b0="length + variety (now)"
            for n in list(SETS)[3:]:
                for w,z in (("all","score"),("Black minus white","flagged")): d[n,w,z+" change"]=d[n,w,z]-d[b0,w,z]
            D[boot].append(d)
    A,B=pd.DataFrame(D[False]),pd.DataFrame(D[True])
    rows+=[dict(measure=c[0],who=c[1],what=c[2],value=A[c].mean(),lo=B[c].quantile(.025),hi=B[c].quantile(.975)) for c in A.columns]
    T=pd.DataFrame(rows).round(4); T.to_csv(os.path.join(ROOT,"results/expert_checks.csv"),index=False); print(T.to_string())
if __name__=="__main__": main()
