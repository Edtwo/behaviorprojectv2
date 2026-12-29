#!/usr/bin/env python3
# FirstWords - direction D3: does a third automatic measure make the story screen sort better? (code written by Claude, 2026-12-23)
# Adds one of six measures, each learned or normed from the 60 typical setup children only, to the present tool and reports the gain.
# Plan and rule: docs/PLAN_DIRECTIONS.md (D3). Canada (ENNI) and USA (Gillam), both already analysed: development, not proof. Totals only.
#
# THE SIX CANDIDATES, fixed before any score was seen. All come from the words alone. Low z = concern, so the sign is fixed here too.
#   surprise   how unexpected each next word is under a word-pair model built from the setup children.  Children with DLD: HIGHER.
#              Why: unusual word order and missing small words make odd pairs.
#   skeleton   the same, but only the 100 commonest setup words are kept; other words become -ing, -ed, -s or other.  DLD: HIGHER.
#              Why: grammar without the choice of topic words.
#   linking    share of words that link clauses (because, when, that, who, if ...).  DLD: LOWER.  Why: fewer complex sentences.
#   longest    expected longest of 5 sentences picked at random.  DLD: LOWER.  Why: shows the best a child can do, not the average.
#   rare       how few other setup children say each longer word (4 letters or more), averaged over the words.  DLD: LOWER.
#              Why: smaller vocabulary, more general words.
#   openings   chance that two of the child's sentences start with the same two words.  DLD: HIGHER.  Why: less varied sentence building.
# LENGTH OF THE SAMPLE: every measure is an average per word, per pair of sentences, or for a fixed 5 sentences, so talking more does not
#   raise it by itself. --check compares whole stories with every second sentence of the same stories.
# HONEST LINE: a setup child is always measured by a word model that leaves out that child's own stories. For the flag line the whole
#   setup is learned again without the child (Bank.flags, 10 folds). The kept-word list of `skeleton` uses all setup children of the fold.
# FIXED NUMBERS: pair model = (pair count + 10 x single-word chance) / (first-word count + 10); single word = add one half, one spare
#   place for unseen words. The model pools the three stories. The third measure has equal weight with the other two.
# DECISION, fixed before the run: KEEP a candidate only if in BOTH countries the average AUC gain over T2 is at least .03 and the corrected
#   interval (6 tried: 99.17%) is above 0. That interval draws the children again AND lets the setup group vary, as in earlier results.
#   The narrower interval (children drawn again, gain averaged over the 200 setups) is reported beside it and does not decide.
# LIMITS: the linking list and the endings are English. Human typing choices (where a sentence ends) still matter.
# USAGE: .venv/bin/python src/ext_direction_measure.py --check | --run      (results/direction_measure.csv)
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x, story_screen as ss
from scipy.special import gammaln
from ext_story_screen_followup import left, Q
from ext_story_screen_followup2 import sets
OUT = os.path.join(x.RES, "direction_measure.csv"); DRAWS, BOOT, PRIOR, KEEP, PICK = 200, 2000, 10., 100, 5
SIGN = dict(surprise=-1, skeleton=-1, linking=1, longest=1, rare=1, openings=-1); CAND = list(SIGN)
LINK = set("because cause if when while that who which where after before until till since although though unless whether as so but or".split())
for c in CAND: x.VERSIONS["T2+" + c] = ("sentence", "variety", c)
NAMES = ["T2", "sentence"] + ["T2+" + c for c in CAND]

def longest(story):       # average, over every choice of PICK sentences, of the longest one
    n = np.sort([len(s) for s in story]); N, k = len(n), min(PICK, len(n)); i = np.arange(k, N + 1); lc = lambda a, b: gammaln(a + 1) - gammaln(b + 1) - gammaln(a - b + 1)
    return float((np.exp(lc(i - 1, k - 1) - lc(N, k)) * n[k - 1:]).sum())
def openings(story):
    c = np.unique([" ".join(s[:2]) for s in story], return_counts=True)[1]; n = c.sum(); return float((c * (c - 1)).sum() / (n * (n - 1))) if n > 1 else np.nan
def ending(w): return 0 if w.endswith("ing") else 1 if w.endswith("ed") else 2 if w.endswith("s") else 3

