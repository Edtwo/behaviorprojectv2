#!/usr/bin/env python3
# FirstWords - why does the cutoff move? The story, the tester or the typing? (ISS-42)   (code written by Claude)
# Plan written BEFORE any of these results were computed: docs/PLAN_WHY_CUTOFF_MOVES.md. Runs once.
# Prints totals only. USAGE: .venv/bin/python src/ext_why_cutoff.py
#        .venv/bin/python src/ext_why_cutoff.py --dry   (checks the data and prints expected interval widths only)
#        WHY_SMOKE=1 ...  bug test: every label scrambled (diagnoses, testers, typists, stories), results meaningless
import os, sys, re, glob, hashlib, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.stats import chi2, f_oneway, chi2_contingency, spearmanr
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score
import stage3_delay_classifier as s3, stage2_level_estimator as s2, export_web_model as ew
import ext_crosscorpus as cc, ext_fairness_ethnicity as ef, ext_operating_point as op, ext_auto_sentences as au

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results")
SMOKE = os.environ.get("WHY_SMOKE") == "1"
OUT = os.path.join(RES, "why_cutoff.csv") if not SMOKE else "/private/tmp/claude-501/s/660819660125/scratchpad/why_smoke.csv"
K, MIN_GROUP, NPERM, NBOOT, TTR_WORDS = 5, 15, (10000 if not SMOKE else 30), (2000 if not SMOKE else 50), 25
STORIES = ("McDonalds", "LateForSchool", "Aliens"); SHORT = dict(McDonalds="McDonald's", LateForSchool="Late for School", Aliens="Aliens")
lr, rng = op.lr, np.random.default_rng(2026)
SG = lambda seed=0: StratifiedGroupKFold(5, shuffle=True, random_state=seed)

# ------------------------------------------------------------------ reading transcripts
def utts(text): return [u for u in ew.cha_utterances(text) if u]
def mlu(u): return float(np.mean([len(s) for s in u]))
def ttr(u, n=TTR_WORDS): w = [x for s in u for x in s][:n]; return len(set(w)) / len(w)
def header(t, pat):
    m = re.search(pat, t, re.M); return m[1].strip() if m else None

def story_name(g):
    g = g.lower(); return "McDonalds" if "mcdon" in g else "LateForSchool" if "late" in g else "Aliens" if "alien" in g else None

def stories(text):
    """Split one Gillam transcript at its @G: lines; returns {story: [utterances]}."""
    chunks, cur = {}, None
    for line in text.splitlines():
        if line.startswith("@G:"): cur = story_name(line[3:]); chunks.setdefault(cur, []); continue
        if cur and line[:1] in ("*", "%", "\t"): chunks[cur].append(line)
    return {k: utts("\n".join(v)) for k, v in chunks.items() if k}

# ------------------------------------------------------------------ the screen and its cutoff
def oof(X, y, g):
    p = np.zeros(len(y))
    for tr, te in SG().split(X, y, g): p[te] = lr().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return p

def screen(X, y, g):
    """Model trained on all ENNI + the board's cutoff (catch 90%, from children the model did not see)."""
    return lr().fit(X, y), op.cutoff_for(y, oof(X, y, g))

def home_rates(X, y, g):
    """Honest home values: the cutoff is chosen inside the training folds only (as ext_operating_point.nested)."""
    flag = np.zeros(len(y), bool)
    for tr, te in SG().split(X, y, g):
        inner = np.zeros(len(tr))
        for a, b in SG(1).split(X[tr], y[tr], g[tr]): inner[b] = lr().fit(X[tr][a], y[tr][a]).predict_proba(X[tr][b])[:, 1]
        flag[te] = lr().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1] >= op.cutoff_for(y[tr], inner)
    return flag[y == 1].mean(), flag[y == 0].mean()

def boot_groups(y, n=NBOOT):
    """Resample children within each group (keeps the number of impaired children fixed)."""
    i0, i1 = np.where(y == 0)[0], np.where(y == 1)[0]
    return [np.r_[rng.choice(i0, len(i0)), rng.choice(i1, len(i1))] for _ in range(n)]

def p_boot(d):
    d = np.asarray(d); return float(min(1, 2 * min((d >= 0).mean(), (d <= 0).mean()) + 1 / len(d)))

def cochran_q(F):
    """F: children x conditions, 0/1. Returns Q, p."""
    k, C, R = F.shape[1], F.sum(0), F.sum(1); N = F.sum(); den = k * N - (R ** 2).sum()
    q = (k - 1) * (k * (C ** 2).sum() - N ** 2) / den if den else 0.0; return q, float(chi2.sf(q, k - 1))

