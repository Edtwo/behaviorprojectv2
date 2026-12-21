#!/usr/bin/env python3
# FirstWords - figures for the 48 x 48 in board (Canva page "Board v3 draft 48x48")
# (code written by Claude, 2026-12-21; the team writes every heading, finding and conclusion on the board itself)
# Every figure is drawn at its exact printed size, so font sizes below are printed point sizes (minimum 24).
# The local reset uses 60 typical children everywhere (the older fig15 used 30).
#   fig19_reset_60.png   caught AND falsely flagged, original cutoff vs reset, three labs
#   fig20_local_60.png   how many local typical children the reset needs (Gillam)
#   fig21_bias_60.png    typical Black and white children falsely flagged, before and after the reset (Gillam)
#   fig22_children.png   who was tested        fig23_how_it_works.png  the screen in one row
#   fig24_every_test.png every test with a pass mark set first, plus retractions (docs/NEW_DIRECTION.md)
#   fig25_same_child.png are children ranked the same by two samples? Spearman, age-adjusted sentence length (ISS-43 S3)
#   fig26_seven_in_100.png  7% prevalence as 100 children (Tomblin et al., 1997)
#   fig28_validation.png how the screen was trained and tested
#   fig27_recordings.png fig17 plus the other-lab cutoff (results/enni_audio.csv, enni_audio_cutoff.csv)
# USAGE: .venv/bin/python src/poster_figures_board48.py   -> results/poster/*.png, results/reset_60.csv
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
import poster_figures_audio as style
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import ext_fair_measures as fm, ext_crosscorpus as cc, stage3_delay_classifier as s3
OUT = style.OUT
# board palette: white, one muted purple, black text. Groups differ by shape and by hollow vs solid, never by colour alone.
PURPLE, DARK, GRAY, MID, PALE = "#7a6cb8", "#111111", "#d6d1e6", "#b3a4d8", "#ece8f7"
plt.rcParams.update({k: DARK for k in ("text.color", "axes.labelcolor", "xtick.color", "ytick.color")} | {"axes.edgecolor": DARK, "axes.linewidth": 1.5, "xtick.major.width": 1.5, "ytick.major.width": 1.5})
OLD = dict(color="white", marker="D", ec=PURPLE, lw=5, zorder=3)   # original cutoff: hollow diamond
plt.rcParams.update({"savefig.bbox": None, "font.sans-serif": ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"],
                     "font.size": 26, "axes.labelsize": 28, "xtick.labelsize": 25, "ytick.labelsize": 26})
N, Q, REPS, PX = 60, 0.65, 4000, 96
PCT = ([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])

def canvas(w, h, **k): return plt.subplots(figsize=(w / PX, h / PX), **k)
def save(fig, name): fig.savefig(os.path.join(OUT, name)); plt.close(fig); print("wrote", name)

def reset(p, y, n=N, groups=None, reps=REPS, seed=0):
    """Cutoff = 65th percentile of n random local typical children, who are then left out. One row per draw."""
    rng = np.random.default_rng(seed); typ, imp = np.where(y == 0)[0], np.where(y == 1)[0]; out = []
    for _ in range(reps):
        c = rng.choice(typ, n, replace=False); t = np.quantile(p[c], Q); keep = np.ones(len(y), bool); keep[c] = False; h = p >= t
        out.append([h[imp].mean(), h[keep & (y == 0)].mean()] + [h[keep & g].mean() for g in (groups or [])])
    return np.array(out)

