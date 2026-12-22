#!/usr/bin/env python3
# FirstWords - does the self-setup story screen tell children with and without language disorder apart?
# (code written by Claude) The tool itself is src/story_screen.py. Plan: docs/PLAN_STORY_SCREEN.md. Totals only.
#   --check             counts, and bug tests on typical Dutch children with invented problems
#   --stage-a           chooses the version on English and Dutch children that were already analysed (development)
#   --unseal-russian    the locked test. Runs once: stops if its results file exists.
import os, sys, re, glob, warnings, subprocess, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.stats import rankdata
import story_screen as ss, stage2_level_estimator as s2, stage3_delay_classifier as s3, ext_operating_point as op
import ext_crosscorpus as cc, ext_fairness_ethnicity as ef

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results"); C = os.path.join(ROOT, "data", "childes")
VERSIONS = {"T2": ("sentence", "variety"), "T3": ("sentence", "variety", "checklist"), "TW": ("sentence", "variety", "total")}
N_SETUP = 60

# ------------------------------------------------------------------ reading children
def read(path): return open(path, encoding="utf-8", errors="ignore").read()
def age_of(t):
    m = re.search(r"\|CHI\|(\d+);(\d*)", t); return int(m[1]) * 12 + int(m[2] or 0) if m else None
def joined(d): return [s for v in d.values() for s in v]
def gillam_story(g):
    g = (g or "").lower(); return "McDonalds" if "mcdon" in g else "Late" if "late" in g else "Aliens" if "alien" in g else None

