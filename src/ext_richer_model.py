#!/usr/bin/env python3
# FirstWords - can a richer model sort better? (code written by Claude, 2026-12-23). Plan and rule: docs/PLAN_RICHER_MODEL.md
# DEVELOPMENT: every child here was scored before. Not in the test tally. Totals only; never prints a child's words, ID or birthdate.
# Needs a private work folder (FIRSTWORDS_WORK) with kids2.pkl (cleaned sentences), fixed.pkl (T5 grammar corrections) and
# lm_Qwen2.5-1.5B.npz (word surprise and inner numbers). Those hold children's words, so they are never committed.
#   --after   follow-up checks added after seeing the result (labelled so)
#   --check   correction counts against the typists' own error marks, and scrambled labels        --run   the plan's test
import os, sys, re, pickle, difflib, collections
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.pipeline import make_pipeline
from scipy.stats import rankdata, spearmanr
W = os.environ.get("FIRSTWORDS_WORK", ""); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = ["mluw", "mattr50", "age"]; KIND = ["missing", "ending", "swapped", "extra"]; LABS = ["canada", "usa1", "usa2"]; NAME = dict(canada="Canada", usa1="first US lab", usa2="new US children")
V = {"present tool": CORE, "+ mistakes": CORE + ["mistakes"], "+ fair count": CORE + ["fair"], "+ surprise": CORE + ["surprise", "small"], "+ mistakes + surprise": CORE + ["mistakes", "surprise", "small"],
     "+ fair count + surprise": CORE + ["fair", "surprise", "small"], "+ kinds + surprise": CORE + KIND + ["surprise", "small"], "+ meaning": CORE + ["PCA"], "+ everything": CORE + KIND + ["surprise", "small", "PCA"]}
SMALL = set("a an the to of in on at by for with from up down out off over into is are was were am be been being do does did have has had he she it they we i him her them us me his their its our my your and that who".split())
BE = {"is", "are", "was", "were", "'s", "be", "been", "am", "has", "have", "had", "did", "does", "do"}; NEG = {"ain't", "don't", "doesn't", "didn't", "isn't", "wasn't", "weren't", "aren't"}
auc = lambda y, s: (rankdata(s)[y == 1].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum()))
tok = lambda t: [w for w in (re.sub(r"[^a-z'-]", "", x.lower()).strip("'-") for x in t.replace("\u2019", "'").split()) if w]
def stem(a, b): n = len(os.path.commonprefix([a, b])); return n >= 3 and n >= .5 * max(len(a), len(b))
SAME = lambda a, b: a.replace("'", "").replace("-", "") == b.replace("'", "").replace("-", "")
def edits(a, b):
    """[(kind, fair to count?)] for every changed word; spacing, commas and apostrophes do not count."""
    out = []
    if SAME("".join(a), "".join(b)): return out
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal": continue
        x, y = a[i:j], b[k:l]
        while x and y:
            p, q = x.pop(0), y.pop(0)
            if SAME(p, q): continue
            base = re.sub(r"('s|s|es|ed|d)$", "", p) == re.sub(r"('s|s|es|ed|d)$", "", q); out.append(("ending" if stem(p, q) else "swapped", not (base or {p, q} <= BE or p in NEG or q in NEG)))
        out += [("missing", w not in BE) for w in y] + [("extra", True) for w in x]
    return out
def measures():
    D = pickle.load(open(f"{W}/kids2.pkl", "rb")); F = pickle.load(open(f"{W}/fixed.pkl", "rb")); q = np.load(f"{W}/lm_Qwen2.5-1.5B.npz")
    def nice(c): t = " ".join("I" if w == "i" else "I'" + w[2:] if w.startswith("i'") else w for w in c); return t[0].upper() + t[1:] + "."
    memo = {}; R = []
    for g in D.g:
        c = collections.Counter(); n = 0
        for s in g:
            n += len(s)
            if len(s) < 3: continue
            k = nice(s)
            if k not in memo: memo[k] = edits(tok(k), tok(F[k]))
            for kind, fair in memo[k]: c[kind] += 1; c["mistakes"] += 1; c["fair"] += fair
        R.append({x: 100 * c[x] / n for x in KIND + ["mistakes", "fair"]})
    D = pd.concat([D.drop(columns=["s", "g"]), pd.DataFrame(R)], axis=1); D["surprise"], D["small"] = q["surprise"], q["small"]; return D, q["inner"]