def numbers():
    e, g = fm.load(); ye, ce = e.y.to_numpy(), e.child_id.to_numpy(); rows = []
    op = pd.read_csv(os.path.join(fm.RES, "operating_point.csv")); h = op[op.dataset.str.startswith("ENNI")].iloc[0]
    F = fm.MODELS[fm.FULL] + ["age_months"]
    rows.append(dict(lab="home", caught0=h.sensitivity, false0=1 - h.specificity, auc=roc_auc_score(ye, s3.oof_proba(fm.lr, e[F].to_numpy(), ye, ce)), imp=(ye == 1).sum(), typ=(ye == 0).sum()))
    cut = s3.screening_cutoff(fm.lr, e[F].to_numpy(), ye, ce)
    p, y = fm.lr().fit(e[F], ye).predict_proba(g[F])[:, 1], g.y.to_numpy()
    B, W = [((y == 0) & (g.eth == r)).to_numpy() for r in (fm.BLACK, fm.WHITE)]
    r = reset(p, y, groups=[B, W]); f = p >= cut
    lohi = lambda v: np.percentile(v, [2.5, 97.5]); ivs = {}
    for k, G in (("black", B), ("white", W)):   # children resampled; reset also redraws the 60 local children
        rng = np.random.default_rng(1); ix = np.where(G)[0]; typ = np.where(y == 0)[0]; a0, a1 = [], []
        for _ in range(REPS):
            c = rng.choice(typ, N, replace=False); t_ = np.quantile(p[c], Q); left = np.setdiff1d(ix, c); a0.append(f[rng.choice(ix, len(ix))].mean()); a1.append((p[rng.choice(left, len(left))] >= t_).mean())
        for j, v in ((0, a0), (1, a1)): ivs[f"{k}{j}_lo"], ivs[f"{k}{j}_hi"] = lohi(v)
    rows.append(dict(lab="usa", auc=roc_auc_score(y, p), imp=(y == 1).sum(), typ=(y == 0).sum(), **ivs, caught0=f[y == 1].mean(), false0=f[y == 0].mean(), caught1=r[:, 0].mean(), false1=r[:, 1].mean(),
                     black0=f[B].mean(), white0=f[W].mean(), black1=r[:, 2].mean(), white1=r[:, 3].mean(), n_black=B.sum(), n_white=W.sum()))
    d = {n: cc.extract_corpus(q) for n, q in cc.find_external_corpora()}["Conti4"].dropna(subset=["mluw", "mlum", "mattr50"])
    d = d[d.group.isin(["TD", "SLI"]) & (d.task == "frog")]; yk = (d.group == "SLI").astype(int).to_numpy(); L = ["mluw", "mlum", "mattr50"]
    cut = s3.screening_cutoff(fm.lr, e[L].to_numpy(), ye, ce); pk = fm.lr().fit(e[L], ye).predict_proba(d[L])[:, 1]; r = reset(pk, yk); f = pk >= cut
    rows.append(dict(lab="uk", auc=roc_auc_score(yk, pk), imp=(yk == 1).sum(), typ=(yk == 0).sum(), caught0=f[yk == 1].mean(), false0=f[yk == 0].mean(), caught1=r[:, 0].mean(), false1=r[:, 1].mean()))
    t = pd.DataFrame(rows).set_index("lab"); t.to_csv(os.path.join(fm.RES, "reset_60.csv")); print(t.round(3).T.to_string())
    # must agree with the committed table (same rule, original cutoff)
    for lab, s in (("usa", "Gillam"), ("uk", "Conti")):
        q = op[op.dataset.str.startswith(s) & op.cutoff.str.startswith("ENNI")].iloc[0]
        assert abs(t.caught0[lab] - q.sensitivity) < .012 and abs(t.false0[lab] - 1 + q.specificity) < .012, (lab, t.caught0[lab], q.sensitivity)
    return t, p, y

def dumbbell(ax, y, a, b, gap=.03):
    if b is None or np.isnan(b):
        ax.scatter([a], [y], s=900, **OLD); ax.text(a + gap + .01, y, f"{a:.0%}", va="center", fontsize=36, fontweight="bold", color=DARK); return
    lo, hi = min(a, b), max(a, b)
    ax.plot([a, b], [y, y], color=GRAY, lw=8, zorder=1); ax.scatter([a], [y], s=900, **OLD); ax.scatter([b], [y], s=1000, color=PURPLE, ec="white", lw=3, zorder=3)
    ax.text(lo - gap, y, f"{lo:.0%}", va="center", ha="right", fontsize=36, fontweight="bold", color=DARK); ax.text(hi + gap, y, f"{hi:.0%}", va="center", fontsize=36, fontweight="bold", color=DARK)

