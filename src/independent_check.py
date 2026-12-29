"""Independent check: the self-setup screen rebuilt from its written description by a second AI agent (Claude) that had not
seen src/, then compared with the original. Not a new test: same children. See docs/INDEPENDENT_CHECK.md.
  .venv/bin/python src/independent_check.py      (under a minute; prints totals only, never what a child said)"""
import glob, re, os, json, hashlib
import numpy as np
REPO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
FILL={'uh','um','uhm','ehm','eh','hm','mm','mhm','uhu'}
UNINT={'xxx','yyy','www'}
RETR={'[/]','[//]','[///]','[/?]'}
TOK=re.compile(r'\[[^\]]*\]|\+\S*|<|>|[^\s<>\[\]]+')
PUNCT=re.compile(r'[.?!,;:"“”„‡‘↑↓→←⇗↗↘⇘∞≋≈∙⌈⌉⌊⌋∆∇°⁇∬☺♋Ϋ∲§∾↻¿¡~^#/\\*=%$]')

def clean(tok):
    if not tok or tok[0] in '&0+' or tok.startswith('(.'): return None
    t=tok.split('@')[0]
    t=re.sub('↫[^↫]*↫','',t)
    t=t.replace('(','').replace(')','')
    t=PUNCT.sub('',t).lower()
    if not t or t in FILL or t in UNINT: return None
    if re.fullmatch(r'[\d\W_]+',t): return None
    if not re.search(r'[^\W\d_]',t): return None
    return t

def words(text):
    text=re.sub('\x15[^\x15]*\x15','',text)
    stack=[[]]
    for m in TOK.finditer(text):
        t=m.group(0)
        if t=='<': stack.append([])
        elif t=='>':
            if len(stack)>1:
                g=stack.pop(); stack[-1].append(('g',g))
        elif t[0]=='[':
            key=re.sub(r'\s+','',t)
            if key in RETR:
                cur=stack[-1]
                i=len(cur)-1
                while i>=0 and cur[i][0]=='b': i-=1
                if i>=0: del cur[i]
            stack[-1].append(('b',t))
        else: stack[-1].append(('w',t))
    while len(stack)>1:
        g=stack.pop(); stack[-1].extend(g)
    out=[]
    def flat(items):
        for k,v in items:
            if k=='g': flat(v)
            elif k=='w':
                c=clean(v)
                if c: out.append(c)
    flat(stack[0])
    return out

def parse(path):
    """returns header dict and {story_label: [list of sentences(list of words)]}"""
    lines=open(path,encoding='utf8').read().split('\n')
    # join continuation lines
    recs=[]
    for l in lines:
        if l.startswith('\t') and recs: recs[-1]+=' '+l.strip()
        else: recs.append(l)
    hasG=any(r.startswith('@G') for r in recs)
    hdr={'age':None,'sex':None,'group':None,'birth':None}
    stories={}; order=[]; cur=None if hasG else '_all'
    for r in recs:
        if r.startswith('@ID') and '|CHI|' in r:
            p=r.split('\t',1)[1].split('|')
            m=re.match(r'(\d+);(\d*)\.?(\d*)',p[3])
            if m: hdr['age']=int(m.group(1))*12+int(m.group(2) or 0)+int(m.group(3) or 0)/30.4
            hdr['sex']=p[4]; hdr['group']=p[5]
        elif r.startswith('@Birth of CHI'): hdr['birth']=r.split('\t',1)[1].strip()
        elif r.startswith('@G'):
            cur=r.split('\t',1)[1].strip() if '\t' in r else r[3:].strip()
            if cur not in stories: stories[cur]=[]; order.append(cur)
        elif r.startswith('*CHI:') and cur is not None:
            w=words(r[5:])
            stories.setdefault(cur,[])
            if w: stories[cur].append(w)
    return hdr,stories

def counts(sents):
    flat=[w for s in sents for w in s]
    return len(flat),len(sents),len(set(flat[:30]))

def measures(sents):
    flat=[w for s in sents for w in s]
    n=len(flat)
    if n<30 or not sents: return None
    mattr=float(np.mean([len(set(flat[i:i+30]))/30 for i in range(n-29)]))
    return n/len(sents),mattr

def load(corpus):
    rows=[]
    for f in sorted(glob.glob(f'{REPO}/data/childes/{corpus}/**/*.cha',recursive=True)):
        hdr,st=parse(f)
        rel=os.path.relpath(f,f'{REPO}/data/childes')
        rows.append(dict(file=rel,folder_group=rel.split('/')[1],hdr=hdr,stories=st,
                         sha=hashlib.sha1(open(f,'rb').read()).hexdigest()))
    return rows