class Bank3(x.Bank):
    """Bank with the six measures added to z(). Everything else, flags() included, is the original code."""
    def __init__(self, kids):
        super().__init__(kids); self.memo = {}; K, J, S, W, V = [], [], [], [], []; self.fixed = {u: np.full((len(kids), len(self.st)), np.nan) for u in ("linking", "longest", "openings")}
        for j, (name, st) in enumerate(self.st.items()):
            for i in np.where(st["ok"])[0]:
                story = kids[i]["stories"][name]; w = ss.flat(story)
                self.fixed["linking"][i, j] = np.mean([a in LINK for a in w]); self.fixed["longest"][i, j] = longest(story); self.fixed["openings"][i, j] = openings(story)
                for s in story: V += ["<s>"] + s[:-1]; W += s; K += [i] * len(s); J += [j] * len(s)
        self.K, self.J = np.array(K), np.array(J); self.words, ids = np.unique(np.array(W + V), return_inverse=True); n = len(W); self.W, self.V = ids[:n], ids[n:]; self.end = np.array([ending(w) for w in self.words])
        self.cell = self.K * len(self.st) + self.J; self.start = np.where(self.words == "<s>")[0][0]; self.long = np.array([len(w) >= ss.KEY for w in self.words])[self.W]
        self.full = self.pairs(self.V, self.W, len(self.words), np.arange(len(kids)))
        self.has = np.zeros((len(kids), len(self.words)), bool); self.has[self.K, self.W] = True
    def pairs(self, V, W, size, who):
        """For each word said: its pair number, and how often this same child (if in `who`) used the pair, the word, the first word."""
        t = np.isin(self.K, who); u, pair = np.unique(V.astype(np.int64) * size + W, return_inverse=True); own = []
        for a, m in ((pair, len(u)), (W, size), (V, size)):
            g, inv, c = np.unique(self.K[t].astype(np.int64) * m + a[t], return_inverse=True, return_counts=True); o = np.zeros(len(W)); o[t] = c[inv]; own.append(o)
        return dict(pair=pair, n=len(u), own=own, V=V, W=W, size=size, len=np.bincount(self.K, minlength=len(self.kids)))
    def surprise(self, p, inside):
        """Average surprise in bits per child and story; the child's own words are taken out of the model if the child is in it."""
        t = inside[self.K]; c2, c1, cv = (np.bincount(a[t], minlength=m) for a, m in ((p["pair"], p["n"]), (p["W"], p["size"]), (p["V"], p["size"]))); o2, o1, ov = (o * t for o in p["own"])
        N = t.sum() - p["len"][self.K] * t; alone = t & (o1 == c1[p["W"]])                          # words only this setup child says leave the word list too
        types = (c1 > 0).sum() - np.bincount(self.K[alone], 1 / o1[alone], minlength=len(self.kids))[self.K] + 1
        p1 = (c1[p["W"]] - o1 + .5) / (N + .5 * types); return self.mean(-np.log2((c2[p["pair"]] - o2 + PRIOR * p1) / (cv[p["V"]] - ov + PRIOR)))
    def mean(self, v, use=None):
        c, v = (self.cell, v) if use is None else (self.cell[use], v[use]); m = len(self.kids) * len(self.st); n = np.bincount(c, minlength=m)
        return np.where(n, np.bincount(c, v, minlength=m) / np.maximum(n, 1), np.nan).reshape(len(self.kids), -1)
    def extra(self, setup):
        inside = np.zeros(len(self.kids), bool); inside[setup] = True; t = inside[self.K]; out = dict(self.fixed)
        out["surprise"] = self.surprise(self.full, inside)
        top = np.argsort(-np.bincount(self.W[t], minlength=len(self.words)), kind="stable")[:KEEP]; code = KEEP + self.end; code[top] = np.arange(KEEP); code[self.start] = KEEP + 4
        out["skeleton"] = self.surprise(self.pairs(code[self.V], code[self.W], KEEP + 5, setup), inside)
        said = self.has[setup].sum(0)[self.W] - t; out["rare"] = self.mean(-np.log2((said + .5) / (len(setup) - t + 1)), self.long)
        return out
    def z(self, setup):
        key = setup.tobytes()
        if key in self.memo: return self.memo[key]
        Z = super().z(setup)
        for u, v in self.extra(setup).items():
            Z[u] = np.full(v.shape, np.nan)
            for j in range(v.shape[1]):
                i = setup[~np.isnan(v[setup, j])]
                if len(i) < 10: continue
                a = self.age[i]; b, c = np.polyfit(a, v[i, j], 1); sd = np.sqrt(((v[i, j] - b * a - c) ** 2).sum() / (len(i) - 2))
                if sd > 1e-9: Z[u][:, j] = SIGN[u] * (v[:, j] - b * self.age - c) / sd
        self.memo[key] = Z; return Z