def key(fig, **k):
    h = [plt.Line2D([], [], color="white", marker="D", mec=PURPLE, mew=5, ms=20, lw=0, label="original cutoff"), plt.Line2D([], [], color=PURPLE, marker="o", ms=24, lw=0, label=f"reset with {N} local typical children")]
    fig.legend(handles=h, loc="upper center", frameon=False, handletextpad=.2, columnspacing=1.2, **k)

def fig_reset(t):
    fig, ax = canvas(2188, 660, ncols=2, sharey=True); fig.subplots_adjust(left=.175, right=.865, top=.86, bottom=.19, wspace=.07)
    for x, c, n in ((ax[0], "caught", "Impaired children caught"), (ax[1], "false", "Typical children flagged by mistake")):
        for i, l in enumerate(t.index): dumbbell(x, 2 - i, t[c + "0"][l], t[c + "1"][l], .058)
        x.set_xlim(-.09, 1.1); x.set_ylim(-.5, 2.5); x.set_xticks(*PCT); x.set_xlabel(n, fontsize=32, fontweight="bold"); x.tick_params(axis="y", length=0); x.spines["left"].set_visible(False)
    ax[0].set_yticks([]); T = ax[0].get_yaxis_transform()
    for i, (l, n) in enumerate(zip(t.index, ("Home lab (Canada)", "New lab (USA)", "New lab, teens (UK)"))):
        ax[0].text(-.02, 2.14 - i, n, transform=T, ha="right", va="center", fontsize=27, fontweight="bold")
        ax[0].text(-.02, 1.8 - i, f"{int(t.imp[l] + t.typ[l])} {dict(home='transcripts', usa='children', uk='teens')[l]}\n({int(t.imp[l])} impaired)", transform=T, ha="right", va="center", fontsize=24, linespacing=1.05)
        fig.text(.935, ax[0].get_position().y0 + (2.5 - i) / 3 * ax[0].get_position().height, f"{t.auc[l]:.2f}", ha="center", va="center", fontsize=36, fontweight="bold")
    fig.text(.935, .10, "How well it\nsorts (AUC)", ha="center", va="center", fontsize=28, fontweight="bold", linespacing=1.05)
    key(fig, bbox_to_anchor=(.51, 1.0), ncol=2, fontsize=30); save(fig, "fig19_reset_60.png")

def fig_local(p, y):
    ns = (10, 15, 20, 30, 45, 60, 80, 100, 150, 200); R = [reset(p, y, n) for n in ns]
    fig, ax = canvas(1080, 600); fig.subplots_adjust(left=.12, right=.965, top=.96, bottom=.2)
    for j, c, n, yy in ((0, PURPLE, "impaired children caught", .91), (1, MID, "typical children flagged by mistake", .145)):
        ax.fill_between(ns, [np.percentile(r[:, j], 5) for r in R], [np.percentile(r[:, j], 95) for r in R], color=c, alpha=.22, lw=0); ax.plot(ns, [r[:, j].mean() for r in R], color=c, lw=6, ls="-" if j == 0 else (0, (3, 1))); ax.text(200, yy, n, ha="right", fontsize=26, fontweight="bold")
    ax.axvline(N, color=DARK, lw=3, ls=":"); ax.set_ylim(0, 1); ax.set_xlim(8, 202); ax.set_xticks([10, 30, 60, 100, 150, 200]); ax.set_yticks(*PCT)
    ax.set_xlabel("Local typical children used for the reset (USA)", fontsize=27); ax.text(200, .03, "shaded: 9 of 10 random groups", ha="right", fontsize=25); save(fig, "fig20_local_60.png")

def bars(ax, y, u, k):
    for j, c, m, dy in ((0, MID, "D", .19), (1, PURPLE, "o", -.19)):
        lo, hi = u[f"{k}{j}_lo"], u[f"{k}{j}_hi"]; ax.plot([lo, hi], [y + dy] * 2, color=c, lw=7, alpha=.4, solid_capstyle="round", zorder=1)
        ax.scatter([u[f"{k}{j}"]], [y + dy], s=560, **(OLD if j == 0 else dict(color=c, marker=m, ec="white", lw=2.5, zorder=3))); ax.text(hi + .02, y + dy, f"{u[f'{k}{j}']:.0%}", va="center", fontsize=32, fontweight="bold")