def english(which):
    out = []
    if which == "ENNI":
        e = s3.load_enni()
        for r in e.itertuples():
            st = {}
            for g, v in ss.sentences(read(os.path.join(C, r.file))).items():
                if g and re.match(r"[AB][123]", g): st.setdefault(g[:2], []).extend(v)
            out.append(dict(id=str(r.child_id), age=float(r.age_months), y=int(r.y), stories=st, stratum=int(r.age_months // 12)))
        return [k for k in out if 48 <= k["age"] < 120]
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["mluw", "mlum", "mattr50", "age_months"])
    for r in g.itertuples():
        st = {}
        for m, v in ss.sentences(read(files[r.file])).items():
            if gillam_story(m): st.setdefault(gillam_story(m), []).extend(v)
        out.append(dict(id=r.file, age=float(r.age_months), y=int(r.group == "SLI"), stories=st, stratum=int(r.age_months // 12), eth=ef.ethnicity(files[r.file])))
    return [k for k in out if 60 <= k["age"] < 120]

def dutch():
    out = []
    for f in sorted(glob.glob(os.path.join(C, "Zwitserlood", "*", "*", "*_T1.cha"))):
        g, coh, b = f.split(os.sep)[-3:]; t = read(f)
        out.append(dict(id=f"{g}/{coh}/{b}", age=float(age_of(t)), y=int(g == "DLD"), stories={"tak": joined(ss.sentences(t))}, stratum=coh))
    return out

def bisli(folder):
    """First visit of every child: cat and fox are the stories (the @G marks inside a file are its six pictures)."""
    files = {}
    for f in sorted(glob.glob(os.path.join(C, "BiSLI", folder, "*.cha"))):
        m = re.match(r"([a-z]+)_([a-z]+)_(\d+)_(\d+)_(cat|fox)", os.path.basename(f)); files.setdefault((m[2], m[4]), []).append((int(m[3]), m[5], f))
    out = []
    for (grp, cid), v in files.items():
        first = min(a for a, _, _ in v); st, ages, typists = {}, [], []
        for a, story, f in v:
            if a != first or story in st: continue
            t = read(f); st[story] = joined(ss.sentences(t)); ages.append(age_of(t))
            m = re.search(r"^@Transcriber:\s*(.+)", t, re.M); typists.append(" ".join(sorted(re.findall(r"\w+", m[1].lower()))) if m else "")
        ages = [a for a in ages if a is not None]
        if ages: out.append(dict(id=f"{grp}/{cid}", age=float(min(ages)), y=int(grp == "sli"), stories=st, typists=typists, stratum=int(min(ages) // 12)))
    return out

def russian():
    k = bisli("Mono-Russian") + bisli("Mono-RussianSLI")
    main = pd.Series([t for x in k if x["y"] for t in x["typists"]]).mode()[0]     # typed both groups; the name is never printed
    for x in k: x["same"] = main in x["typists"]
    pool = [x for x in k if not x["y"] and not x["same"] and 48 <= x["age"] < 120]
    for x in pool: x["stratum"] = min(int(x["age"] // 12), 8)
    clean = [x for x in k if x["same"] and 84 <= x["age"] < 108]
    return k, pool, clean

# ------------------------------------------------------------------ fast scoring: the same sums as story_screen.py, in arrays
class Bank:
    def __init__(self, kids):
        self.kids = kids; self.age = np.array([k["age"] for k in kids]); self.y = np.array([k.get("y", 0) for k in kids]); self.st = {}
        self.id = np.array([k["id"] for k in kids])
        for name in sorted({n for k in kids for n in k["stories"]}):
            ok = np.array([len(ss.flat(k["stories"].get(name, []))) >= ss.MIN_WORDS for k in kids]); K = [ss.keys(k["stories"][name]) if o else set() for k, o in zip(kids, ok)]
            vocab = np.array(sorted(set().union(*K))); pos = {x: i for i, x in enumerate(vocab)}; M = np.zeros((len(kids), len(vocab)), bool)
            for i, s in enumerate(K): M[i, [pos[x] for x in s]] = True
            m = [ss.measure(k["stories"][name], []) if o else None for k, o in zip(kids, ok)]
            self.st[name] = dict(ok=ok, M=M, **{u: np.array([x[u] if x else np.nan for x in m]) for u in ("sentence", "variety", "total")})
        self.scorable = np.any([s["ok"] for s in self.st.values()], axis=0)
    def z(self, setup):
        """z of every child on every count, averaged over stories, for a setup given as row numbers."""
        Z = {u: [] for u in ("sentence", "variety", "checklist", "total")}
        for s in self.st.values():
            i = setup[s["ok"][setup]]
            if len(i) < 10: continue
            top = np.argsort(-s["M"][i].sum(0), kind="stable")[:ss.ITEMS]              # columns are alphabetical, so ties are too
            val = {**{u: s[u] for u in ("sentence", "variety", "total")}, "checklist": np.where(s["ok"], s["M"][:, top].sum(1), np.nan)}
            a = self.age[i]; ac = a - a.mean()
            for u, v in val.items():
                b = (ac * v[i]).sum() / (ac ** 2).sum(); c = v[i].mean() - b * a.mean(); sd = np.sqrt(((v[i] - b * a - c) ** 2).sum() / (len(i) - 2))
                Z[u].append((v - b * self.age - c) / sd if sd > 1e-9 else np.full(len(v), np.nan))
        return {u: np.nanmean(v, axis=0) for u, v in Z.items()}
    def scores(self, setup): z = self.z(setup); return {n: np.nanmean([z[u] for u in use], axis=0) for n, use in VERSIONS.items()}, z

def draw(bank, rng, pool=None, quota=None):
    """Row numbers of 60 typical scorable children, spread evenly over the strata; no two with the same ID."""
    pool = np.array([i for i in (range(len(bank.kids)) if pool is None else pool) if bank.y[i] == 0 and bank.scorable[i]])
    S = np.array([str(bank.kids[i]["stratum"]) for i in pool]); names = sorted(set(S)); q = quota or N_SETUP // len(names); out, seen = [], set()
    for n in names:
        got = 0
        for i in rng.permutation(pool[S == n]):
            if got < q and bank.id[i] not in seen: out.append(i); seen.add(bank.id[i]); got += 1
    return np.array(out)

def auc(y, low):
    """Chance that a child with the disorder scores lower than a typical child."""
    ok = ~np.isnan(low); y, s = np.asarray(y)[ok], -np.asarray(low)[ok]; n1 = y.sum(); n0 = len(y) - n1
    return (rankdata(s)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
def caught(y, low, share=0.20):
    ok = ~np.isnan(low); y, s = np.asarray(y)[ok], np.asarray(low)[ok]; return float((s[y == 1] < np.quantile(s[y == 0], share)).mean())

_P = {}
def present(kids):
    """The present English screen: words per sentence, MATTR-50 and age, trained on every ENNI child. High = concern, so negated."""
    def f(k):
        u = [s for n in sorted(k["stories"]) for s in k["stories"][n]]; w = [x for s in u for x in s]
        return [len(w) / len(u), s2.mattr(w), k["age"]] if u else [np.nan] * 3
    if "m" not in _P: e = english("ENNI"); _P["m"] = op.lr().fit([f(k) for k in e], [k["y"] for k in e])
    X = np.array([f(k) for k in kids], float); out = np.full(len(X), np.nan); ok = ~np.isnan(X).any(1); out[ok] = -_P["m"].decision_function(X[ok]); return out

# ------------------------------------------------------------------ checks that use no Russian test child's words
def check():
    tab = lambda k: dict(sorted(pd.Series([int(x["age"] // 12) for x in k]).value_counts().items()))
    for n, k in (("ENNI", english("ENNI")), ("Gillam", english("Gillam")), ("Dutch visit 1", dutch())):
        b = Bank(k); print(f"{n}: typical {sum(b.y == 0)}, impaired {sum(b.y)}, too little speech {sum(~b.scorable)}")
        if n == "Dutch visit 1": use = np.array([x["stratum"] != "456" for x in k]); print(f"  present English screen on the December children: AUC {auc(b.y[use], present(k)[use]):.3f} (was .724)")
    k, pool, clean = russian()
    print(f"Russian: typical {sum(not x['y'] for x in k)}, SLI {sum(x['y'] for x in k)}; setup pool {len(pool)} {tab(pool)}; clean group typical {sum(not x['y'] for x in clean)}, SLI {sum(x['y'] for x in clean)}, scorable {int(Bank(clean).scorable.sum())}")
    assert not {x["id"] for x in pool} & {x["id"] for x in clean}
    d = bisli("Mono-Dutch"); b = Bank(d); rng = np.random.default_rng(5); print(f"rehearsal, typical Dutch: {len(d)} children, scorable {b.scorable.sum()}")
    i = np.sort(draw(b, rng, quota=10)); place = ss.setup([d[j] for j in i]); fast, _ = b.scores(i)
    slow = np.array([np.nan if (s := ss.score(x, place)[0]) is None else s for x in d]); assert np.allclose(fast["T3"], slow, equal_nan=True); print("  array code and the tool's own code give the same scores")
    def trial(damage=None, where="test", n=200):
        out = []
        for _ in range(n):
            pick = rng.choice(np.where(b.scorable)[0], 40, replace=False); kids = [dict(x) for x in d]; rest = [j for j in range(len(d)) if j not in set(pick)]
            su = draw(b, rng, pool=rest, quota=10); hit = pick if where == "test" else su
            if damage:
                for j in hit: kids[j]["stories"] = {n: damage(v) for n, v in d[j]["stories"].items()}
            B = Bank(kids) if damage else b; s = B.scores(su)[0]["T3"]; te = np.setdiff1d(np.arange(len(d)), su); out.append(auc(np.isin(te, pick), s[te]))
        return np.mean(out)
    lose = lambda st: [t for t in ([w for w in s if rng.random() > .4] for s in st) if t]
    half = lambda st: [t for s in st for t in (s[:len(s) // 2], s[len(s) // 2:]) if t]
    a, p, t = trial(), trial(lose, n=40), trial(half, "setup", n=40)
    print(f"  scrambled labels {a:.3f} (want .47 to .53) | 40% of words removed {p:.3f} (want over .65) | setup typed differently {t:.3f} (want .47 to .53)")
    print("  ALL PASS" if .47 <= a <= .53 and p > .65 and .47 <= t <= .53 else "  A BUG TEST FAILED")

if __name__ == "__main__":
    if "--check" in sys.argv: check()
    else: print(__doc__ or "use --check, --stage-a or --unseal-russian")