from scipy.stats import rankdata
from scipy.stats import rankdata

def auc(pos,neg):  # P(pos score lower than neg): lower = more impaired
    r=rankdata(np.concatenate([-pos,-neg])); 
    return (r[:len(pos)].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*len(neg))

def build(corpus,stories,lo,hi):
    rows=load(corpus); X=[];age=[];y=[];files=[]
    for r in rows:
        a=r['hdr']['age']
        if a is None or not (lo*12<=a<hi*12): continue
        v=[]
        for s in stories:
            m=measures(r['stories'].get(s,[]))
            v+= list(m) if m else [np.nan,np.nan]
        if np.all(np.isnan(v)): continue
        X.append(v);age.append(a);y.append(r['folder_group']=='SLI');files.append(r['file'])
    return np.array(X),np.array(age),np.array(y),files

def fit(X,age):
    P=[]
    for j in range(X.shape[1]):
        ok=~np.isnan(X[:,j])
        if ok.sum()<3: P.append((np.nan,np.nan,np.nan)); continue
        b,a=np.polyfit(age[ok],X[ok,j],1); res=X[ok,j]-(a+b*age[ok])
        P.append((a,b,res.std(ddof=2)))
    return np.array(P)
def score(X,age,P):
    Z=(X-(P[:,0]+np.outer(age,P[:,1])))/P[:,2]
    return np.nanmean(Z,axis=1)

def run(X,age,y,ndraw=500,nset=60,pct=20,seed=0,kfold=5):
    rng=np.random.default_rng(seed); td=np.where(~y)[0]; A=[];S=[];F=[]
    for d in range(ndraw):
        setup=rng.choice(td,nset,replace=False)
        folds=np.array_split(rng.permutation(setup),kfold); cf=[]
        for k in range(kfold):
            tr=np.concatenate([folds[i] for i in range(kfold) if i!=k])
            cf.append(score(X[folds[k]],age[folds[k]],fit(X[tr],age[tr])))
        cut=np.nanpercentile(np.concatenate(cf),pct)
        P=fit(X[setup],age[setup])
        rest=np.setdiff1d(np.arange(len(y)),setup)
        sc=score(X[rest],age[rest],P); yy=y[rest]; ok=~np.isnan(sc)
        sc,yy=sc[ok],yy[ok]
        A.append(auc(sc[yy],sc[~yy])); S.append((sc[yy]<cut).mean()); F.append((sc[~yy]<cut).mean())
    return dict(mean_auc=round(float(np.mean(A)),4),pct_impaired_caught=round(100*float(np.mean(S)),1),
                pct_typical_flagged=round(100*float(np.mean(F)),1),
                typical_flagged_range_5_95=[round(100*float(np.percentile(F,5)),1),round(100*float(np.percentile(F,95)),1)])

STORIES={'ENNI set A':('ENNI',['A1','A2','A3'],4),'ENNI set B':('ENNI',['B1','B2','B3'],4),'Gillam (USA)':('Gillam',['Aliens','LateForSchool','McDonalds'],5)}
if __name__=='__main__':
    print('1. SCORES from this rebuild (the project: Canada 0.84, 75%, 21%; USA 0.79, 65%, 23%)')
    for k,(c,st,lo) in STORIES.items():
        X,age,y,_=build(c,st,lo,10); print('  ',k,run(X,age,y,ndraw=200))
    print('2. COUNTS, every story, this reader against src/story_screen.py')
    import sys; sys.path.insert(0,os.path.join(REPO,'src')); import story_screen as ss
    for c in ('ENNI','Gillam'):
        eq=np.zeros(3); n=0
        for f in sorted(glob.glob(os.path.join(REPO,'data','childes',c,'**','*.cha'),recursive=True)):
            _,a=parse(f); b=ss.sentences(open(f,encoding='utf-8',errors='ignore').read())
            for k in a:
                w=ss.flat(b.get(k,[]))
                if not a[k] and not w: continue
                eq+=np.array(counts(a[k]))==np.array([len(w),len(b.get(k,[])),len(set(w[:30]))]); n+=1
        print(f'   {c}: {n} stories. Same words {eq[0]/n:.2%}, same sentences {eq[1]/n:.2%}, same different-words-in-first-30 {eq[2]/n:.2%}')