def fig_bias(t):
    u = t.loc["usa"]; fig, ax = canvas(1080, 600); fig.subplots_adjust(left=.27, right=.965, top=.82, bottom=.235)
    for i, (k, n) in enumerate((("black", "Black"), ("white", "White"))): bars(ax, 1 - i, u, k)
    ax.set_yticks([1, 0]); ax.set_yticklabels([f"Black children\n({int(u.n_black)} typical)", f"White children\n({int(u.n_white)} typical)"], fontsize=28); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.set_ylim(-.55, 1.55); ax.set_xlim(0, .84); ax.set_xticks([0, .25, .5, .75]); ax.set_xticklabels(["0%", "25%", "50%", "75%"]); ax.set_xlabel("Typical children flagged by mistake\n(USA, bars: 95% intervals)", fontsize=25)
    key(fig, bbox_to_anchor=(.5, 1.0), ncol=1, fontsize=26, labelspacing=.25); save(fig, "fig21_bias_60.png")

def fig_children():
    R = [("Home lab, Canada", "ages 4-9", 345, 72, "children"), ("New lab, USA", "ages 5-11", 664, 171, "children"), ("New lab, UK", "ages 13-15", 118, 19, "teens"),
         ("Real recordings, Canada", "same home-lab children", 290, 54, "recordings"), ("New language, Dutch", "ages 6-8", 120, 60, "children")]
    fig, ax = canvas(1040, 780); fig.subplots_adjust(left=.03, right=.97, top=.92, bottom=.02); ax.axis("off"); ax.set_xlim(0, 860); ax.set_ylim(-4.75, .75)
    for i, (n, a, k, m, u) in enumerate(R):
        ax.text(0, -i + .36, n, fontsize=29, fontweight="bold", va="center"); ax.text(860, -i + .36, a, fontsize=25, va="center", ha="right")
        ax.barh(-i, m, height=.36, color=PURPLE); ax.barh(-i, k - m, left=m, height=.36, color=GRAY); ax.text(k + 10, -i, f"{k} {u}", fontsize=27, va="center")
    h = [plt.Rectangle((0, 0), 1, 1, color=PURPLE, label="language disorder"), plt.Rectangle((0, 0), 1, 1, color=GRAY, label="typical")]
    fig.legend(handles=h, loc="upper center", ncol=2, frameon=False, fontsize=26, bbox_to_anchor=(.5, 1.01), handlelength=1, handletextpad=.4); save(fig, "fig22_children.png")

def fig_pipeline():
    fig, ax = canvas(1040, 420); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(420, 0)
    def box(x, y, w, h, s, c=PALE, tc=DARK, fs=27): ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc=c, ec=DARK, lw=1.5)); ax.text(x + w / 2, y + h / 2, s, ha="center", va="center", fontsize=fs, color=tc, linespacing=1.1)
    for i, s in enumerate(("words per sentence", "word parts per sentence", "vocabulary variety", "age")): box(8, 12 + i * 101, 430, 88, s, fs=26, c="white")
    ar = lambda x0, x1: ax.annotate("", (x1, 210), (x0, 210), arrowprops=dict(arrowstyle="-|>,head_width=.45,head_length=.7", lw=2.5, color=DARK))
    ar(446, 508); box(512, 130, 200, 160, "one\nscore", "white", DARK, 32); ar(720, 782)
    box(786, 70, 246, 118, "above cutoff:\nflag", MID, DARK); box(786, 232, 246, 118, "below cutoff:\nclear", "white"); save(fig, "fig23_how_it_works.png")

