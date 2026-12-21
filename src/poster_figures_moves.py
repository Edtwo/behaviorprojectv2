#!/usr/bin/env python3
# FirstWords - board figures for the question "what happens when the screen leaves the lab it was built in?"
# (code written by Claude, 2026-12-16; the team writes every heading on the board itself)
#   fig15_cutoff_moves.png   share of impaired children caught: original cutoff vs one reset with local typical children
#   fig16_how_many_local.png how many local typical children it takes to reset the cutoff (outside lab, Gillam)
#   fig17_recordings.png     the same children, typed by a person vs heard by the machine: ranking, then our usual cutoff
#                            (290 final-test recordings, ISS-41; reads results/enni_audio.csv and enni_audio_cutoff.csv)
#   fig18_story_moves.png    typical children flagged, story by story, same children each time (ISS-42 T1, ISS-43 S1;
#                            sentence-length screen on the first 5 sentences; added 2026-12-21; --stories draws only this)
# fig15-16 numbers are recomputed here with the board's model (words, word parts, vocabulary, age), trained on ENNI only.
# USAGE: .venv/bin/python src/poster_figures_moves.py   (needs results/operating_point.csv from ext_operating_point.py)
#        .venv/bin/python src/poster_figures_moves.py --stories   (fig18 only; writes results/story_flags.csv)
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import poster_figures_audio as style      # same fonts, sizes and colours as the other board figures
import matplotlib.pyplot as plt
import ext_fair_measures as fm
OUT, PURPLE, DARK, GRAY, VERM, LILAC = style.OUT, style.PURPLE, style.DARK, style.GRAY, style.VERM, style.LILAC
Q, REPS = 0.65, 4000

