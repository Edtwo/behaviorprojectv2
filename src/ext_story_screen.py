#!/usr/bin/env python3
# FirstWords - does the self-setup story screen tell children with and without language disorder apart?
# (code written by Claude) The tool itself is src/story_screen.py. Plan: docs/PLAN_STORY_SCREEN.md. Totals only.
#   --check             counts, and bug tests on typical Dutch children with invented problems
#   --rehearse          the whole Russian script on typical Dutch children with made-up labels (numbers mean nothing)
#   --stage-a           chooses the version on English and Dutch children that were already analysed (development)
#   --unseal-russian    the locked test. Runs once: stops if its results file exists.
import os, sys, re, glob, json, warnings, subprocess, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.stats import rankdata
from sklearn.model_selection import StratifiedGroupKFold
import story_screen as ss, stage2_level_estimator as s2, stage3_delay_classifier as s3, ext_operating_point as op
import ext_crosscorpus as cc, ext_fairness_ethnicity as ef

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results"); C = os.path.join(ROOT, "data", "childes")
VERSIONS = {"T2": ("sentence", "variety"), "T3": ("sentence", "variety", "checklist"), "TW": ("sentence", "variety", "total")}
N_SETUP, SEED = 60, 2026
CHOICE, STARTED, RESULT = (os.path.join(RES, f) for f in ("story_screen_choice.json", "story_screen_russian_started.json", "story_screen_russian.csv"))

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
        out.append(dict(id=f"{g}/{coh}/{b}", age=float(age_of(t)), y=int(g == "DLD"), stories={"tak": joined(ss.sentences(t))}, stratum=coh, setup_only=coh == "456"))
    return out

