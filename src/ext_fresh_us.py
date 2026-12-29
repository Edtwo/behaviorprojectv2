#!/usr/bin/env python3
# FirstWords - two locked tests on US children never scored before (LDbase, ALPS project). Code written by Claude.
# Plan: docs/PLAN_FRESH_US.md. Totals only: never prints a child's words, ID or birthdate.
#   --check   sizes and bug tests with made-up labels        --run   the real thing, once (stops if results exist)
import os, sys, re, csv, glob, struct, collections, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); os.chdir(ROOT)
import numpy as np, pandas as pd
import stage2_level_estimator as s2, stage3_delay_classifier as s3, ext_crosscorpus as cc, ext_fairness_ethnicity as ef
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from sklearn.metrics import roc_auc_score as auc
D = "data/ldbase"; OUT = "results/fresh_us.csv"; MARK = 0.75; csv.field_size_limit(10**8)
FILL = {"uh", "uhm", "um", "ehm", "eh", "hm", "mm", "mhm", "uhu"}
CORE = ["mluw", "mattr50", "age"]; PS = ["aux", "sconj", "cconj", "det", "pron", "adp", "adj", "adv"]; GRAM = [f"g{j}" for j in range(9)]; FULL = CORE + GRAM

# ---------------------------------------------------------------- transcripts already used (ENNI = the borrowed model)
def chi(path):
    """[(clean words, %mor items)] for each child line."""
    t = re.sub(r"\n\t", " ", open(path, encoding="utf-8", errors="ignore").read()); out = []; w = None
    for l in t.split("\n"):
        if l.startswith("*"):
            w = None
            if not l.startswith("*CHI:"): continue
            s = re.sub(r"\x15[^\x15]*\x15", " ", l[5:]); s = re.sub(r"<[^<>]*>\s*\[/+\??\]", " ", s); s = re.sub(r"\S+\s*\[/+\??\]", " ", s)
            s = re.sub(r"\[[^\]]*\]", " ", s).replace("<", " ").replace(">", " "); w = []
            for x in s.split():
                if x.startswith(("&", "0", "+", "(.")) or re.match(r"^\(?\d", x): continue
                x = re.sub(r"@\S*$", "", x).replace("(", "").replace(")", ""); x = "".join(c for c in x if c.isalpha() or c in "'-").lower().strip("'-")
                if x and x not in ("xxx", "yyy", "www"): w.append(x)
            if w: out.append([w, None])
        elif l.startswith("%mor:") and w: out[-1][1] = [x for x in l[5:].split() if "|" in x and not x.startswith("cm|")]
    return out
def learn(files):
    cnt, fin = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for L in files:
        for w, m in L:
            if m and len(m) == len(w):
                for a, b in zip(w, m):
                    p = re.split(r"[~$]", b); k = p[0].split("|")[0]; cnt[a][k] += 1
                    if k in ("verb", "aux") or len(p) > 1: fin[a]["Fin" in b] += 1
    return {x: c.most_common(1)[0][0] for x, c in cnt.items()}, {x: c[True] > c[False] for x, c in fin.items()}
def grammar(w, LEX, FIN):
    g = [LEX.get(x) for x in w]; v = [x for x, k in zip(w, g) if k in ("verb", "aux")]
    return dict(zip(GRAM, [100 * g.count(k) / len(w) for k in PS] + [np.mean([FIN.get(x, False) for x in v]) if v else 0]))
def old_children():
    e = s3.load_enni(); E = {r.file: chi("data/childes/" + r.file) for r in e.itertuples()}
    G = [chi(f) for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)]; LEX, FIN = learn(list(E.values()) + G); rows = []
    for r in e.itertuples():
        u = [[x for x in w if x not in FILL] for w, _ in E[r.file]]; u = [x for x in u if x]; w = [x for q in u for x in q]
        rows.append(dict(cid=str(r.child_id), y=int(r.y), age=float(r.age_months), mluw=len(w) / len(u), mattr50=s2.mattr(w), **grammar(w, LEX, FIN)))
    return pd.DataFrame(rows), LEX, FIN

