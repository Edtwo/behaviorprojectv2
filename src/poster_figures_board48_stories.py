#!/usr/bin/env python3
# FirstWords - fig18 (story by story) for the 48 x 48 in board: same analysis as story_fig() in poster_figures_moves.py,
# in the same bare-bones look (no box, grid or legend). (code written by Claude, 2026-12-21; the team writes the finding)
# USAGE: .venv/bin/python src/poster_figures_board48_stories.py   -> results/poster/fig18_story_moves_48.png
import os
import numpy as np, pandas as pd
import poster_figures_board48 as b
from poster_figures_board48 import OUT, BLUE, DARK, GRAY, RED, fm, plt

def wilson(k, n, z=1.96):
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h

def story_fig():
    """fig18 (added 2026-12-21). Typical children flagged by mistake, story by story, same children each time.
    Recomputes the per-story numbers of ISS-42 (T1, Gillam) and ISS-43 (S1, ENNI) with the same code and seeds, writes
    results/story_flags.csv (totals only), and checks them against the logged results before drawing."""
    import glob, ext_why_cutoff as w, ext_story_or_position as sp, ext_crosscorpus as cc, ext_fairness_ethnicity as ef, stage3_delay_classifier as s3
    K, rows = 5, []
    # --- Gillam, the three stories (ISS-42 T1): screen trained on ENNI's first 5 sentences, board-rule cutoff
    e = s3.load_enni().reset_index(drop=True); Ue = [w.utts(open(os.path.join(w.ROOT, "data", "childes", f), encoding="utf-8", errors="ignore").read()) for f in e.file]
    keep = [i for i, u in enumerate(Ue) if sum(map(len, u)) > 50 and len(u) >= K]; e = e.iloc[keep].reset_index(drop=True); Ue = [Ue[i] for i in keep]
    ye, ge, ae = e.y.to_numpy(), e.child_id.to_numpy(), e.age_months.to_numpy()
    Xe5 = np.c_[[w.mlu(u[:K]) for u in Ue], ae]; m5, c5 = w.screen(Xe5, ye, ge); _, hf5 = w.home_rates(Xe5, ye, ge)
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["age_months"]).reset_index(drop=True)
    Sg = [w.stories(open(files[b], encoding="utf-8", errors="ignore").read()) for b in g.file]; yg, ag = (g.group == "SLI").to_numpy().astype(int), g.age_months.to_numpy()
    I = np.where([all(len(s.get(k, [])) >= K for k in w.STORIES) for s in Sg])[0]; ys = yg[I]
    FG = np.c_[[m5.predict_proba(np.c_[[w.mlu(Sg[i][k][:K]) for i in I], ag[I]])[:, 1] >= c5 for k in w.STORIES]].T[ys == 0].astype(float)  # typical children x stories
    # --- ENNI, the six stories in two counterbalanced orders (ISS-43 S1)
    e = s3.load_enni().sort_values("file").reset_index(drop=True); d = []
    for r in e.itertuples():
        seq, S = sp.enni_stories(open(os.path.join(w.ROOT, "data", "childes", r.file), encoding="utf-8", errors="ignore").read())
        o = "A" if seq == sp.ORDERS["A"] else "B" if seq == sp.ORDERS["B"] else None
        if o: d.append(dict(child=r.child_id, y=int(r.y), age=r.age_months, order=o, S=S))
    d = pd.DataFrame(d).drop_duplicates("child").reset_index(drop=True); cy = dict(zip(d.child, d.y))
    I2 = d[[all(len(s.get(k, [])) >= K for k in sp.ST) for s in d.S]].reset_index(drop=True)
    R = pd.DataFrame([dict(child=c, y=y, age=a, order=o, story=k, mlu=w.mlu(S[k][:K])) for c, y, a, o, S in zip(I2.child, I2.y, I2.age, I2.order, I2.S) for k in sp.ST])
    _, fl = sp.crossfit(R[["mlu", "age"]].to_numpy(), R.y.to_numpy(), R.child.to_numpy(), cy, I2.child.to_numpy(), cutoff=True); R["flag"] = fl
    FE = {o: R[(R.y == 0) & (R.order == o)].pivot(index="child", columns="story", values="flag")[list(sp.ST)].to_numpy().astype(float) for o in "AB"}

    # Paired view (judge's comment 2026-12-21): each story vs the SAME children's own average, children resampled
    rng = np.random.default_rng(18)
    def paired(F, B=4000):
        dev = F - F.mean(1, keepdims=True); bs = np.array([dev[rng.integers(0, len(F), len(F))].mean(0) for _ in range(B)])
        return dev.mean(0), np.percentile(bs, 2.5, 0), np.percentile(bs, 97.5, 0)
    for lab, grp, F, names in [("Gillam", "all (fixed order)", FG, [w.SHORT[k] for k in w.STORIES])] + [("ENNI", f"{o} set first", FE[o], list(sp.ST)) for o in "AB"]:
        m, lo, hi = paired(F)
        for j, k in enumerate(names):
            rows.append(dict(lab=lab, story=k, group=grp, n_typical=len(F), flagged=F[:, j].mean(), lo=wilson(F[:, j].sum(), len(F))[0], hi=wilson(F[:, j].sum(), len(F))[1],
                             vs_own_average=m[j], paired_lo=lo[j], paired_hi=hi[j]))
    rows.append(dict(lab="ENNI home (first 5 sentences, nested)", story="all", group="all", n_typical=int((ye == 0).sum()), flagged=hf5))
    t = pd.DataFrame(rows); t.round(4).to_csv(os.path.join(fm.RES, "story_flags_48.csv"), index=False); print(t.round(3).to_string(index=False))
    logged = {("Gillam", "McDonald's"): .688, ("Gillam", "Late for School"): .745, ("Gillam", "Aliens"): .587, ("ENNI", "A2"): .833}  # results/why_cutoff.csv, story_position.log
    for (lab, s_), v in logged.items(): assert abs(float(t[(t.lab == lab) & (t.story == s_)].flagged.iloc[0]) - v) < .001, (lab, s_)

    G, E = t[t.lab == "Gillam"].reset_index(drop=True), t[t.lab == "ENNI"]
    fig, (l, r) = b.canvas(2188, 860, ncols=2, sharey=True, gridspec_kw=dict(width_ratios=[1.75, 1], wspace=.08)); fig.subplots_adjust(left=.075, right=.99, top=.83, bottom=.165)
    for o, col, dx in (("A set first", BLUE, -.07), ("B set first", RED, .07)):
        z = E[E.group == o].set_index("story").reindex(sp.ST); x = np.arange(6) + dx; v = (z.vs_own_average * 100).to_numpy()
        for seg in (slice(0, 3), slice(3, 6)): l.plot(x[seg], v[seg], color=col, lw=5, zorder=2)   # broken between the A and B stories
        l.vlines(x, z.paired_lo * 100, z.paired_hi * 100, color=col, lw=2.5, zorder=1); l.scatter(x, v, s=420, color=col, zorder=3)
    l.set_xticks(range(6)); l.set_xticklabels([f"Story {k}" for k in sp.ST], fontsize=30); l.set_xlim(-.4, 5.4)
    n = {o: int(E[E.group == o].n_typical.iloc[0]) for o in ("A set first", "B set first")}
    l.set_title(f"Home lab, Canada ({sum(n.values())} typical children)", fontsize=31, fontweight="bold", loc="left", x=.01, pad=62)
    for y, x, t_, c_ in ((1.05, .01, f"told A stories first ({n['A set first']})", BLUE), (1.05, .43, f"told B stories first ({n['B set first']})", RED)): l.text(x, y, t_, transform=l.transAxes, color=c_, fontsize=29, fontweight="bold", va="center")
    x = np.arange(3); v = G.vs_own_average * 100
    r.vlines(x, G.paired_lo * 100, G.paired_hi * 100, color=BLUE, lw=2.5, zorder=1); r.scatter(x, v, s=520, color=BLUE, zorder=3)
    for i, q in enumerate(v): r.text(i + .11, q, f"{q:+.0f}".replace("-", "\u2212"), va="center", fontsize=36, fontweight="bold")
    r.set_xticks(x); r.set_xticklabels(["McDonald's", "Late for\nSchool", "Aliens"], fontsize=30); r.set_xlim(-.45, 2.5)
    r.set_title(f"New lab, USA ({int(G.n_typical.iloc[0])} typical children)", fontsize=31, fontweight="bold", loc="left", x=.02, pad=62); r.text(.02, 1.05, "same story order for everyone", transform=r.transAxes, fontsize=29, va="center")
    for a_ in (l, r): a_.axhline(0, color=DARK, lw=2.5, zorder=1)
    l.set_ylim(-17, 17); l.set_yticks([-10, 0, 10]); l.set_yticklabels(["\u221210", "average", "+10"])
    fig.text(.5, .025, "Typical children flagged by mistake: percentage points above or below the same children's own average (thin lines: 95% intervals)", ha="center", va="center", fontsize=27)
    b.save(fig, "fig18_story_moves_48.png")

if __name__ == "__main__":
    story_fig()
