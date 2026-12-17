#!/usr/bin/env python3
# FirstWords - board figures for the question "what happens when the screen leaves the lab it was built in?"
# (code written by Claude, 2026-12-16; the team writes every heading on the board itself)
#   fig15_cutoff_moves.png   share of impaired children caught: original cutoff vs one reset with local typical children
#   fig16_how_many_local.png how many local typical children it takes to reset the cutoff (outside lab, Gillam)
#   fig17_recordings.png     the same children, typed by a person vs heard by the machine: ranking, then our usual cutoff
#                            (290 final-test recordings, ISS-41; reads results/enni_audio.csv and enni_audio_cutoff.csv)
# All other numbers are recomputed here with the board's model (words, word parts, vocabulary, age), trained on ENNI only.
# USAGE: .venv/bin/python src/poster_figures_moves.py   (needs results/operating_point.csv from ext_operating_point.py)
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import poster_figures_audio as style      # same fonts, sizes and colours as the other board figures
import matplotlib.pyplot as plt
import ext_fair_measures as fm
OUT, PURPLE, DARK, GRAY, VERM = style.OUT, style.PURPLE, style.DARK, style.GRAY, style.VERM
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

if __name__ == "__main__":
    main()