# ---------------------------------------------------------------- the new children
def read_sav(path):
    b = open(path, "rb").read(); bias = struct.unpack("<d", b[84:92])[0]; p = 176; V = []; I = lambda q: struct.unpack("<i", b[q:q+4])[0]; long = {}
    while I(p) == 2:
        t, hl, nm = I(p+4), I(p+8), I(p+12); name = b[p+24:p+32].decode("latin1").strip(); p += 32
        if hl: p += 4 + (I(p) + 3) // 4 * 4
        p += 8 * abs(nm); V.append((name, t))
    while I(p) != 999:
        r = I(p)
        if r == 3:
            m = I(p+4); p += 8
            for _ in range(m): p += 8 + (b[p+8] + 8) // 8 * 8
        elif r == 4: p += 8 + 4 * I(p+4)
        elif r == 6: p += 8 + 80 * I(p+4)
        else:
            sub, sz, ct = I(p+4), I(p+8), I(p+12)
            if sub == 13: long = dict(x.split("=", 1) for x in b[p+16:p+16+sz*ct].decode("utf-8", "replace").split("\t") if "=" in x)
            p += 16 + sz * ct
    p += 8; buf = []; out = []
    while p + 8 <= len(b):
        codes = b[p:p+8]; p += 8
        for c in codes:
            if c == 0: continue
            if c == 252: return out
            if c == 253: buf.append(b[p:p+8]); p += 8
            else: buf.append(b" " * 8 if c == 254 else None if c == 255 else struct.pack("<d", c - bias))
            if len(buf) == len(V):
                d = {}; i = 0
                while i < len(V):
                    n, t = V[i]; k = 1 if t == 0 else (t + 7) // 8
                    d[long.get(n, n)] = (None if buf[i] is None else struct.unpack("<d", buf[i])[0]) if t == 0 else b"".join(x or b"" for x in buf[i:i+k]).decode("utf-8", "replace").strip(); i += k
                out.append(d); buf = []
    return out
def key(s): return re.sub(r"[^a-z0-9]+", "_", re.sub(r"\.(txt|slt|docx?|rtf)$", "", str(s).strip().lower())).strip("_")
def words(t):
    t = re.sub(r"\([^()]*\)", " ", t.replace("\x92", "'").replace("\u2019", "'")); out = []
    for x in t.split():
        x = "".join(c for c in x if c.isalpha() or c in "'-").lower().strip("'-")
        if x and not re.fullmatch(r"x+", x) and x not in FILL: out.append(x)
    return out
def new_children(LEX, FIN):
    sav = [r for r in read_sav(f"{D}/ajslp_analysis.sav") if r["Register"] == "Narrative" and r["ChildID"]]; cid = lambda s: str(s).split(".")[0].strip()
    code = lambda f: f.split("_")[2] if f.count("_") >= 4 else None; seen = collections.defaultdict(set)     # test.csv lists each story code next to its child
    S = collections.defaultdict(list); [S[cid(r["ChildID"])].append(r) for r in sav]
    T = collections.defaultdict(dict); score = collections.defaultdict(set); lost = total = 0
    for n in ("test", "training"):
        R = csv.reader(open(f"{D}/{n}.csv", encoding="utf-8-sig", errors="replace")); h = next(R); fi = [i for i, c in enumerate(h) if c == "Filename"]
        for x in R:
            r = dict(zip(h, x)); total += 1; f = [key(x[i]) for i in fi if x[i]]; k = code(f[0]) if f else None; c = r.get("Child ID#", "").strip()
            if c and k: seen[k].add(c)
            if not c and k and len(seen[k]) == 1: c = next(iter(seen[k]))
            if c not in S: lost += 1; continue
            T[c][f[0] if f else f"{n}{total}"] = r["Text"]
            if re.fullmatch(r"\d+(\.\d+)?", r["wjiv_oral_ss"]): score[c].add(float(r["wjiv_oral_ss"]))
    yes = lambda v: {"yes": 1, "no": 0, "no+": 0}.get(str(v).strip().lower()); one = lambda R, c, f=lambda v: v: (lambda s: s.pop() if len(s) == 1 else None)({f(r[c]) for r in R} - {None, "", "---"}); rows = []
    for c, R in S.items():
        w = [x for k in sorted(T[c]) for x in words(T[c][k])]; ok = [r for r in R if r["MLUw.A"] and r["NTW.A"]]
        if len(w) < 50 or not ok: continue
        rows.append(dict(cid=c, age=np.median([r["AgeinMonths"] for r in R if r["AgeinMonths"]] or [np.nan]), mluw=sum(r["NTW.A"] for r in ok) / sum(r["NTW.A"] / r["MLUw.A"] for r in ok), mattr50=s2.mattr(w), nw=len(w),
            home=one(R, "Primarylanguagespokenathome"), best=one(R, "Languagemostcomfortablyspoken"), iep=one(R, "IEP", yes), worry=one(R, "Languageabilityconcerns", yes), eth=one(R, "Ethnicity_new"),
            oral=score[c].copy().pop() if len(score[c]) == 1 else np.nan, **grammar(w, LEX, FIN)))
    d = pd.DataFrame(rows); print(f"stories {total}, not linked to a child {lost}; children with text and sentence length {len(d)}")
    d = d[(d.home == "English") & (d.best == "English") & d.age.between(60, 119)].reset_index(drop=True); print("English speaking, 60 to 119 months:", len(d), "| words per child, median", int(d.nw.median()))
    low, flag, none = d.oral <= 85, (d.iep == 1) | (d.worry == 1), (d.iep == 0) & (d.worry == 0)
    d["y"] = np.where(low & flag, 1, np.where((d.oral > 85) & none, 0, -1)); d["y_owner"] = np.where((d.iep == 1) & (d.worry == 1), 1, np.where(none, 0, -1))
    d["y_score85"] = np.where(d.oral.isna(), -1, low.astype(int)); d["y_score81"] = np.where(d.oral.isna(), -1, (d.oral <= 81).astype(int)); return d

