#!/usr/bin/env python3
# FirstWords - the story or its place in the session? One story or several? (ISS-43)   (code written by Claude)
# Plan written BEFORE any of these results were computed: docs/PLAN_STORY_OR_POSITION.md. Runs once. Totals only.
# USAGE: .venv/bin/python src/ext_story_or_position.py
#        WHY_SMOKE=1 .venv/bin/python src/ext_story_or_position.py   bug test, every label scrambled (meaningless)
import os, sys, glob, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score
import stage3_delay_classifier as s3, ext_operating_point as op, ext_why_cutoff as w, ext_crosscorpus as cc, ext_fairness_ethnicity as ef

SMOKE = os.environ.get("WHY_SMOKE") == "1"
OUT = os.path.join(w.RES, "story_position.csv") if not SMOKE else "/private/tmp/claude-501/s/660819660125/scratchpad/story_smoke.csv"
K, NPERM, NBOOT = 5, (10000 if not SMOKE else 30), (2000 if not SMOKE else 50)
ST = ("A1", "A2", "A3", "B1", "B2", "B3"); ORDERS = {"A": ST, "B": ("B1", "B2", "B3", "A1", "A2", "A3")}
rng = np.random.default_rng(43); lr = op.lr
SG = lambda seed=0: StratifiedGroupKFold(5, shuffle=True, random_state=seed)

def enni_stories(text):
    chunks, seq, cur = {}, [], None
    for line in text.splitlines():
        if line.startswith("@G:"): cur = line[3:].strip(); seq.append(cur); chunks.setdefault(cur, []); continue
        if cur and line[:1] in ("*", "%", "\t"): chunks[cur].append(line)
    return tuple(seq), {k: w.utts("\n".join(v)) for k, v in chunks.items()}

def crossfit(rows_X, rows_y, rows_child, child_y, children, cutoff=False):
    """Scores for every row from a screen that never saw that row's child. Optional board-rule cutoff per fold."""
    p, flag = np.zeros(len(rows_y)), np.zeros(len(rows_y), bool); cy = np.array([child_y[c] for c in children])
    for tr, te in SG().split(cy, cy, children):
        a, b = np.isin(rows_child, children[tr]), np.isin(rows_child, children[te]); m = lr().fit(rows_X[a], rows_y[a]); p[b] = m.decision_function(rows_X[b])
        if cutoff:
            inner = np.zeros(a.sum()); Xa, ya, ga = rows_X[a], rows_y[a], rows_child[a]
            for i, j in SG(1).split(Xa, ya, ga): inner[j] = lr().fit(Xa[i], ya[i]).decision_function(Xa[j])
            flag[b] = p[b] >= op.cutoff_for(ya, inner)
    return p, flag

def fe_effects(y, child, story, pos):
    """Linear model y = child + story + position, child means removed. Returns story and position effects (first = 0)."""
    D = np.c_[[(story == s).astype(float) for s in ST[1:]] + [(pos == k).astype(float) for k in range(2, 7)]].T
    dm = lambda M: M - pd.DataFrame(M).groupby(child).transform("mean").to_numpy()
    b = np.linalg.lstsq(dm(D), dm(y[:, None]).ravel(), rcond=None)[0]; return np.r_[0, b[:5]], np.r_[0, b[5:]]

rng_ = lambda v: float(v.max() - v.min())
def lang(D):
    """Words per sentence with age taken out (age is the same in both samples of a child, so it would inflate consistency).
    Changed after the scrambled bug test, before any real run."""
    return D.mlu.to_numpy() - np.polyval(np.polyfit(D.age.to_numpy(), D.mlu.to_numpy(), 1), D.age.to_numpy())