def main():
    # ---- fig15: original cutoff vs reset cutoff, three places ----
    o = pd.read_csv(os.path.join(fm.RES, "operating_point.csv")); g = lambda d, c: float(o[o.dataset.str.startswith(d) & o.cutoff.str.startswith(c)].sensitivity.iloc[0])
    rows = [("Home lab\n(Canada)", g("ENNI", "cutoff"), None), ("New lab\n(USA)", g("Gillam", "ENNI"), g("Gillam", "recal")), ("New lab, teens\n(UK)", g("Conti", "ENNI"), g("Conti", "recal"))]
    fig, ax = plt.subplots(figsize=(13, 6.4))
    for i, (n, a, b) in enumerate(rows):
        y = len(rows) - 1 - i
        if b is not None:
            ax.plot([a, b], [y, y], color=GRAY, lw=7, zorder=1, solid_capstyle="round")
            ax.scatter([b], [y], s=800, color=PURPLE, ec="white", lw=3, zorder=3); ax.text(b + .035, y, f"{b:.0%}", va="center", fontsize=32, fontweight="bold", color=DARK)
        ax.scatter([a], [y], s=800, color=VERM, marker="D", ec="white", lw=3, zorder=3)
        ax.text(a - .035 if b is not None else a + .035, y, f"{a:.0%}", va="center", ha="right" if b is not None else "left", fontsize=32, fontweight="bold", color=DARK)
        print(f"{n!r}: original {a:.3f}  reset {b if b is None else round(b, 3)}")
    ax.set_yticks(range(3)); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=25); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 1.08); ax.set_ylim(-.5, 2.55); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"]); ax.set_xlabel("Impaired children caught")
    ax.scatter([], [], s=420, color=VERM, marker="D", label="original cutoff"); ax.scatter([], [], s=420, color=PURPLE, label="cutoff reset with 30 local typical children")
    ax.legend(loc="lower center", bbox_to_anchor=(.42, 1.0), ncol=2, frameon=False, fontsize=23, handletextpad=.2, columnspacing=1.2)
    fig.savefig(os.path.join(OUT, "fig15_cutoff_moves.png")); plt.close(fig)

    # ---- fig16: how many local typical children? ----
    e, d = fm.load(); F = fm.MODELS[fm.FULL] + ["age_months"]; p = fm.lr().fit(e[F], e.y).predict_proba(d[F])[:, 1]; y = d.y.to_numpy(); typ, imp = np.where(y == 0)[0], np.where(y == 1)[0]
    rng = np.random.default_rng(0); out = []
    for n in (10, 15, 20, 30, 45, 60, 80, 100, 150, 200):
        r = []
        for _ in range(REPS):
            c = rng.choice(typ, n, replace=False); t = np.quantile(p[c], Q); rest = np.setdiff1d(typ, c, assume_unique=True); r.append(((p[imp] >= t).mean(), (p[rest] >= t).mean()))
        r = np.array(r); out.append((n, r[:, 0].mean(), *np.percentile(r[:, 0], [5, 95]), r[:, 1].mean(), *np.percentile(r[:, 1], [5, 95])))
    t = pd.DataFrame(out, columns=["n_local", "caught", "caught_lo", "caught_hi", "false_alarm", "fa_lo", "fa_hi"]); t.to_csv(os.path.join(fm.RES, "local_children_needed.csv"), index=False); print(t.round(3).to_string(index=False))
    fig, ax = plt.subplots(figsize=(11.4, 7))
    for m, lo, hi, c, n, yy in (("caught", "caught_lo", "caught_hi", PURPLE, "impaired children caught", .915), ("false_alarm", "fa_lo", "fa_hi", VERM, "typical children flagged by mistake", .16)):
        ax.fill_between(t.n_local, t[lo], t[hi], color=c, alpha=.22, lw=0); ax.plot(t.n_local, t[m], color=c, lw=5); ax.text(200, yy, n, ha="right", fontsize=24, color=DARK, fontweight="bold")
    ax.axvline(60, color=DARK, lw=2.5, ls=":"); ax.set_ylim(0, 1); ax.set_xlim(8, 202); ax.set_xticks([10, 30, 60, 100, 150, 200]); ax.set_yticks([0, .25, .5, .75, 1]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Local typical children used to reset the cutoff"); ax.text(200, .03, "shaded: range in 9 of 10 random groups", ha="right", fontsize=20, color=DARK)
    fig.savefig(os.path.join(OUT, "fig16_how_many_local.png")); plt.close(fig)
    print("wrote fig15_cutoff_moves.png, fig16_how_many_local.png")
    recordings()

def recordings():
    """fig17. Left: how well each screen sorts the children. Right: what our usual cutoff (catch 90%) does."""
    a, c = pd.read_csv(os.path.join(fm.RES, "enni_audio.csv")), pd.read_csv(os.path.join(fm.RES, "enni_audio_cutoff.csv")); KIND = (("typed", "A", GRAY, "D", .16), ("recording", "D", PURPLE, "o", -.16))
    fig, (l, r) = plt.subplots(1, 2, figsize=(21, 6.6), gridspec_kw=dict(wspace=.62, width_ratios=[1, 1.05]))
    for i, (m, n) in enumerate((("AS IS", "Built in the\nsame lab"), ("OTHER LAB", "Built in\nanother lab"))):
        for _, v, col, mk, dy in KIND:
            z = a[a.version.str.startswith(v) & (a.screen == m)].iloc[0]; y = 1 - i + dy
            l.plot([z.lo, z.hi], [y, y], color=col, lw=7, solid_capstyle="round", zorder=1); l.scatter([z.auc], [y], s=620, color=col, marker=mk, ec=DARK, lw=2, zorder=3); l.text(z.hi + .012, y, f"{z.auc:.2f}", va="center", fontsize=30, fontweight="bold", color=DARK)
    l.set_yticks([1, 0]); l.set_yticklabels(["Built in the\nsame lab", "Built in\nanother lab"], fontsize=25); l.set_xlim(.5, 1.04); l.set_xticks([.5, .75, 1]); l.set_xticklabels(["0.5\n(guessing)", "0.75", "1.0\n(perfect)"]); l.set_xlabel("How well it sorts children (AUC)"); l.set_ylim(-.5, 1.5)
    z = c[(c.screen == "ENNI") & (c.cutoff == "board rule")].set_index("input")
    for i, (m, e) in enumerate((("caught", "caught"), ("false_alarms", "fa"))):
        for k, _v, col, mk, dy in KIND:
            q = z.loc[k]; y = 1 - i + dy; r.plot([q[e + "_lo"], q[e + "_hi"]], [y, y], color=col, lw=7, solid_capstyle="round", zorder=1); r.scatter([q[m]], [y], s=620, color=col, marker=mk, ec=DARK, lw=2, zorder=3); r.text(q[e + "_hi"] + .025, y, f"{q[m]:.0%}", va="center", fontsize=30, fontweight="bold", color=DARK)
    r.set_yticks([1, 0]); r.set_yticklabels(["Impaired children\ncaught", "Typical children\nflagged by mistake"], fontsize=25); r.set_xlim(0, 1.17); r.set_xticks([0, .25, .5, .75, 1]); r.set_xticklabels(["0%", "25%", "50%", "75%", "100%"]); r.set_xlabel("At our cutoff (built in the same lab)"); r.set_ylim(-.5, 1.5)
    for x in (l, r): x.tick_params(axis="y", length=0); x.spines["left"].set_visible(False)
    h = [plt.Line2D([], [], color=GRAY, marker="D", ms=20, mec=DARK, mew=2, lw=0, label="typed by a person"), plt.Line2D([], [], color=PURPLE, marker="o", ms=21, mec=DARK, mew=2, lw=0, label="recording, nobody helping")]
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(.5, 1.03), ncol=2, frameon=False, fontsize=26, handletextpad=.3, columnspacing=1.6)
    fig.savefig(os.path.join(OUT, "fig17_recordings.png")); plt.close(fig); print("wrote fig17_recordings.png")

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
    t = pd.DataFrame(rows); t.round(4).to_csv(os.path.join(fm.RES, "story_flags.csv"), index=False); print(t.round(3).to_string(index=False))
    logged = {("Gillam", "McDonald's"): .688, ("Gillam", "Late for School"): .745, ("Gillam", "Aliens"): .587, ("ENNI", "A2"): .833}  # results/why_cutoff.csv, story_position.log
    for (lab, s_), v in logged.items(): assert abs(float(t[(t.lab == lab) & (t.story == s_)].flagged.iloc[0]) - v) < .001, (lab, s_)

    G, E = t[t.lab == "Gillam"].reset_index(drop=True), t[t.lab == "ENNI"]
    fig, (l, r) = plt.subplots(1, 2, figsize=(22, 7.8), sharey=True, gridspec_kw=dict(width_ratios=[1.75, 1], wspace=.12))
    l.axvspan(.62, 1.38, color="#eeebfa", lw=0, zorder=0)
    for o, col, mk, dx in (("A set first", PURPLE, "o", -.12), ("B set first", VERM, "D", .12)):
        z = E[E.group == o].set_index("story").reindex(sp.ST); x = np.arange(6) + dx; v = z.vs_own_average * 100
        for seg in (slice(0, 3), slice(3, 6)): l.plot(x[seg], v.to_numpy()[seg], color=col, lw=3.5, zorder=2, alpha=.85)   # broken at the A/B divider
        l.vlines(x, z.paired_lo * 100, z.paired_hi * 100, color=col, lw=3, zorder=1, alpha=.6)
        l.scatter(x, v, s=420, color=col, marker=mk, ec="white", lw=2.5, zorder=3, label=f"told the {o[0]} stories first ({int(z.n_typical.iloc[0])} children)")
    l.set_xticks(range(6)); l.set_xticklabels(sp.ST); l.set_xlim(-.5, 5.5); l.axvline(2.5, color=GRAY, lw=2, ls=":")
    l.set_xlabel(f"Home lab (Canada): the {int((I2.y == 0).sum())} typical children who told all six\npicture stories with at least 5 sentences each")
    l.legend(loc="upper center", bbox_to_anchor=(.5, 1.22), ncol=1, frameon=False, fontsize=23, handletextpad=.2)
    lv = np.mean([FE[o].mean() for o in "AB"]); l.text(5.45, -15.2, f"average {lv:.0%} flagged: only 5 sentences per story", ha="right", va="bottom", fontsize=19, color=DARK)
    l.text(-.45, -15.2, "vertical bars: 95% intervals,\nchildren resampled", ha="left", va="bottom", fontsize=19, color=DARK)
    x = np.arange(3); v = G.vs_own_average * 100
    r.vlines(x, G.paired_lo * 100, G.paired_hi * 100, color=PURPLE, lw=3, alpha=.6, zorder=1); r.scatter(x, v, s=520, color=PURPLE, ec="white", lw=2.5, zorder=3)
    for i, q in enumerate(v): r.text(i + .14, q, f"{q:+.0f}", va="center", fontsize=26, fontweight="bold", color=DARK)
    r.set_xticks(x); r.set_xticklabels(["McDonald's\n(told 1st)", "Late for School\n(told 2nd)", "Aliens\n(told 3rd)"], fontsize=21); r.set_xlim(-.5, 2.6)
    r.set_xlabel(f"New lab (USA): {int(G.n_typical.iloc[0])} typical\nchildren, same order for all")
    r.text(2.55, -15.2, f"average {FG.mean():.0%} flagged", ha="right", va="bottom", fontsize=19, color=DARK)
    for a_ in (l, r): a_.axhline(0, color=DARK, lw=2.5, zorder=1); a_.grid(axis="y", color=GRAY, alpha=.35, lw=1.2); a_.set_axisbelow(True)
    l.set_ylim(-16, 18); l.set_yticks([-15, -10, -5, 0, 5, 10, 15]); l.set_yticklabels(["-15", "-10", "-5", "0", "+5", "+10", "+15"])
    l.set_ylabel("Typical children flagged on this story,\npoints above or below their own average")
    fig.savefig(os.path.join(OUT, "fig18_story_moves.png")); plt.close(fig); print("wrote fig18_story_moves.png")

if __name__ == "__main__":
    story_fig() if "--stories" in sys.argv else main()
