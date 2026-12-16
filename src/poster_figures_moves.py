#!/usr/bin/env python3
# FirstWords - board figures for the question "what happens when the screen leaves the lab it was built in?"
# (code written by Claude, 2026-12-16; the team writes every heading on the board itself)
#   fig15_cutoff_moves.png   share of impaired children caught: original cutoff vs one reset with local typical children
#   fig16_how_many_local.png how many local typical children it takes to reset the cutoff (outside lab, Gillam)
# All numbers are recomputed here with the board's model (words, word parts, vocabulary, age), trained on ENNI only.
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

if __name__ == "__main__":
    main()