def main():
    if os.path.exists(OUT): raise SystemExit(f"{OUT} exists: this test was already run. The plan says once.")
    e = s3.load_enni().sort_values("file").reset_index(drop=True); rows = []
    for r in e.itertuples():
        seq, S = enni_stories(open(os.path.join(w.ROOT, "data", "childes", r.file), encoding="utf-8", errors="ignore").read())
        o = "A" if seq == ORDERS["A"] else "B" if seq == ORDERS["B"] else None
        if o: rows.append(dict(child=r.child_id, y=int(r.y), age=r.age_months, order=o, S=S))
    d = pd.DataFrame(rows).drop_duplicates("child").reset_index(drop=True)
    if SMOKE:
        d["y"] = rng.permutation(d.y.to_numpy()); d["order"] = rng.permutation(d.order.to_numpy())
        d["S"] = [dict(zip(ST, [s[k] for k in rng.permutation(ST)])) for s in d.S]; print("SMOKE TEST: labels scrambled; nothing below means anything")
    cy = dict(zip(d.child, d.y)); print(f"ENNI: {len(d)} children ({d.y.sum()} impaired); A set first {int((d.order=='A').sum())}, B set first {int((d.order=='B').sum())}")
    res, P = [], {}

    # ================= S1: story vs position =================
    I = d[[all(len(s.get(k, [])) >= K for k in ST) for s in d.S]].reset_index(drop=True); ch = I.child.to_numpy()
    R = pd.DataFrame([dict(child=c, y=y, age=a, story=k, pos=ORDERS[o].index(k) + 1, mlu=w.mlu(S[k][:K])) for c, y, a, o, S in zip(I.child, I.y, I.age, I.order, I.S) for k in ST])
    _, flag = crossfit(R[["mlu", "age"]].to_numpy(), R.y.to_numpy(), R.child.to_numpy(), cy, ch, cutoff=True); R["flag"] = flag.astype(float)
    T = R[R.y == 0].reset_index(drop=True); tc, ts, tp, tf = T.child.to_numpy(), T.story.to_numpy(), T.pos.to_numpy(), T.flag.to_numpy()
    print(f"\nS1 ({len(I)} children with >= {K} sentences in all six stories; {int((I.y==0).sum())} typical)")
    se, pe = fe_effects(tf, tc, ts, tp); s_obs, p_obs = rng_(se), rng_(pe)
    idx = pd.Series(np.arange(len(T))).groupby(tc).apply(list).tolist(); ns = n_p = 0
    for _ in range(NPERM):
        s2_, p2_ = ts.copy(), tp.copy()
        for g in idx: s2_[g] = rng.permutation(ts[g]); p2_[g] = rng.permutation(tp[g])
        ns += rng_(fe_effects(tf, tc, s2_, tp)[0]) >= s_obs; n_p += rng_(fe_effects(tf, tc, ts, p2_)[1]) >= p_obs
    P["S1"] = (ns + 1) / (NPERM + 1); p_pos = (n_p + 1) / (NPERM + 1)
    kids = np.unique(tc); where = {k: np.where(tc == k)[0] for k in kids}; bs, bp, bd = [], [], []
    for _ in range(NBOOT):
        draw = rng.choice(kids, len(kids)); b = np.concatenate([where[k] for k in draw]); cl = np.repeat(np.arange(len(draw)), [len(where[k]) for k in draw])  # resampled children get new ids
        a, q = fe_effects(tf[b], cl, ts[b], tp[b]); bs.append(rng_(a)); bp.append(rng_(q)); bd.append((a[2] + a[5] - a[0] - a[3]) / 2)
    print("  typical children flagged, by story and order group:")
    for k in ST: print(f"    {k}: A set first {T[(T.story==k)&(T.child.isin(I.child[I.order=='A']))].flag.mean():.0%}   B set first {T[(T.story==k)&(T.child.isin(I.child[I.order=='B']))].flag.mean():.0%}   impaired caught {R[(R.y==1)&(R.story==k)].flag.mean():.0%}")
    print(f"  story effects after position (points vs A1): " + ", ".join(f"{k} {v*100:+.0f}" for k, v in zip(ST, se)))
    print(f"  position effects after story (points vs 1st): " + ", ".join(f"{i+1}: {v*100:+.0f}" for i, v in enumerate(pe)))
    print(f"  S1 story spread {s_obs:.0%} [{np.percentile(bs,2.5):.0%}, {np.percentile(bs,97.5):.0%}], shuffle p = {P['S1']:.4f}")
    print(f"     position spread {p_obs:.0%} [{np.percentile(bp,2.5):.0%}, {np.percentile(bp,97.5):.0%}], shuffle p = {p_pos:.4f}")
    dd = (se[2] + se[5] - se[0] - se[3]) / 2; print(f"     hardest minus simplest stories: {dd*100:+.0f} points [{np.percentile(bd,2.5)*100:+.0f}, {np.percentile(bd,97.5)*100:+.0f}]")
    res += [dict(test="S1", what="story moves typical children's flags after position", effect=s_obs, p=P["S1"], extra=f"position_spread={p_obs:.3f};p_position={p_pos:.4f};hard_minus_simple={dd:.3f}")]

    # ================= S2: a mix of stories vs one story, same number of sentences =================
    J = d[[all(len(s.get(k, [])) >= 3 for k in ST) and all(len(s.get(k, [])) >= 7 for k in ("A2", "B2", "A3", "B3")) for s in d.S]].reset_index(drop=True); cj = J.child.to_numpy()
    mix = lambda S, sset: [u for k in sset for u in S[k][1:3]]
    rowsM = [(c, y, a, f, w.mlu(mix(S, ST[:3] if f == "A" else ST[3:]))) for c, y, a, S in zip(J.child, J.y, J.age, J.S) for f in "AB"]
    rowsO = [(c, y, a, k, w.mlu(S[k][1:7])) for c, y, a, S in zip(J.child, J.y, J.age, J.S) for k in ("A2", "B2", "A3", "B3")]
    M, O = pd.DataFrame(rowsM, columns=["child", "y", "age", "f", "mlu"]), pd.DataFrame(rowsO, columns=["child", "y", "age", "f", "mlu"])
    M["l"], O["l"] = lang(M), lang(O)
    M["s"], _ = crossfit(M[["mlu", "age"]].to_numpy(), M.y.to_numpy(), M.child.to_numpy(), cy, cj); O["s"], _ = crossfit(O[["mlu", "age"]].to_numpy(), O.y.to_numpy(), O.child.to_numpy(), cy, cj)
    piv = lambda D, v="l": D.pivot(index="child", columns="f", values=v).reindex(cj)
    pm, po = piv(M), piv(O); yj = J.y.to_numpy(); pmS, poS = piv(M, "s"), piv(O, "s")
    def rel(ix):
        a = spearmanr(pm.A.to_numpy()[ix], pm.B.to_numpy()[ix])[0]; b = (spearmanr(po.A2.to_numpy()[ix], po.B2.to_numpy()[ix])[0] + spearmanr(po.A3.to_numpy()[ix], po.B3.to_numpy()[ix])[0]) / 2
        return a, b
    rm, ro = rel(np.arange(len(cj))); B = w.boot_groups(yj, NBOOT); bdiff = [np.subtract(*rel(b)) for b in B]; P["S2"] = w.p_boot(bdiff); lo, hi = np.percentile(bdiff, [2.5, 97.5])
    aucM = [roc_auc_score(yj, pmS[f].to_numpy()) for f in "AB"]; aucO = {k: roc_auc_score(yj, poS[k].to_numpy()) for k in ("A2", "B2", "A3", "B3")}
    rS = (spearmanr(pmS.A, pmS.B)[0], (spearmanr(poS.A2, poS.B2)[0] + spearmanr(poS.A3, poS.B3)[0]) / 2)
    print(f"\nS2 ({len(cj)} children, {int(yj.sum())} impaired; 6 sentences per sample)")
    print(f"  consistency A-sample vs B-sample: mix of stories {rm:.2f}, one story {ro:.2f} (A2-B2 {spearmanr(po.A2,po.B2)[0]:.2f}, A3-B3 {spearmanr(po.A3,po.B3)[0]:.2f}); difference {rm-ro:+.2f} [{lo:+.2f}, {hi:+.2f}], p = {P['S2']:.4f}")
    print(f"  (screen scores with age included, as in ISS-42: mix {rS[0]:.2f}, one story {rS[1]:.2f})")
    print(f"  sorting (AUC): mix {np.mean(aucM):.3f} (A {aucM[0]:.3f}, B {aucM[1]:.3f}); one story mean {np.mean(list(aucO.values())):.3f}, best {max(aucO.values()):.3f} ({max(aucO, key=aucO.get)})")
    res += [dict(test="S2", what="mix of stories more consistent than one story", effect=rm - ro, p=P["S2"], extra=f"rel_mix={rm:.3f};rel_one={ro:.3f};lo={lo:.3f};hi={hi:.3f};auc_mix={np.mean(aucM):.3f};auc_one={np.mean(list(aucO.values())):.3f}")]

    # Gillam, second sample for S2 (screens trained on ENNI only)
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["age_months"]).reset_index(drop=True)
    Sg = [w.stories(open(files[b], encoding="utf-8", errors="ignore").read()) for b in g.file]; yg = (g.group == "SLI").to_numpy().astype(int); ag = g.age_months.to_numpy()
    if SMOKE: yg = rng.permutation(yg)
    ok = np.array([all(len(s.get(k, [])) >= 7 for k in w.STORIES) for s in Sg]); Sg = [s for s, o in zip(Sg, ok) if o]; yg, ag = yg[ok], ag[ok]
    mM = lr().fit(M[["mlu", "age"]].to_numpy(), M.y.to_numpy()); mO = lr().fit(O[["mlu", "age"]].to_numpy(), O.y.to_numpy())
    sM = mM.decision_function(np.c_[[w.mlu([u for k in w.STORIES for u in s[k][1:3]]) for s in Sg], ag]); sO = {k: mO.decision_function(np.c_[[w.mlu(s[k][1:7]) for s in Sg], ag]) for k in w.STORIES}
    gd = [roc_auc_score(yg[b], sM[b]) - np.mean([roc_auc_score(yg[b], sO[k][b]) for k in w.STORIES]) for b in w.boot_groups(yg, NBOOT)]
    aO = {k: roc_auc_score(yg, v) for k, v in sO.items()}
    print(f"  Gillam ({ok.sum()} children): AUC mix {roc_auc_score(yg, sM):.3f} vs one story mean {np.mean(list(aO.values())):.3f} (" + ", ".join(f"{w.SHORT[k]} {v:.3f}" for k, v in aO.items()) + f"); difference {roc_auc_score(yg,sM)-np.mean(list(aO.values())):+.3f} [{np.percentile(gd,2.5):+.3f}, {np.percentile(gd,97.5):+.3f}]")

    # ================= S3: consistency at longer lengths (descriptive) =================
    print("\nS3 consistency between the A set and the B set (same child), and sorting:")
    for n, cut in (("first 5 sentences", 5), ("first 10 sentences", 10), ("whole set", None)):
        L = d[[sum(len(s.get(k, [])) for k in ST[:3]) >= (cut or 1) and sum(len(s.get(k, [])) for k in ST[3:]) >= (cut or 1) for s in d.S]].reset_index(drop=True); cl = L.child.to_numpy()
        Z = pd.DataFrame([(c, y, a, f, w.mlu([u for k in (ST[:3] if f == "A" else ST[3:]) for u in S[k]][:cut])) for c, y, a, S in zip(L.child, L.y, L.age, L.S) for f in "AB"], columns=["child", "y", "age", "f", "mlu"])
        Z["s"], _ = crossfit(Z[["mlu", "age"]].to_numpy(), Z.y.to_numpy(), Z.child.to_numpy(), cy, cl); Z["l"] = lang(Z); pz = Z.pivot(index="child", columns="f", values="s").reindex(cl); yl = L.y.to_numpy()
        pl = Z.pivot(index="child", columns="f", values="l").reindex(cl)
        r = spearmanr(pl.A, pl.B)[0]; rb = [spearmanr(pl.A.to_numpy()[b], pl.B.to_numpy()[b])[0] for b in w.boot_groups(yl, NBOOT)]
        print(f"  {n:18s} ({len(cl)} children): consistency {r:.2f} [{np.percentile(rb,2.5):.2f}, {np.percentile(rb,97.5):.2f}]; AUC A set {roc_auc_score(yl, pz.A):.3f}, B set {roc_auc_score(yl, pz.B):.3f}")
        res.append(dict(test=f"S3 {n}", what="A-set vs B-set consistency", effect=r, p=np.nan, extra=f"auc_A={roc_auc_score(yl,pz.A):.3f};auc_B={roc_auc_score(yl,pz.B):.3f}"))

    adj = dict(zip(("S1", "S2"), w.holm([P["S1"], P["S2"]])))
    ok1, ok2 = adj["S1"] < .05 and s_obs >= .10, adj["S2"] < .05 and (rm - ro) >= .10 and lo > 0
    print(f"\nVERDICTS (Holm): S1 {'YES' if ok1 else 'NO'} (p = {adj['S1']:.4f})   S2 {'YES' if ok2 else 'NO'} (p = {adj['S2']:.4f})")
    for r in res:
        if r["test"] in adj: r.update(p_holm=adj[r["test"]], verdict="YES" if (ok1 if r["test"] == "S1" else ok2) else "NO")
    pd.DataFrame(res).to_csv(OUT, index=False); print("wrote", OUT)

if __name__ == "__main__":
    main()