def wauc(y, s, W):        # AUC for many drawings of the children at once: W is drawings x children
    ok = ~np.isnan(s); o = np.where(ok)[0][np.argsort(s[ok], kind="stable")]; w = W[:, o]; p = y[o] == 1
    w0 = np.where(p, 0, w); c = w0.cumsum(1); t0 = c[:, -1]; w1 = w[:, p]; return (w1 * (t0[:, None] - c[:, p])).sum(1) / (w1.sum(1) * t0)

def run(which):
    rng = np.random.default_rng(x.SEED); S = [Bank3(k) for k, _b, _p in sets(which)]; ids = np.unique(np.concatenate([b.id for b in S])); M = rng.poisson(1, (BOOT, len(ids))).astype(np.float64); M[0] = 1   # row 0 = the real children
    A = np.zeros((DRAWS, len(NAMES), BOOT)); C, F = A.copy(), A.copy()
    for d in range(DRAWS):
        for b in S:
            b.memo.clear(); su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; W = M[:, np.searchsorted(ids, b.id[te])]; Z = b.z(su)
            for j, v in enumerate(NAMES):
                A[d, j] += wauc(y, b.score(Z, v, te), W) / len(S); f = b.flags(su, v, te); ok = ~np.isnan(f)
                for out, g in ((C, 1), (F, 0)): i = ok & (y == g); out[d, j] += W[:, i] @ f[i] / W[:, i].sum(1) / len(S)
    R = []; t = .05 / len(CAND)
    def add(what, v):     # v: setups x drawings
        r = dict(data=which, what=what, value=v[:, 0].mean()); m = v[:, 1:].mean(0)
        for n, q in (("", .05), ("_corrected", t)):
            r["lo" + n], r["hi" + n] = np.quantile(v[:, 1:], [q / 2, 1 - q / 2]); r["lo_average" + n], r["hi_average" + n] = np.quantile(m, [q / 2, 1 - q / 2])
        R.append(r)
    for j, v in enumerate(NAMES):
        add(f"{v}: AUC", A[:, j]); add(f"{v}: impaired caught, own line", C[:, j]); add(f"{v}: typical flagged, own line", F[:, j])
    add("T2: gain over sentence alone", A[:, 0] - A[:, 1])
    for j, v in enumerate(NAMES[2:], 2):
        add(f"{v}: gain over T2", A[:, j] - A[:, 0]); add(f"{v}: gain over sentence alone", A[:, j] - A[:, 1])
        add(f"{v}: caught, change from T2", C[:, j] - C[:, 0]); add(f"{v}: typical flagged, change from T2", F[:, j] - F[:, 0])
    return R

# ------------------------------------------------------------------ bug tests. No candidate is scored on a real impaired child here.
def slow(b, i, j, others):   # the word-pair model written the plain way, for one child and story
    P, U, B = {}, {}, {}
    for k in others:
        for n, st in b.st.items():
            if st["ok"][k]:
                for s in b.kids[k]["stories"][n]:
                    for v, w in zip(["<s>"] + s, s): P[v, w] = P.get((v, w), 0) + 1; U[w] = U.get(w, 0) + 1; B[v] = B.get(v, 0) + 1
    N, T, L = sum(U.values()), len(U) + 1, []
    for s in b.kids[i]["stories"][list(b.st)[j]]:
        for v, w in zip(["<s>"] + s, s): L.append(-np.log2((P.get((v, w), 0) + PRIOR * (U.get(w, 0) + .5) / (N + .5 * T)) / (B.get(v, 0) + PRIOR)))
    return np.mean(L)