def fig_tests():
    T = [("Real recordings, nobody helping", "0.88 vs 0.82 typed", "P"), ("Story changes flags (USA)", "59-75%, p < 0.0001", "P"), ("Story matters, order held fixed (Canada)", "11 points, p = 0.028", "P"),
         ("English screen on Dutch children", "0.72, needed 0.75", "F"), ("Dropping vocabulary shrinks racial gap", "\u22128 points [\u221219, +4]", "F"), ("Rebuild sentence breaks from words", "lost 0.06, limit 0.04", "F"),
         ("Mix of stories is more consistent", "not clear, p = 0.059", "F"), ("Matching story is closest to home lab", "no difference", "F"), ("Tester changes scores", "no clear effect, p = 0.12", "F"), ("Typist changes scores", "no clear effect, p = 0.15", "F"),
         ("Stop reading once the screen is sure", "no better", "F"), ("Pitch separates toddler from parent", "too much overlap", "F"), ("Voice filter, first step", "15.5 months off, limit 6", "F"),
         ("One sentence rule closes the lab gap", "result was built in", "R"), ("Best measure depends on language type", "Mandarin broke it", "R")]
    fig, ax = canvas(1040, 1390); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(1390, 0)
    G = (("P", "Passed (3)", True), ("F", "Failed (10)", False), ("R", "Taken back (2)", False)); H = (1390 - 3 * 78) / len(T); y = 0
    for g, title, _ in G:
        ax.text(0, y + 50, title, fontsize=32, fontweight="bold", va="center"); y += 78; ax.plot([0, 1040], [y] * 2, color=DARK, lw=2)
        for n, r, k in T:
            if k != g: continue
            ax.text(0, y + H / 2 - 17, n, fontsize=27, va="center"); ax.text(24, y + H / 2 + 19, r, fontsize=24.5, va="center", color="#444444"); y += H
            ax.plot([0, 1040], [y] * 2, color=GRAY, lw=1.2)
    save(fig, "fig24_every_test.png")

def fig_same_child():
    d = pd.read_csv(os.path.join(fm.RES, "story_position.csv")); v = [float(d[d.test == f"S3 {k}"].effect.iloc[0]) for k in ("first 5 sentences", "first 10 sentences", "whole set")]
    ci = [(.32, .49), (.48, .63), (.75, .83)]   # 95% intervals logged in PROJECT_HANDOFF ISS-43
    fig, ax = canvas(1040, 520); fig.subplots_adjust(left=.17, right=.98, top=.95, bottom=.2)
    ax.bar(range(3), v, color=[GRAY, MID, PURPLE], width=.62)
    for i, (a, (l, h)) in enumerate(zip(v, ci)): ax.plot([i, i], [l, h], color=DARK, lw=4); ax.text(i, h + .03, f"{a:.2f}", ha="center", fontsize=34, fontweight="bold")
    ax.axhline(1, color=DARK, lw=2.5, ls=":"); ax.text(-.42, .985, "1.0 = children ranked the same both times", fontsize=25, va="top"); ax.set_ylim(0, 1.05); ax.set_yticks([0, .5, 1]); ax.set_ylabel("Rank agreement\n(sentence length)", fontsize=25)
    ax.set_xticks(range(3)); ax.set_xticklabels(["5 sentences", "10 sentences", "3 whole stories"], fontsize=27); save(fig, "fig25_same_child.png")