def fit_score(tr, te, Ztr, Zte, cols):
    X, T, c = tr[[x for x in cols if x != "PCA"]].to_numpy(float), te[[x for x in cols if x != "PCA"]].to_numpy(float), 1.
    if "PCA" in cols: p = make_pipeline(StandardScaler(), PCA(20, random_state=0)).fit(Ztr); X, T, c = np.c_[X, p.transform(Ztr)], np.c_[T, p.transform(Zte)], .01
    return make_pipeline(StandardScaler(), LogisticRegression(C=c, class_weight="balanced", max_iter=5000)).fit(X, tr.y).decision_function(T)
def turn(job):
    D, Z, lab = job; g = D.lab.to_numpy(); two = [l for l in LABS if l != lab]; te = g == lab; tr = ~te; S = {v: fit_score(D[tr], D[te], Z[tr], Z[te], c) for v, c in V.items()}; I = {}
    for v, c in V.items(): I[v] = np.mean([auc(D.y[g == b].to_numpy(), fit_score(D[g == a], D[g == b], Z[g == a], Z[g == b], c)) for a, b in (two, two[::-1])])
    return lab, S, I, max(I, key=I.get)
def boot(job):
    seed, Y, A, B = job; r = np.random.default_rng(seed); out = []
    for _ in range(250):
        d = []
        for l in LABS: y = Y[l]; i = np.r_[r.choice(np.flatnonzero(y == 1), (y == 1).sum()), r.choice(np.flatnonzero(y == 0), (y == 0).sum())]; d.append([auc(y[i], A[l][i]), auc(y[i], B[l][i])])
        out.append(d)
    return np.array(out)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""; assert mode in ("--check", "--run", "--after") and W, "set FIRSTWORDS_WORK, then --check, --run or --after"
    D, Z = measures(); D["age"] = D.age.astype(float); keep = (D.y >= 0).to_numpy(); X, Zx = D[keep].reset_index(drop=True), Z[keep]; M = KIND + ["mistakes", "fair", "surprise", "small"]
    print("children", X.groupby("lab").y.agg(["size", "sum"]).T.to_dict(), "| missing values", int(X[CORE + M].isna().sum().sum()))
    print("average for typical children\n" + X[X.y == 0].groupby("lab")[M].mean().round(2).to_string())
    if mode == "--check":
        r = np.random.default_rng(3); q = []
        for _ in range(8): z = X.copy(); z["y"] = z.groupby("lab").y.transform(lambda s: r.permutation(s.to_numpy())); q.append([[auc(z.y[z.lab == l].to_numpy(), s) for s in turn((z, Zx, l))[1].values()] for l in ("usa1",)])
        print("scrambled labels, want about 0.5:", np.mean(q, (0, 1)).round(2)); sys.exit()
    if mode == "--after":                                 # CHECKED AFTERWARDS, 2026-12-23
        q = pickle.load(open(f"{W}/kids.pkl", "rb"))[keep]; X["words"] = [sum(map(len, s)) for s in q.s]; X["logwords"] = np.log(X.words); V["+ story length only"] = CORE + ["logwords"]; V["+ kinds + surprise + length"] = CORE + KIND + ["surprise", "small", "logwords"]
        V["+ swapped, extra"] = CORE + ["swapped", "extra"]; V["+ fair count, extra"] = CORE + ["fair", "extra"]; V["+ surprise, all words only"] = CORE + ["surprise"]
        e = X.eth.astype(str).str.lower(); grp = np.where(e.str.contains("afric"), "Black", np.where(e.isin(["white", "european american"]), "white", "other"))
        print("\nshare with a problem:", X[X.lab != "canada"].assign(g=grp[X.lab != "canada"]).groupby(["lab", "g"]).y.agg(["size", "mean"]).round(2).T.to_dict()); rows = []
        for l in LABS:
            tr, te = (X.lab != l).to_numpy(), (X.lab == l).to_numpy(); y = X.y[te].to_numpy(); G = grp[te]; ty = y == 0; loc = np.random.default_rng(0)
            for v, c in V.items():
                s = fit_score(X[tr], X[te], Zx[tr], Zx[te], c); k = np.quantile(s[ty], .8); r = dict(place=NAME[l], version=v, score=auc(y, s), caught=(s[y == 1] > k).mean())
                if l != "canada":
                    for w in ("Black", "white"): m = G == w; r |= {f"score {w}": auc(y[m], s[m]), f"flagged {w}": (s[m & ty] > k).mean(), f"caught {w}": (s[m & ~ty] > k).mean()}
                if "PCA" not in c:                         # only 60 local typical children, nobody trained: distance from their average, signs fixed
                    A = X[te][c if "age" not in c else [z for z in c if z != "age"]].to_numpy(float) * [-1 if z in ("mluw", "mattr50", "logwords") else 1 for z in c if z != "age"]; a = X[te].age.to_numpy(float); u = []
                    for _ in range(100):
                        i = loc.choice(np.flatnonzero(ty), 60, False); B = np.c_[np.ones(60), a[i]]; b = np.linalg.lstsq(B, A[i], rcond=None)[0]; R = A - np.c_[np.ones(len(a)), a] @ b; o = np.setdiff1d(np.arange(len(y)), i); u.append(auc(y[o], (R[o] / R[i].std(0)).mean(1)))
                    r["60 local only"] = np.mean(u)
                rows.append(r)
        R = pd.DataFrame(rows); pd.set_option("display.width", 250); [print("\n" + p + "\n" + g.drop(columns="place").set_index("version").dropna(axis=1, how="all").round(2).to_string()) for p, g in R.groupby("place", sort=False)]; R.round(4).to_csv(os.path.join(ROOT, "results/richer_model_after.csv"), index=False); sys.exit()
    with ProcessPoolExecutor(3) as ex:
        T = list(ex.map(turn, [(X, Zx, l) for l in LABS])); Y = {l: X.y[X.lab == l].to_numpy() for l in LABS}; A = {l: S[b] for l, S, I, b in T}; B = {l: S["present tool"] for l, S, I, b in T}; Q = np.concatenate(list(ex.map(boot, [(s, Y, A, B) for s in range(8)])))
    P = pd.DataFrame({NAME[l]: {v: auc(Y[l], s) for v, s in S.items()} for l, S, I, b in T}); P["average"] = P.mean(axis=1); print("\nSorting score, learned from the other two places\n" + P.round(3).to_string()); print("\nchosen without seeing the place scored:", {NAME[l]: b for l, S, I, b in T})
    g = np.array([auc(Y[l], A[l]) - auc(Y[l], B[l]) for l in LABS]); d = Q[:, :, 0] - Q[:, :, 1]; lo, hi = np.percentile(d.mean(1), [2.5, 97.5])
    for l, x, c in zip(LABS, g, np.percentile(d, [2.5, 97.5], axis=0).T): print(f"   {NAME[l]:16s} {auc(Y[l], B[l]):.3f} -> {auc(Y[l], A[l]):.3f}   gain {x:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}]")
    print(f"AVERAGE GAIN {g.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]   rule: at least +0.03 and range above 0 ->", "WORTH A LOCKED TEST" if g.mean() >= .03 and lo > 0 else "NOT MET")
    P.round(4).to_csv(os.path.join(ROOT, "results/richer_model.csv"))
    for v in ("present tool", "chosen"):
        print("\n" + v)
        for l, S, I, b in T:
            s = S[b if v == "chosen" else v]; y = Y[l]; c = np.quantile(s[y == 0], .8); e = X[X.lab == l].eth.astype(str).str.lower().to_numpy(); f = lambda w: (lambda m: f"{(s[m] > c).mean():.0%} of {m.sum()}")((y == 0) & np.array([w in x for x in e]))
            print(f"   {NAME[l]:16s} caught {(s[y == 1] > c).mean():.0%} when 20% of typical flagged" + ("" if l == "canada" else f" | typical flagged: Black {f('afric')}, white {f('white') if any('white' in x for x in e) else f('european')}"))