# ---------------------------------------------------------------- the tests
mk = lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=5000))
def local(d, cols, reps=10):
    s = np.zeros(len(d))
    for sd in range(reps):
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=sd).split(d, d.y): s[te] += mk().fit(d.iloc[tr][cols], d.y.iloc[tr]).decision_function(d.iloc[te][cols]) / reps
    return s
def four(E, d, reps=10): return np.column_stack([local(d, CORE, reps), local(d, FULL, reps), mk().fit(E[CORE], E.y).decision_function(d[CORE]), mk().fit(E[FULL], E.y).decision_function(d[FULL])])
extra = lambda a: (a[1] - a[3]) - (a[0] - a[2])
def numbers(y, X, B=2000):
    f = lambda i: (lambda a: a + [a[1] - a[0], a[3] - a[2], extra(a)])([auc(y[i], X[i, k]) for k in range(4)]); r = np.random.default_rng(0); q = []
    while len(q) < B:
        i = r.integers(0, len(y), len(y))
        if 0 < y[i].sum() < len(i): q.append(f(i))
    return f(np.arange(len(y))), np.percentile(q, [2.5, 97.5], axis=0)
NAMES = ["local core", "local core+grammar", "borrowed core", "borrowed core+grammar", "grammar gain, local", "grammar gain, borrowed", "extra loss from borrowing grammar"]

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""; assert mode in ("--check", "--run"), "use --check or --run"
    if mode == "--run" and os.path.exists(OUT): sys.exit("Already run once. See " + OUT)
    E, LEX, FIN = old_children(); d = new_children(LEX, FIN); t = d[d.y >= 0].reset_index(drop=True)
    print("Canadian children:", len(E), "| word list:", len(LEX), "| tested:", len(t), f"({(t.y == 1).sum()} language problem, {(t.y == 0).sum()} typical) | other group definitions:", {c: (int((d[c] == 1).sum()), int((d[c] == 0).sum())) for c in ("y_owner", "y_score85", "y_score81")})
    if mode == "--check":
        print("all children together, no groups: sentence length median", round(d.mluw.median(), 2), "(Canada", round(E.mluw.median(), 2), ") variety", round(d.mattr50.median(), 3), "(Canada", round(E.mattr50.median(), 3), ") missing values", int(d[FULL].isna().sum().sum()))
        r = np.random.default_rng(1); q = []
        for _ in range(12): z = t.copy(); z["y"] = r.permutation(z.y); X = four(E, z, 1); q.append([auc(z.y, X[:, k]) for k in range(4)])
        print("made-up labels, want about 0.5:", np.mean(q, 0).round(3)); z = t.copy(); z["y"] = (z.mluw - .05 * z.age + r.normal(0, .6, len(z)) < np.quantile(z.mluw - .05 * z.age, .15)).astype(int); print("made-up short-sentence problem, want well above 0.5:", [round(auc(z.y, v), 2) for v in four(E, z, 1).T]); sys.exit()
    y = t.y.to_numpy(); X = four(E, t); p, q = numbers(y, X); rows = [("test", n, len(y), int(y.sum()), a, lo, hi) for n, a, lo, hi in zip(NAMES, p, *q)]
    print("\n" + "\n".join(f"  {n:36s} {a:+.3f} [{lo:+.3f}, {hi:+.3f}]" for _, n, _, _, a, lo, hi in rows))
    print(f"\nTEST 1, borrowed core AUC {p[2]:.3f}, mark {MARK}: {'PASS' if p[2] >= MARK else 'FAIL'}\nTEST 2, extra loss {p[6]:+.3f}, interval must leave out 0: {'PASS' if q[0][6] > 0 else 'FAIL'}\n\nDescriptions, no verdict")
    for c in ("y_owner", "y_score85", "y_score81"):
        o = d[d[c] >= 0].reset_index(drop=True); o["y"] = o[c]; a, b = numbers(o.y.to_numpy(), four(E, o, 3), 500); rows += [(c, n, len(o), int(o.y.sum()), x, lo, hi) for n, x, lo, hi in zip(NAMES, a, *b)]
        print(f"  {c} ({int(o.y.sum())} of {len(o)}): borrowed core {a[2]:.3f} [{b[0][2]:.2f}, {b[1][2]:.2f}], extra loss {a[6]:+.3f} [{b[0][6]:+.3f}, {b[1][6]:+.3f}]")
    o = np.zeros(len(E))
    for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(E, E.y, E.cid): o[te] = mk().fit(E.iloc[tr][CORE], E.y.iloc[tr]).decision_function(E.iloc[te][CORE])
    cut = np.quantile(o[E.y == 0], .8); s = X[:, 2]; r = np.random.default_rng(2026); typ = np.where(y == 0)[0]; sick = np.where(y == 1)[0]; Q = []; fl = np.zeros(len(y)); seen = np.zeros(len(y))
    for _ in range(1000):
        i = r.permutation(typ); su, rest = i[:60], i[60:]; c = np.quantile(s[su], .8); fl[rest] += s[rest] > c; seen[rest] += 1; z = 0
        for m in ("mluw", "mattr50"): b1, b0 = np.polyfit(t.age[su], t[m][su], 1); z = z - (t[m] - b1 * t.age - b0) / np.std(t[m][su] - b1 * t.age[su] - b0, ddof=2) / 2
        z = z.to_numpy(); k = np.quantile(z[su], .8); Q.append([(s[sick] > c).mean(), (s[rest] > c).mean(), auc(np.r_[np.ones(len(sick)), np.zeros(len(rest))], np.r_[z[sick], z[rest]]), (z[sick] > k).mean(), (z[rest] > k).mean()])
    Q = np.mean(Q, 0); print(f"  Canadian line (20% of Canadian typical flagged): caught {(s[sick] > cut).mean():.0%}, typical flagged {(s[typ] > cut).mean():.0%}\n  line reset on 60 local typical children: caught {Q[0]:.0%}, flagged {Q[1]:.0%}\n  screen set up only from those 60: AUC {Q[2]:.3f}, caught {Q[3]:.0%}, flagged {Q[4]:.0%}")
    rows += [("line", n, len(y), int(y.sum()), v, np.nan, np.nan) for n, v in (("Canadian line, caught", (s[sick] > cut).mean()), ("Canadian line, flagged", (s[typ] > cut).mean()), ("reset line, caught", Q[0]), ("reset line, flagged", Q[1]), ("set up from 60, AUC", Q[2]), ("set up from 60, caught", Q[3]), ("set up from 60, flagged", Q[4]))]
    for g, v in t[t.y == 0].groupby("eth"):
        if len(v) >= 20: x = (fl[v.index] / seen[v.index]).mean(); rows.append(("typical flagged by group, reset line", g, len(v), 0, x, np.nan, np.nan)); print(f"  typical flagged, {g}: {x:.0%} of {len(v)}")
    pd.DataFrame(rows, columns=["part", "what", "n_children", "n_problem", "value", "lo", "hi"]).round(4).to_csv(OUT, index=False); print("saved", OUT)