def fig_seven():
    fig, ax = canvas(1040, 430); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(430, 0)
    for i in range(100):
        ax.add_patch(Circle((36 + (i % 20) * 51, 45 + (i // 20) * 85), 19, fc=PURPLE if i < 7 else "white", ec=PURPLE, lw=2))
    save(fig, "fig26_seven_in_100.png")

def fig_recordings():
    a, c = [pd.read_csv(os.path.join(fm.RES, n)) for n in ("enni_audio.csv", "enni_audio_cutoff.csv")]; K = (("typed", "A", MID, "D", .17), ("recording", "D", PURPLE, "o", -.17))
    fig, (l, r) = canvas(2000, 816, ncols=2, gridspec_kw=dict(wspace=.62, width_ratios=[1, 1.15])); fig.subplots_adjust(left=.105, right=.985, top=.9, bottom=.17)
    def mark(ax, x, lo, hi, y, col, mk, s): ax.plot([lo, hi], [y, y], color=col, lw=7, solid_capstyle="round", zorder=1); ax.scatter([x], [y], s=480, color="white" if mk == "D" else PURPLE, marker=mk, ec=PURPLE, lw=4, zorder=3); ax.text(hi + .02, y, s, va="center", fontsize=29, fontweight="bold")
    for i, m in enumerate(("AS IS", "OTHER LAB")):
        for _, v, col, mk, dy in K: z = a[a.version.str.startswith(v) & (a.screen == m)].iloc[0]; mark(l, z.auc, z.lo, z.hi, 1 - i + dy, col, mk, f"{z.auc:.2f}")
    l.set_yticks([1, 0]); l.set_yticklabels(["Built in the\nsame lab", "Built in\nanother lab"]); l.set_xlim(.5, 1.03); l.set_ylim(-.6, 1.6); l.set_xticks([.5, .75, 1]); l.set_xticklabels(["0.5\n(guessing)", "0.75", "1.0\n(perfect)"]); l.set_xlabel("How well it sorts children (AUC)", fontweight="bold", fontsize=27)
    rows = [("Caught,\nsame-lab cutoff", "ENNI", "caught", "caught"), ("Caught,\nother-lab cutoff", "Gillam", "caught", "caught"), ("False alarms,\nsame-lab cutoff", "ENNI", "false_alarms", "fa"), ("False alarms,\nother-lab cutoff", "Gillam", "false_alarms", "fa")]
    for i, (_, s, m, e) in enumerate(rows):
        z = c[(c.screen == s) & (c.cutoff == "board rule")].set_index("input")
        for k, _v, col, mk, dy in K: q = z.loc[k]; mark(r, q[m], q[e + "_lo"], q[e + "_hi"], 3 - i + dy * 1.25, col, mk, f"{q[m]:.0%}")
    r.axhline(1.5, color=GRAY, lw=2, ls=":"); r.set_yticks([3, 2, 1, 0]); r.set_yticklabels([x[0] for x in rows]); r.set_xlim(0, 1.17); r.set_ylim(-.5, 3.5); r.set_xticks(*PCT); r.set_xlabel("Children flagged at each lab's cutoff", fontweight="bold", fontsize=27)
    for x in (l, r): x.tick_params(axis="y", length=0); x.spines["left"].set_visible(False)
    h = [plt.Line2D([], [], color="white", marker="D", ms=19, mec=PURPLE, mew=4, lw=0, label="typed by a person"), plt.Line2D([], [], color=PURPLE, marker="o", ms=21, mec=PURPLE, mew=2, lw=0, label="recording, nobody helping")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(.0, 1.01), ncol=2, frameon=False, fontsize=28, handletextpad=.3, columnspacing=1.4); fig.text(.985, .965, "words-only screen, 290 recordings (54 impaired)", ha="right", va="center", fontsize=26); save(fig, "fig27_recordings.png")

def fig_validation():
    fig, ax = canvas(1040, 396); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(396, 0)
    box = lambda x, y, w, h, s, c, tc, fs: (ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc=c, ec=DARK, lw=1.5)), ax.text(x + w / 2, y + h / 2, s, ha="center", va="center", fontsize=fs, color=tc, linespacing=1.15))
    for i in range(5): box(8 + i * 112, 90, 102, 150, "test" if i == 4 else "train", MID if i == 4 else "white", DARK, 26)
    ax.annotate("", (650, 165), (578, 165), arrowprops=dict(arrowstyle="-|>,head_width=.45,head_length=.7", lw=2.5, color=DARK)); box(660, 90, 372, 150, "782 new children\n2 other labs", MID, DARK, 30)
    ax.text(287, 285, "345 children, 5 rounds,\neach child tested once left out", ha="center", va="top", fontsize=25, linespacing=1.15); ax.text(846, 285, "never trained on", ha="center", va="top", fontsize=25)
    ax.text(287, 45, "Home lab", ha="center", va="center", fontsize=28, fontweight="bold"); ax.text(846, 45, "New labs", ha="center", va="center", fontsize=28, fontweight="bold"); save(fig, "fig28_validation.png")

if __name__ == "__main__":
    t, p, y = numbers(); fig_reset(t); fig_local(p, y); fig_bias(t); fig_children(); fig_pipeline(); fig_tests(); fig_same_child(); fig_seven(); fig_recordings(); fig_validation()