def bisli(folder, **read_opt):
    """First visit of every child: cat and fox are the stories (the @G marks inside a file are its six pictures)."""
    files = {}
    for f in sorted(glob.glob(os.path.join(C, "BiSLI", folder, "*.cha"))):
        m = re.match(r"([a-z]+)_([a-z]+)_(\d+)_(\d+)_(cat|fox)", os.path.basename(f)); files.setdefault((m[2], m[4]), []).append((int(m[3]), m[5], f))
    out = []
    for (grp, cid), v in files.items():
        first = min(a for a, _, _ in v); st, ages, typists, sex = {}, [], [], None
        for a, story, f in v:
            if a != first or story in st: continue
            t = read(f); st[story] = joined(ss.sentences(t, **read_opt)); ages.append(age_of(t))
            sx = re.search(r"\|CHI\|[^|]*\|(male|female)\|", t); sex = sex or (sx and sx[1])
            m = re.search(r"^@Transcriber:\s*(.+)", t, re.M); typists.append(" ".join(sorted(re.findall(r"\w+", m[1].lower()))) if m else "")
        ages = [a for a in ages if a is not None]
        if ages: out.append(dict(id=f"{grp}/{cid}", age=float(min(ages)), y=int(grp == "sli"), stories=st, typists=typists, sex=sex, stratum=int(min(ages) // 12)))
    return out

def russian(**read_opt):
    k = bisli("Mono-Russian", **read_opt) + bisli("Mono-RussianSLI", **read_opt)
    main = pd.Series([t for x in k if x["y"] for t in x["typists"]]).mode()[0]     # typed both groups; the name is never printed
    bil = [x for x in bisli("Biling-Russian", **read_opt) if 48 <= x["age"] < 108]
    for x in k + bil: x["same"] = main in x["typists"]
    pool = [x for x in k if not x["y"] and not x["same"] and 48 <= x["age"] < 120]
    for x in pool: x["stratum"] = min(int(x["age"] // 12), 8)
    clean = [x for x in k if x["same"] and 84 <= x["age"] < 108]
    return k, pool, clean, bil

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
        """{count: children x stories table of z}, for a setup given as row numbers (repeats allowed)."""
        Z = {u: np.full((len(self.kids), len(self.st)), np.nan) for u in ("sentence", "variety", "checklist", "total")}
        for j, s in enumerate(self.st.values()):
            i = setup[s["ok"][setup]]
            if len(i) < 10: continue
            top = np.argsort(-s["M"][i].sum(0), kind="stable")[:ss.ITEMS]              # columns are alphabetical, so ties are too
            val = {**{u: s[u] for u in ("sentence", "variety", "total")}, "checklist": np.where(s["ok"], s["M"][:, top].sum(1), np.nan)}
            a = self.age[i]; ac = a - a.mean()
            for u, v in val.items():
                b = (ac * v[i]).sum() / (ac ** 2).sum(); c = v[i].mean() - b * a.mean(); sd = np.sqrt(((v[i] - b * a - c) ** 2).sum() / (len(i) - 2))
                if sd > 1e-9: Z[u][:, j] = (v - b * self.age - c) / sd
        return Z
    def score(self, Z, version, rows=None, stories=None):
        r = slice(None) if rows is None else rows; c = slice(None) if stories is None else list(stories)
        return np.nanmean([np.nanmean(Z[u][r][:, c], axis=1) for u in VERSIONS.get(version, (version,))], axis=0)
    def flags(self, setup, version, rows):
        """Which rows fall under the tool's own flag line (20th percentile of setup children scored by a setup without them)."""
        su = setup[np.random.default_rng(0).permutation(len(setup))]; ok = np.column_stack([s["ok"] for s in self.st.values()])
        folds = [(su[f::10], self.z(np.delete(su, np.s_[f::10]))) for f in range(10)]; Z = self.z(setup); low = self.score(Z, version, rows); line = {}
        for t in {tuple(np.where(ok[i])[0]) for i in rows if ok[i].any()}:
            held = [self.score(z, version, h[ok[h][:, list(t)].all(1)], t) for h, z in folds if ok[h][:, list(t)].all(1).any()]
            held = np.concatenate(held) if held else np.array([]); held = held[~np.isnan(held)]; line[t] = np.quantile(held, .2) if len(held) >= 10 else np.nan
        return np.array([np.nan if not ok[i].any() or np.isnan(line[tuple(np.where(ok[i])[0])]) else float(v < line[tuple(np.where(ok[i])[0])]) for i, v in zip(rows, low)])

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
def _pf(k):
    u = joined(dict(sorted(k["stories"].items()))); w = [x for s in u for x in s]
    return [len(w) / len(u), s2.mattr(w), k["age"]] if u else [np.nan] * 3
def present(kids, home=False):
    """The present English screen: words per sentence, MATTR-50, age, trained on ENNI. Negated, so low = concern.
    home=True (kids are ENNI): each child is scored by a model that never saw that child."""
    X = np.array([_pf(k) for k in kids], float); out = np.full(len(X), np.nan); ok = ~np.isnan(X).any(1)
    if home:
        y = np.array([k["y"] for k in kids]); g = [k["id"] for k in kids]
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, g): out[te] = -op.lr().fit(X[tr], y[tr]).decision_function(X[te])
        return out
    if "m" not in _P: e = english("ENNI"); _P["m"] = op.lr().fit([_pf(k) for k in e], [k["y"] for k in e])
    out[ok] = -_P["m"].decision_function(X[ok]); return out

pct = lambda v: f"{100 * v:.0f}%"
ci = lambda v: np.nanpercentile(v, [2.5, 97.5])
fmt = lambda v, c: f"{v:.3f} [{c[0]:.3f}, {c[1]:.3f}]"

# ------------------------------------------------------------------ checks: no Russian test child is measured, only counted
def december():
    """The Dec 12 Dutch number (AUC .724) from the same recipe: all ENNI rows, warm-up lines kept."""
    e = s3.load_enni(); f = lambda t, a: _pf(dict(stories=ss.sentences(t, skip_before_g=False), age=a)) if t else None
    key = lambda d: {str(k): v for k, v in d.items()}
    m = op.lr().fit([_pf(dict(stories=key(ss.sentences(read(os.path.join(C, r.file)), skip_before_g=False)), age=r.age_months)) for r in e.itertuples()], e.y)
    d = [k for k in dutch() if not k["setup_only"]]; return auc([k["y"] for k in d], -m.decision_function([_pf(k) for k in d])), auc([k["y"] for k in d], present(d))

def rehearsal_banks():
    e = [dict(k, stories={n: v for n, v in k["stories"].items() if n in ("A1", "B1")}) for k in english("ENNI") if not k["y"]]
    d = bisli("Mono-Dutch")
    for x in d: x["stratum"] = min(max(int(x["age"] // 12), 3), 8)
    return {"typical Dutch": (d, 10), "typical English, two stories": (e, 10)}

def check():
    good = True; tab = lambda k: dict(sorted(pd.Series([int(x["age"] // 12) for x in k]).value_counts().items()))
    for n, k in (("ENNI", english("ENNI")), ("Gillam", english("Gillam")), ("Dutch visit 1", dutch())):
        b = Bank(k); print(f"{n}: typical {sum(b.y == 0)}, impaired {sum(b.y)}; too little speech {sum(~b.scorable & (b.y == 0))} and {sum(~b.scorable & (b.y == 1))}")
    old, new = december(); good &= abs(old - .724) < .005; print(f"present screen on the December Dutch children: {old:.3f} (must be .724), with the new reader {new:.3f}")
    k, pool, clean, bil = russian(); long = lambda x: any(len(ss.flat(s)) >= ss.MIN_WORDS for s in x["stories"].values())
    print(f"Russian: typical {sum(not x['y'] for x in k)}, SLI {sum(x['y'] for x in k)}; pool {len(pool)} {tab(pool)}, scorable {sum(map(long, pool))}; clean group {sum(not x['y'] for x in clean)} typical, {sum(x['y'] for x in clean)} SLI, scorable {sum(map(long, clean))}; bilingual {len(bil)}, scorable {sum(map(long, bil))}")
    good &= (len(pool), sum(not x["y"] for x in clean), sum(x["y"] for x in clean)) == (96, 40, 39) and not {x["id"] for x in pool} & {x["id"] for x in clean}
    rng = np.random.default_rng(SEED); lose = lambda st: [t for t in ([w for w in s if rng.random() > .4] for s in st) if t]
    half = lambda st: [t for s in st for t in (s[:len(s) // 2], s[len(s) // 2:]) if t]
    for name, (d, q) in rehearsal_banks().items():
        n = len(d); b = Bank(d + [dict(x, stories={k: lose(v) for k, v in x["stories"].items()}) for x in d] + [dict(x, stories={k: half(v) for k, v in x["stories"].items()}) for x in d]); own = np.arange(len(d)); R = {}
        i = draw(b, rng, own, q); place = ss.setup([d[j] for j in i]); slow = [ss.score(x, place) for x in d]
        assert np.allclose(b.score(b.z(i), "T3", own), [np.nan if s[0] is None else s[0] for s in slow], equal_nan=True)
        assert np.array_equal(b.flags(i, "T3", own), [np.nan if s[2] is None else float(s[2]) for s in slow], equal_nan=True)
        for _ in range(200):
            su = draw(b, rng, own, q); ids = set(b.id[su]); left = np.array([j for j in own if b.scorable[j] and b.id[j] not in ids]); hit = rng.choice(left, 40, replace=False); y = np.isin(left, hit)
            for typed, sr in (("same typing", su), ("setup typed in half sentences", su + 2 * n)):
                Z = b.z(sr)
                for v in ("T2", "T3"):
                    R.setdefault((typed, "scrambled", v), []).append(auc(y, b.score(Z, v, left))); R.setdefault((typed, "planted", v), []).append(auc(y, b.score(Z, v, np.where(y, left + n, left))))
        for (typed, what, v), a in R.items():
            m = np.mean(a); ok = .47 <= m <= .53 if what == "scrambled" else m > .65; good &= ok; print(f"  {name}, {typed}, {what}, {v}: {m:.3f} {'ok' if ok else 'FAILED'}")
    print("ALL PASS" if good else "A CHECK FAILED"); return good

# ------------------------------------------------------------------ Stage A: choose the version on children already analysed
def stage_a(draws=200):
    rng = np.random.default_rng(SEED); rows, extra = [], {}; V = ("T2", "T3", "TW", "P")
    for name, k, q in (("ENNI", english("ENNI"), 10), ("Gillam", english("Gillam"), 12), ("Dutch", dutch(), 20)):
        b = Bank(k); P = present(k, home=name == "ENNI"); A = {v: [] for v in V}; T = {v: [] for v in V}; F, real = [], []; only = np.array([x.get("setup_only", False) for x in k])
        bw = {"P": [np.zeros(len(k)), np.zeros(len(k))], "T2": [np.zeros(len(k)), np.zeros(len(k))], "T3": [np.zeros(len(k)), np.zeros(len(k))]}
        for d in range(draws):
            su = draw(b, rng, quota=q); te = np.where(~np.isin(b.id, b.id[su]) & ~only & b.scorable)[0]; Z = b.z(su); y = b.y[te]
            S = {v: P[te] if v == "P" else b.score(Z, v, te) for v in V}
            for v in V: A[v].append(auc(y, S[v])); T[v].append(caught(y, S[v]))
            F.append([np.nanmean(b.flags(su, v, te[y == 0])) for v in ("T2", "T3")])
            if name == "Gillam":
                for v in bw: t = te[y == 0]; bw[v][0][t] += S[v][y == 0] < np.quantile(S[v][y == 0], .2); bw[v][1][t] += 1
            if name == "ENNI" and d < 100:
                hid = rng.choice(np.where((b.y == 1) & b.scorable)[0], 4, replace=False); mix = su.copy(); mix[rng.choice(len(su), 4, replace=False)] = hid; t2 = te[~np.isin(b.id[te], b.id[hid])]
                real.append([[auc(b.y[t2], b.score(b.z(s), v, t2)) if m == "auc" else np.nanmean(b.flags(s, v, t2[b.y[t2] == 1])) for m in ("auc", "caught")] for v in ("T2", "T3") for s in (su, mix)])
        for v in V: rows.append(dict(data=name, version=v, auc=np.mean(A[v]), caught_at_20=np.mean(T[v]), typical_flagged_own_line=np.nan if v in ("TW", "P") else np.mean(F, 0)[("T2", "T3").index(v)]))
        extra[name] = np.percentile(F, [5, 95], axis=0)
        print(f"\n{name}: too little speech {sum(~b.scorable & (b.y == 0))} typical, {sum(~b.scorable & (b.y == 1))} impaired")
        for r in rows[-4:]: print(f"  {r['version']}: AUC {r['auc']:.3f}, caught at 20% false alarms {pct(r['caught_at_20'])}")
        for i, v in enumerate(("T2", "T3")): print(f"  {v} own line flags {pct(np.mean(F, 0)[i])} of typical children (aim 20%), 5-95% of setups {pct(extra[name][0][i])} to {pct(extra[name][1][i])}")
        if real:
            m = np.nanmean(real, 0)
            for i, v in enumerate(("T2", "T3")): print(f"  {v} with 4 impaired children hidden in the 60: AUC {m[2*i][0]:.3f} to {m[2*i+1][0]:.3f}, caught at its own line {pct(m[2*i][1])} to {pct(m[2*i+1][1])}")
        if name == "Gillam":
            eth = np.array([x["eth"] for x in k], object); br = np.random.default_rng(SEED)
            for v, (h, n) in bw.items():
                r = np.where(n > 0, h / np.maximum(n, 1), np.nan); g = [r[(eth == e) & (n > 0)] for e in ("African American", "European American")]
                gap = [br.choice(g[0], len(g[0])).mean() - br.choice(g[1], len(g[1])).mean() for _ in range(2000)]
                print(f"  {v}: typical Black children flagged {pct(g[0].mean())} (n={len(g[0])}), white {pct(g[1].mean())} (n={len(g[1])}), gap {100*(g[0].mean()-g[1].mean()):.0f} points [{100*ci(gap)[0]:.0f}, {100*ci(gap)[1]:.0f}]")
                rows.append(dict(data="Gillam typical Black", version=v, share_flagged=g[0].mean())); rows.append(dict(data="Gillam typical white", version=v, share_flagged=g[1].mean()))
    D = pd.DataFrame(rows); W = D[D.auc.notna()].pivot(index="data", columns="version", values="auc"); m = W.mean()
    tests = {"T3 at least .02 above T2": m.T3 - m.T2 >= .02, "never more than .01 below T2": (W.T3 - W.T2).min() >= -.01, "at least .01 above TW": m.T3 - m.TW >= .01}
    pick = "T3" if all(tests.values()) else "T2"; en = W.loc[["ENNI", "Gillam"]].mean()
    print("\nmean AUC", m.round(3).to_dict(), "\n", tests, "\nCHOSEN:", pick, "| English mean AUC tool minus present", round(en[pick] - en.P, 3), "(allowed to replace it from -.02)")
    D.round(4).to_csv(os.path.join(RES, "story_screen_stage_a.csv"), index=False)
    json.dump(dict(version=pick, rules={k: bool(v) for k, v in tests.items()}, english_ok_on_transcripts=bool(en[pick] - en.P >= -.02)), open(CHOICE, "w"), indent=1)

# ------------------------------------------------------------------ Stage B
def same_year_auc(y, s, year):
    w = [(auc(y[year == a], s[year == a]), y[year == a].sum() * (1 - y[year == a]).sum()) for a in sorted(set(year))]; return sum(a * n for a, n in w) / sum(n for _, n in w)

def run_b(pick, pool, clean, everyone, bil, reread, nd=1000, nb=2000):
    out = []; say = lambda what, v, lo=np.nan, hi=np.nan, note="": (out.append(dict(what=what, value=v, lo=lo, hi=hi, note=note)), print(f"{what}: {v:.3f}" + (f" [{lo:.3f}, {hi:.3f}]" if lo == lo else "") + (f"  {note}" if note else "")))
    rng = np.random.default_rng(SEED)
    def primary(pool, clean, version, n, worst=False):
        b = Bank(pool + clean); c = np.arange(len(pool), len(pool) + len(clean)); y = b.y[c]; a, S = [], []
        for _ in range(n):
            s = b.score(b.z(draw(b, rng, np.arange(len(pool)))), version, c)
            if worst: s = np.where(np.isnan(s), -1e9, s)
            a.append(auc(y, s)); S.append(s)
        return b, c, y, np.array(a), np.array(S)
    b, c, y, a, S = primary(pool, clean, pick, nd); point = a.mean(); P = present(clean)
    ok = np.where(b.scorable[c])[0]; g0, g1 = ok[y[ok] == 0], ok[y[ok] == 1]; pidx = np.array([i for i in range(len(pool)) if b.scorable[i]]); st = np.array([str(pool[i]["stratum"]) for i in pidx]); q = N_SETUP // len(set(st)); B = []
    for _ in range(nb):
        su = np.concatenate([rng.choice(pidx[st == n], q) for n in sorted(set(st))]); s = b.score(b.z(su), pick, c); t = np.concatenate([rng.choice(g0, len(g0)), rng.choice(g1, len(g1))])
        B.append((auc(y[t], s[t]), auc(y[t], P[t])))
    B = np.array(B); lo, hi = ci(B[:, 0]); won = point >= .75
    print(f"clean group: {len(g0)} typical and {len(g1)} impaired scorable; too little speech {sum(y == 0) - len(g0)} and {sum(y) - len(g1)}")
    say(f"PRIMARY AUC, {pick}", point, lo, hi, ("PASS" if won else "FAIL") + " (mark .75)" + ("; not settled by a sample this small" if lo <= .75 <= hi else ""))
    pp = auc(y[ok], P[ok]); d = point - pp; dl, dh = ci(B[:, 0] - B[:, 1]); say("S1 present English screen AUC", pp, *ci(B[:, 1])); ct, cp = np.mean([caught(y[ok], s[ok]) for s in S]), caught(y[ok], P[ok])
    say("S1 AUC difference, tool minus present", d, dl, dh, "better" if won and dl > 0 and ct > cp else "no clear gain over the English screen with its cutoff reset"); say("S1 caught at 20% false alarms, tool", ct); say("S1 caught at 20% false alarms, present", cp)
    # descriptions, no claims
    E = Bank(everyone); pid = {k["id"] for k in pool}; prow = np.array([i for i, k in enumerate(everyone) if k["id"] in pid]); aa = []
    for i in prow: everyone[i]["stratum"] = next(k["stratum"] for k in pool if k["id"] == everyone[i]["id"])
    te0 = np.array([48 <= k["age"] < 108 for k in everyone])
    for _ in range(200): su = draw(E, rng, prow); te = np.where(te0 & ~np.isin(np.arange(len(everyone)), su))[0]; aa.append(auc(E.y[te], E.score(E.z(su), pick, te)))
    say("D1 all ages 4-8 (typist and diagnosis are mixed here)", np.mean(aa))
    Z = [b.z(draw(b, rng, np.arange(len(pool)))) for _ in range(200)]
    for u in ("sentence", "variety", "checklist"): say(f"D2 {u} alone", np.mean([auc(y, b.score(z, u, c)) for z in Z]))
    tw = np.array([sum(len(ss.flat(s)) for s in k["stories"].values()) for k in clean], float); say("D2 total words alone", auc(y[ok], tw[ok])); say("D2 age alone", auc(y[ok], b.age[c][ok]))
    sex = np.array([k.get("sex") == "female" for k in clean], float); say("D2 sex alone (boys as concern)", auc(y[ok], sex[ok]))
    say("D3 T3 minus T2", np.mean([auc(y, b.score(z, "T3", c)) - auc(y, b.score(z, "T2", c)) for z in Z])); yr = b.age[c] // 12
    say("D4 pairs of the same age-year only", np.mean([same_year_auc(y[ok], s[ok], yr[ok]) for s in S]))
    use = VERSIONS[pick]; typ = [i for i in ok if not y[i]]; sli = [i for i in ok if y[i]]; H = np.full((200, len(clean)), np.nan); FL = H.copy(); BF = []; AU = []
    for r in range(200):
        held = np.concatenate([rng.choice([i for i in typ if yr[i] == a], 5, replace=False) for a in sorted(set(yr[typ]))]); place = ss.setup([clean[i] for i in typ if i not in set(held)], use=use, seed=r)
        for i in list(held) + sli: H[r, i], _, f = ss.score(clean[i], place); FL[r, i] = np.nan if f is None else f
        t = np.concatenate([held, sli]); AU.append(auc(y[t], H[r, t])); BF.append([np.nan if (f := ss.score(k, place)[2]) is None else float(f) for k in bil])
    m, fl, bf = np.nanmean(H, 0), np.nanmean(FL, 0), np.nanmean(BF, 0); typ, sli = np.array(typ), np.array(sli); bo = [auc(y[t], m[t]) for t in (np.concatenate([rng.choice(typ, len(typ)), rng.choice(sli, len(sli))]) for _ in range(2000))]; same = np.mean(AU)
    say("D5 AUC, setup typed by the same people", same, *ci(bo), "the result depended on who typed the setup stories" if won and same < .70 else "")
    for n, v, raw in (("impaired children caught at the tool's own line", fl[sli], FL[:, sli]), ("typical children flagged (about 20% by design)", fl[typ], FL[:, typ]), (f"typical bilingual children flagged (n={len(bil)})", bf, np.array(BF))):
        say("D5 " + n, np.nanmean(v), *ci([np.nanmean(rng.choice(v, len(v))) for _ in range(2000)]), "5-95% of setups {:.0%} to {:.0%}".format(*np.nanpercentile(np.nanmean(raw, 1), [5, 95])))
    say("D6 too little speech counted as most concerning", primary(pool, clean, pick, 200, True)[3].mean())
    for n, o in (("lines before picture 1 kept", dict(skip_before_g=False)), ("marked repeats kept", dict(keep_repeats=True))): p2, c2 = reread(**o); say("D6 " + n, primary(p2, c2, pick, 200)[3].mean())
    return pd.DataFrame(out)

def rehearse():
    """The whole Russian script on typical Dutch children with made-up labels. The numbers mean nothing."""
    def get(**o):
        d = bisli("Mono-Dutch", **o); r = np.random.default_rng(1); old = [k for k in d if 84 <= k["age"] < 108]; pool = [k for k in d if not 84 <= k["age"] < 108]
        for k in pool: k["stratum"] = min(max(int(k["age"] // 12), 4), 6)
        for k, l in zip(old, r.permutation([0, 1] * len(old))[:len(old)]): k["y"] = int(l)
        return d, pool, old
    d, pool, old = get(); global N_SETUP; N_SETUP = 45; run_b("T3", pool, old, d, old[:15], lambda **o: get(**o)[1:], 60, 60); run_b("T2", pool, old, d, old[:15], lambda **o: get(**o)[1:], 20, 20)

def unseal():
    git = lambda *x: subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    for f in (STARTED, RESULT):
        if os.path.exists(f): sys.exit(f"STOP: {os.path.basename(f)} exists. This test runs once.")
    if git("status", "--porcelain", "--", "src", "docs/PLAN_STORY_SCREEN.md", CHOICE) or not git("ls-files", CHOICE) or not git("ls-files", "docs/PLAN_STORY_SCREEN.md"): sys.exit("STOP: commit the plan, the code and the choice first.")
    if git("rev-parse", "HEAD") != git("rev-parse", "@{u}"): sys.exit("STOP: push the commit first.")
    json.dump(dict(commit=git("rev-parse", "HEAD"), started=datetime.datetime.now(datetime.timezone.utc).isoformat()), open(STARTED, "w"))
    pick = json.load(open(CHOICE))["version"]; k, pool, clean, bil = russian(); long = lambda x: any(len(ss.flat(s)) >= ss.MIN_WORDS for s in x["stories"].values())
    run_b(pick, pool, clean, k, [x for x in bil if x["same"] and 84 <= x["age"] < 108 and long(x)], lambda **o: russian(**o)[1:3]).round(4).to_csv(RESULT, index=False)

if __name__ == "__main__":
    a = set(sys.argv[1:])
    if "--check" in a: sys.exit(0 if check() else 1)
    elif "--rehearse" in a: rehearse()
    elif "--stage-a" in a: stage_a()
    elif "--unseal-russian" in a: unseal()
    else: print("use --check, --rehearse, --stage-a or --unseal-russian")