def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o): run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return adj

def group_test(score, lab, flag, strata=None):
    """Share of age-adjusted score variation explained by `lab`, vs random shuffles of `lab` (within strata if given)."""
    lab = np.asarray(lab); s = np.asarray(score, float)
    if strata is not None: s = s - pd.Series(s).groupby(np.asarray(strata)).transform("mean").to_numpy()
    def stat(l): m = pd.Series(s).groupby(l).transform("mean").to_numpy(); return ((m - s.mean()) ** 2).sum() / ((s - s.mean()) ** 2).sum()
    obs, n = stat(lab), 0
    for _ in range(NPERM):
        if strata is None: l = rng.permutation(lab)
        else:
            l = lab.copy()
            for st in np.unique(strata): i = np.where(np.asarray(strata) == st)[0]; l[i] = rng.permutation(l[i])
        n += stat(l) >= obs
    fa = pd.Series(flag).groupby(lab).mean()
    return obs, (n + 1) / (NPERM + 1), fa

# ------------------------------------------------------------------ main
def main():
    dry = "--dry" in sys.argv
    if os.path.exists(OUT) and not dry: raise SystemExit(f"{OUT} exists: this test was already run. The plan says once.")

    # ENNI (home): whole transcripts and their first K sentences
    e = s3.load_enni().reset_index(drop=True); Ue = [utts(open(os.path.join(ROOT, "data", "childes", f), encoding="utf-8", errors="ignore").read()) for f in e.file]
    keep = [i for i, u in enumerate(Ue) if sum(map(len, u)) > 50 and len(u) >= K]; e = e.iloc[keep].reset_index(drop=True); Ue = [Ue[i] for i in keep]
    ye, ge, ae = e.y.to_numpy(), e.child_id.to_numpy(), e.age_months.to_numpy()

    # Gillam: whole transcripts, the three stories, header fields
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["age_months"]).reset_index(drop=True)
    T = {b: open(files[b], encoding="utf-8", errors="ignore").read() for b in g.file}
    Ug = [utts(T[b]) for b in g.file]; Sg = [stories(T[b]) for b in g.file]
    g["examiner"] = [header(T[b], r"^@Comment:\s*Examiner\s*=?\s*(.*)$") for b in g.file]
    g["typist"] = [header(T[b], r"^@Transcriber:\s*(.*)$") for b in g.file]
    g["grade"] = [header(T[b], r"^@Comment:\s*Grade\s*=?\s*(.*)$") for b in g.file]
    g["eth"] = [ef.ethnicity(files[b]) for b in g.file]
    for c in ("examiner", "typist"): g[c] = g[c].map(lambda v: None if not v else c[0].upper() + hashlib.md5(v.lower().encode()).hexdigest()[:4])   # codes, never names
    yg, ag = (g.group == "SLI").to_numpy().astype(int), g.age_months.to_numpy()
    if SMOKE:
        yg = rng.permutation(yg); g["examiner"], g["typist"] = rng.permutation(g.examiner.to_numpy()), rng.permutation(g.typist.to_numpy())
        Sg = [dict(zip(STORIES, [[s.get(k, []) for k in STORIES][j] for j in rng.permutation(3)])) for s in Sg]
        print("SMOKE TEST: all labels scrambled; nothing below means anything")
    whole = np.array([sum(map(len, u)) > 50 for u in Ug])
    elig = np.array([all(len(s.get(k, [])) >= K for k in STORIES) for s in Sg])
    elig2 = elig & np.array([all(sum(map(len, s[k])) >= TTR_WORDS for k in STORIES) if all(k in s for k in STORIES) else False for s in Sg])
    td = yg == 0
    print(f"ENNI {len(ye)} transcripts ({ye.sum()} impaired) | Gillam {len(yg)} children ({yg.sum()} impaired)")
    print(f"Story test: {elig.sum()} children with >= {K} sentences in every story ({(elig & td).sum()} typical, {(elig & ~td).sum()} impaired)")
    w = lambda n: 1.96 * np.sqrt(.25 / max(n, 1))
    print(f"Expected 95% interval half-widths (worst case): false alarms in one story +-{w((elig & td).sum()):.0%}, share caught +-{w((elig & ~td).sum()):.0%}")
    for c in ("examiner", "typist"):
        v = g[td & whole][c].value_counts(); v = v[v >= MIN_GROUP]
        print(f"{c}s with >= {MIN_GROUP} typical children: {len(v)} ({v.sum()} children; per-group false-alarm interval +-{w(v.min()):.0%} to +-{w(v.max()):.0%})")
    if dry: return

    rows, P = [], {}
    # ================= T1 / T2: the same children, three stories, first K sentences each =================
    Xe5 = np.c_[[mlu(u[:K]) for u in Ue], ae]; m5, c5 = screen(Xe5, ye, ge); hc5, hf5 = home_rates(Xe5, ye, ge)
    I = np.where(elig)[0]; ys = yg[I]
    ps = {k: m5.predict_proba(np.c_[[mlu(Sg[i][k][:K]) for i in I], ag[I]])[:, 1] for k in STORIES}
    fl = {k: ps[k] >= c5 for k in STORIES}
    print(f"\nHOME (ENNI, first {K} sentences, sentence-length screen): caught {hc5:.0%}, false alarms {hf5:.0%}")
    print("T1/T2  Gillam, same children, first 5 sentences of each story:")
    for k in STORIES: print(f"  {SHORT[k]:16s} caught {fl[k][ys==1].mean():.0%}  false alarms {fl[k][ys==0].mean():.0%}  sorting (AUC) {roc_auc_score(ys, ps[k]):.3f}")
    F = np.c_[[fl[k][ys == 0] for k in STORIES]].T.astype(int); q, pq = cochran_q(F); fa = F.mean(0); gap = fa.max() - fa.min()
    B = boot_groups(ys); pair = {}
    for a, b in ((0, 1), (0, 2), (1, 2)):
        d = [fl[STORIES[a]][s][ys[s] == 0].mean() - fl[STORIES[b]][s][ys[s] == 0].mean() for s in B]; pair[(a, b)] = np.percentile(d, [2.5, 97.5])
        print(f"    false alarms {SHORT[STORIES[a]]} minus {SHORT[STORIES[b]]}: {fa[a]-fa[b]:+.0%} [{pair[(a,b)][0]:+.0%}, {pair[(a,b)][1]:+.0%}]")
    print(f"  T1 Cochran's Q = {q:.1f}, p = {pq:.4f}; largest gap between stories {gap:.0%}"); P["T1"] = pq
    dist = lambda f, s: abs(f[s][ys[s] == 0].mean() - hf5)      # calibration: typical children flagged vs home (changed after the scrambled bug test)
    allI = np.arange(len(ys)); dd = {k: dist(fl[k], allI) for k in STORIES}
    diffs = {o: [dist(fl["LateForSchool"], s) - dist(fl[o], s) for s in B] for o in ("McDonalds", "Aliens")}
    print("  T2 distance from home (gap in typical children flagged): " + ", ".join(f"{SHORT[k]} {dd[k]:.2f}" for k in STORIES))
    for o, d in diffs.items(): lo, hi = np.percentile(d, [2.5, 97.5]); print(f"     Late for School minus {SHORT[o]}: {dd['LateForSchool']-dd[o]:+.2f} [{lo:+.2f}, {hi:+.2f}]")
    P["T2"] = max(p_boot(diffs["McDonalds"]), p_boot(diffs["Aliens"]))
    t2_ok = all(np.percentile(d, 97.5) < 0 for d in diffs.values())
    rows += [dict(test="T1", what="false alarms differ by story (same children)", effect=gap, p=pq, extra=";".join(f"{SHORT[k]}={fa[j]:.3f}" for j, k in enumerate(STORIES))),
             dict(test="T2", what="Late for School closest to home", effect=dd["LateForSchool"] - min(dd["McDonalds"], dd["Aliens"]), p=P["T2"], extra=";".join(f"{SHORT[k]}={dd[k]:.3f}" for k in STORIES))]

    # descriptive: secondary screen with vocabulary, reliability, tiredness
    I2 = np.where(elig2)[0]; ys2 = yg[I2]; Xe5v = np.c_[[mlu(u[:K]) for u in Ue], [ttr(u) for u in Ue], ae]; m5v, c5v = screen(Xe5v, ye, ge); hc, hf = home_rates(Xe5v, ye, ge)
    print(f"  secondary screen with vocabulary (first {TTR_WORDS} words; {len(I2)} children; home caught {hc:.0%}, false alarms {hf:.0%}):")
    for k in STORIES:
        p = m5v.predict_proba(np.c_[[mlu(Sg[i][k][:K]) for i in I2], [ttr(Sg[i][k]) for i in I2], ag[I2]])[:, 1]
        print(f"    {SHORT[k]:16s} caught {(p[ys2==1]>=c5v).mean():.0%}  false alarms {(p[ys2==0]>=c5v).mean():.0%}  AUC {roc_auc_score(ys2, p):.3f}")
    print("  reliability inside the trained ages (Spearman, same child, two stories): " + ", ".join(f"{SHORT[STORIES[a]]}-{SHORT[STORIES[b]]} {spearmanr(ps[STORIES[a]], ps[STORIES[b]])[0]:.2f}" for a, b in ((0, 1), (0, 2), (1, 2))))
    J = [i for i in np.where(td & whole)[0] if len(Ug[i]) >= 10]; half = np.array([mlu(Ug[i][len(Ug[i]) // 2:]) - mlu(Ug[i][:len(Ug[i]) // 2]) for i in J])
    hb = [rng.choice(half, len(half)).mean() for _ in range(NBOOT)]
    print(f"  tiredness check, typical children: words per sentence, second half minus first half of the session {half.mean():+.2f} [{np.percentile(hb,2.5):+.2f}, {np.percentile(hb,97.5):+.2f}]")

    # ================= E / R1: tester and typist, typical children, whole transcripts =================
    Xew = np.c_[[mlu(u) for u in Ue], ae]; mw, cw = screen(Xew, ye, ge); hcw, hfw = home_rates(Xew, ye, ge)
    Xgw = np.c_[[mlu(u) for u in Ug], ag]; pw = mw.predict_proba(Xgw)[:, 1]; sw = mw.decision_function(Xgw)
    sres = sw - np.polyval(np.polyfit(ag[td & whole], sw[td & whole], 1), ag)            # age taken out (typical children)
    print(f"\nHOME (ENNI whole transcripts, sentence-length screen): caught {hcw:.0%}, false alarms {hfw:.0%}; Gillam at that cutoff: caught {(pw[(yg==1)&whole]>=cw).mean():.0%}, false alarms {(pw[td&whole]>=cw).mean():.0%}")
    res = {}
    for name, col in (("E", "examiner"), ("R1", "typist")):
        v = g[col].where(td & whole); cnt = v.value_counts(); keep = v.isin(cnt[cnt >= MIN_GROUP].index).to_numpy(); lab = v[keep].to_numpy()
        a = ag[keep]; bal_age = f_oneway(*[a[lab == l] for l in np.unique(lab)]).pvalue
        bal = {c: chi2_contingency(pd.crosstab(lab, g[c][keep].fillna("?"))).pvalue for c in ("eth", "grade")}
        obs, p, fa = group_test(sres[keep], lab, pw[keep] >= cw); res[name] = (obs, p, fa); P[name] = p
        print(f"{name} {col}s ({len(np.unique(lab))} groups, {keep.sum()} typical children): balance check p age {bal_age:.3f}, ethnicity {bal['eth']:.3f}, grade {bal['grade']:.3f}")
        print(f"   share of score variation explained {obs:.1%} (shuffle p = {p:.4f}); false alarms by {col}: lowest {fa.min():.0%}, highest {fa.max():.0%} (gap {fa.max()-fa.min():.0%})")
        rows.append(dict(test=name, what=f"{col} moves typical children's scores", effect=fa.max() - fa.min(), p=p, extra=f"share={obs:.3f};bal_age={bal_age:.3f};bal_eth={bal['eth']:.3f};bal_grade={bal['grade']:.3f}"))
    both = (td & whole & g.examiner.notna() & g.typist.notna()).to_numpy(); ex = g.examiner.where(both); ce = ex.value_counts()
    both &= ex.isin(ce[ce >= MIN_GROUP].index).to_numpy()
    obs_w, p_w, _ = group_test(sres[both], g.typist[both].to_numpy(), (pw >= cw)[both], strata=g.examiner[both].to_numpy())
    print(f"   R1 within testers ({both.sum()} typical children): typist explains {obs_w:.1%} beyond tester (shuffle p = {p_w:.4f})")

    # ================= R3: one automatic sentence rule for both labs =================
    print("\nR3 re-cutting both labs with one rule (this takes a few minutes)...", flush=True)
    Ae = au.cross_split(Ue, ye, ge); sp = au.Splitter().fit(Ue); W = np.where(whole)[0]; Ag = {i: sp.split(au.flat(Ug[i])) for i in W}
    Xer = np.c_[[mlu(u) for u in Ae], ae]; mr, cr = screen(Xer, ye, ge); hcr, hfr = home_rates(Xer, ye, ge)
    pr = mr.predict_proba(np.c_[[mlu(Ag[i]) for i in W], ag[W]])[:, 1]; yW = yg[W]; po = pw[W]
    dist_w = lambda p, c, hc_, hf_, s: abs((p[s][yW[s] == 0] >= c).mean() - hf_)      # calibration only (changed after the scrambled bug test)
    allW = np.arange(len(W)); d0, d1 = dist_w(po, cw, hcw, hfw, allW), dist_w(pr, cr, hcr, hfr, allW)
    dr = [dist_w(pr, cr, hcr, hfr, s) - dist_w(po, cw, hcw, hfw, s) for s in boot_groups(yW)]; lo, hi = np.percentile(dr, [2.5, 97.5]); P["R3"] = p_boot(dr)
    print(f"   home with one rule: caught {hcr:.0%}, false alarms {hfr:.0%}; Gillam: caught {(pr[yW==1]>=cr).mean():.0%}, false alarms {(pr[yW==0]>=cr).mean():.0%}")
    print(f"   distance from home: typed breaks {d0:.2f}, one rule {d1:.2f}, change {d1-d0:+.2f} [{lo:+.2f}, {hi:+.2f}]; Gillam sorting typed {roc_auc_score(yW, po):.3f} vs one rule {roc_auc_score(yW, pr):.3f}")
    rows.append(dict(test="R3", what="one sentence rule shrinks the cutoff gap", effect=d1 - d0, p=P["R3"], extra=f"d_typed={d0:.3f};d_rule={d1:.3f};lo={lo:.3f};hi={hi:.3f}"))

    # ================= second sample: Conti4 teens, picture story vs conversation =================
    c4 = cc.extract_corpus(os.path.join(ROOT, "data", "childes", "Conti4")); c4 = c4[c4.group.isin(["TD", "SLI"])]
    c4["key"] = c4.group + ":" + c4.child_id; tk = c4.task.str.contains("frog").map({True: "frog", False: "talk"}); c4["tk"] = tk
    wide = c4.pivot_table(index="key", columns="tk", values="mluw").dropna(); yc = wide.index.str.startswith("SLI").astype(int); kc = wide.index.to_numpy()
    if SMOKE: yc = rng.permutation(np.asarray(yc))
    agec = c4.pivot_table(index="key", columns="tk", values="age_months").reindex(wide.index).mean(1).fillna(c4.age_months.mean()).to_numpy()
    Xf, Xt = np.c_[wide.frog, agec], np.c_[wide.talk, agec]; pf, pt = np.zeros(len(yc)), np.zeros(len(yc))
    for tr, te in SG().split(Xf, yc, kc): m = lr().fit(Xf[tr], yc[tr]); pf[te], pt[te] = m.predict_proba(Xf[te])[:, 1], m.predict_proba(Xt[te])[:, 1]
    cc4 = op.cutoff_for(yc, pf); r = lambda p, s, c: (p[s][yc[s] == c] >= cc4).mean(); al = np.arange(len(yc)); Bc = boot_groups(yc)
    print(f"\nSECOND SAMPLE Conti4 ({len(yc)} teens, {yc.sum()} impaired), cutoff set on the picture story:")
    for c, n in ((1, "caught"), (0, "false alarms")):
        d = [r(pt, s, c) - r(pf, s, c) for s in Bc]; print(f"   {n:13s} picture story {r(pf, al, c):.0%}, conversation {r(pt, al, c):.0%}, change {r(pt,al,c)-r(pf,al,c):+.0%} [{np.percentile(d,2.5):+.0%}, {np.percentile(d,97.5):+.0%}]")
    rows.append(dict(test="Conti4", what="cutoff from picture story applied to conversation", effect=r(pt, al, 0) - r(pf, al, 0), p=np.nan, extra=f"caught_frog={r(pf,al,1):.3f};caught_talk={r(pt,al,1):.3f}"))

    # ================= verdicts (Holm across T1, T2, E, R1, R3) =================
    names = ["T1", "T2", "E", "R1", "R3"]; adj = dict(zip(names, holm([P[n] for n in names])))
    ok = dict(T1=adj["T1"] < .05 and gap >= .10, T2=adj["T2"] < .05 and t2_ok,
              E=adj["E"] < .05 and (res["E"][2].max() - res["E"][2].min()) >= .15,
              R1=adj["R1"] < .05 and (res["R1"][2].max() - res["R1"][2].min()) >= .15 and p_w < .05,
              R3=adj["R3"] < .05 and (d1 - d0) <= -.05 and hi < 0)
    print("\nVERDICTS (Holm-adjusted p):")
    for n in names: print(f"  {n:3s} {'YES' if ok[n] else 'NO ':3s}  p = {adj[n]:.4f}")
    for row in rows:
        if row["test"] in adj: row.update(p_holm=adj[row["test"]], verdict="YES" if ok[row["test"]] else "NO")
    pd.DataFrame(rows).to_csv(OUT, index=False); print("\nwrote", os.path.relpath(OUT, ROOT))

if __name__ == "__main__":
    main()