def check(which):
    rng = np.random.default_rng(x.SEED); good, say = True, []; S = sets(which); base = []
    for k, _b, _p in S:                                                  # the present tool must come out as before
        b = Bank3(k); old = x.Bank(k)
        for d in range(100):
            su = x.draw(b, rng, quota=Q[which]); te = left(b, su); y = b.y[te]; b.memo.clear(); s, f = b.score(b.z(su), "T2", te), b.flags(su, "T2", te)
            if d < 3: assert np.allclose(s, old.score(old.z(su), "T2", te), equal_nan=True) and np.array_equal(f, old.flags(su, "T2", te), equal_nan=True) and abs(wauc(y, s, np.ones((1, len(y))))[0] - x.auc(y, s)) < 1e-9
            base.append((x.auc(y, s), np.nanmean(f[y == 1]), np.nanmean(f[y == 0])))
    m = np.mean(base, 0); ok = np.all(np.abs(m - dict(ENNI=(.84, .75, .21), Gillam=(.79, .65, .23))[which]) < .015); good &= ok; say.append(f"{which} baseline: AUC {m[0]:.3f}, caught {m[1]:.3f}, flagged {m[2]:.3f} {'ok' if ok else 'FAILED'}")
    k = [c for c in S[0][0] if not c["y"]]; n = len(k); common = ["went", "said", "they", "then"]
    bad = dict(surprise=lambda s: list(rng.permutation(s)), skeleton=lambda s: list(rng.permutation(s)), linking=lambda s: [w for w in s if w not in LINK] or s,
               rare=lambda s: [common[rng.integers(4)] if len(w) >= 4 and rng.random() < .5 else w for w in s], openings=lambda s: (["and", "then"] if rng.random() < .5 else []) + s)
    hurt = {c: [dict(q, stories={a: [[str(w) for w in f(s)] for s in st] for a, st in q["stories"].items()}) for q in k] for c, f in bad.items()}
    hurt["longest"] = [dict(q, stories={a: [t for s in st for t in ((s[:5], s[5:]) if len(s) > 9 else (s,))] for a, st in q["stories"].items()}) for q in k]
    hurt["shorter"] = [dict(q, stories={a: st[::2] for a, st in q["stories"].items()}) for q in k]; own = np.arange(n)
    for c, h in hurt.items():
        b = Bank3(k + h); P, N, G, shift = [], [], [], []
        for d in range(40):
            su = x.draw(b, rng, own, Q[which]); b.memo.clear(); Z = b.z(su); te = np.array([i for i in own if b.scorable[i] and b.scorable[i + n] and b.id[i] not in set(b.id[su])]); hit = np.isin(np.arange(len(te)), rng.choice(len(te), len(te) // 3, replace=False))
            if c == "shorter": shift.append([np.nanmean(Z[u][te + n] - Z[u][te]) for u in CAND]); G.append([np.nanmean(Z[u][su]) - np.nanmean(Z[u][te]) for u in CAND])
            else: P.append(x.auc(hit, b.score(Z, c, np.where(hit, te + n, te)))); N.append(x.auc(hit, b.score(Z, "T2+" + c, te)))
            if d == 0 and c == "surprise":
                e = b.extra(su)["surprise"]
                ok0 = lambda r: [i for i in r if list(b.st.values())[0]["ok"][i]]                 # a story too short to score is left blank on purpose
                for i in ok0(su)[:4] + ok0(te)[:4] + ok0(te + n)[:4]: assert abs(e[i, 0] - slow(b, i, 0, [q for q in su if q != i])) < 1e-9
        if c == "shorter":
            say += [f"{which} {u}: every second sentence moves z by {a:+.2f}; setup children minus others {g:+.2f}" for u, a, g in zip(CAND, np.mean(shift, 0), np.mean(G, 0))]; ok = np.all(np.abs(np.mean(G, 0)) < .15) and np.all(np.abs(np.mean(shift, 0)) < .25)
        else: ok = np.mean(P) > .65 and .46 < np.mean(N) < .54; say.append(f"{which} {c}: planted signal {np.mean(P):.3f} (above .65), scrambled labels {np.mean(N):.3f} (near .5) {'ok' if ok else 'FAILED'}")
        good &= bool(ok)
    return say + [f"{which}: {'ALL PASS' if good else 'A CHECK FAILED'}"]

if __name__ == "__main__":
    if "--check" in sys.argv:
        with ProcessPoolExecutor(2) as p: [print(s) for r in p.map(check, Q) for s in r]
    elif "--run" in sys.argv:
        with ProcessPoolExecutor(2) as p: R = [r for z in p.map(run, Q) for r in z]
        d = pd.DataFrame(R); g = d.set_index(["what", "data"]); d["keep"] = ""
        for c in CAND:
            w = f"T2+{c}: gain over T2"; k = all(g.loc[(w, a), "value"] >= .03 and g.loc[(w, a), "lo_corrected"] > 0 for a in Q); d.loc[d.what == w, "keep"] = "KEEP" if k else "DROP"
        d.round(4).to_csv(OUT, index=False); print(d.round(3).to_string())
    else: print("use --check or --run")
