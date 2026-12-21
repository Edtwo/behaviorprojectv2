#!/usr/bin/env python3
# FirstWords - figures for the 48 x 48 in board (Canva page "Board v3 draft 48x48")
# (code written by Claude, 2026-12-21; the team writes every heading, finding and conclusion on the board itself)
# Every figure is drawn at its exact printed size, so font sizes below are printed point sizes (minimum 24).
# The local reset uses 60 typical children everywhere (the older fig15 used 30).
#   fig19_reset_60.png   caught AND falsely flagged, original cutoff vs reset, three labs
#   fig20_local_60.png   how many local typical children the reset needs (Gillam)
#   fig21_bias_60.png    typical Black and white children falsely flagged, before and after the reset (Gillam)
#   fig22_children.png   who was tested        (the screen's steps are drawn in Canva, "At a glance")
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
# Bare-bones look: no box, no grid, no legend frame; plain bars, dots and lines with the number written beside them.
BLUE, DARK, GRAY, RED = "#0072BD", "#000000", "#A6A6A6", "#A2142F"
plt.rcParams.update({"savefig.bbox": None, "font.sans-serif": ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"],
                     "font.size": 28, "axes.labelsize": 28, "xtick.labelsize": 28, "ytick.labelsize": 28,
                     "text.color": "black", "axes.labelcolor": "black", "xtick.color": "black", "ytick.color": "black", "axes.edgecolor": "black", "axes.linewidth": 2.5,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.spines.bottom": False, "axes.grid": False,
                     "xtick.major.size": 0, "ytick.major.size": 0, "xtick.top": False, "ytick.right": False, "xtick.major.pad": 9, "ytick.major.pad": 12, "axes.labelweight": "normal",
                     "savefig.transparent": False, "savefig.facecolor": "white", "figure.facecolor": "white", "axes.facecolor": "white"})
N, Q, REPS, PX = 60, 0.65, 4000, 96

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

def words(fig, y, items, fs=30):
    """Plain coloured words instead of a legend."""
    for x, t, c in items: fig.text(x, y, t, color=c, fontsize=fs, fontweight="bold", va="center")

def pair(ax, y, vals, ci=None, fmt="{:.0%}", h=.34, fs=34):
    """Two plain bars (gray, then blue) with the number at the end."""
    for j, (v, c) in enumerate(zip(vals, (GRAY, BLUE))):
        if v is None or np.isnan(v): continue
        yy = y + (.5 - j) * (h + .02) if not np.isnan(vals[1]) else y; end = v
        ax.barh(yy, v, height=h, color=c)
        if ci: ax.plot(ci[j], [yy] * 2, color=DARK, lw=2.5); end = max(v, ci[j][1])
        ax.text(end + .015, yy, fmt.format(v), va="center", fontsize=fs, fontweight="bold")

def fig_reset(t):
    fig, ax = canvas(1480, 735, ncols=2, sharey=True); fig.subplots_adjust(left=.2, right=.99, top=.8, bottom=.02, wspace=.1)
    for x, c, n in ((ax[0], "caught", "Impaired children caught"), (ax[1], "false", "Typical children flagged")):
        for i, l in enumerate(t.index): pair(x, 2 - i, (t[c + "0"][l], t[c + "1"][l]))
        x.set_xlim(0, 1.14); x.set_ylim(-.5, 2.5); x.set_xticks([]); x.set_title(n, fontsize=28, fontweight="bold", loc="left", pad=10); x.axvline(0, color=DARK, lw=2.5)
    ax[0].set_yticks([2, 1, 0]); ax[0].set_yticklabels(["Home lab,\nCanada", "New lab,\nUSA", "New lab,\nUK teens"])
    words(fig, .955, ((.2, "Original cutoff", "#6E6E6E"), (.42, f"Reset with {N} local typical children", BLUE))); save(fig, "fig19_reset_60.png")

def fig_local(p, y):
    ns = (10, 15, 20, 30, 45, 60, 80, 100, 150, 200); R = [reset(p, y, n) for n in ns]
    fig, ax = canvas(1080, 385); fig.subplots_adjust(left=.125, right=.965, top=.97, bottom=.27)
    for j, c, n, dy in ((0, BLUE, "impaired children caught", .07), (1, RED, "typical children flagged by mistake", .13)):
        for q in (5, 95): ax.plot(ns, [np.percentile(r[:, j], q) for r in R], color=c, lw=2)   # 9 of 10 random groups fall between
        v = [r[:, j].mean() for r in R]; ax.plot(ns, v, color=c, lw=7); ax.text(200, v[-1] + dy, n, ha="right", va="bottom", color=c, fontsize=28, fontweight="bold")
    ax.set_ylim(0, 1.12); ax.set_xlim(8, 202); ax.set_xticks([10, N, 100, 150, 200]); ax.set_yticks([0, .5, 1], ["0%", "50%", "100%"]); ax.spines["bottom"].set_visible(True)
    ax.set_xlabel("Local typical children (thin lines: 9 in 10 groups)"); save(fig, "fig20_local_60.png")

def fig_bias(t):
    u = t.loc["usa"]; fig, ax = canvas(1080, 385); fig.subplots_adjust(left=.27, right=.98, top=.86, bottom=.12)
    for i, k in enumerate(("black", "white")): pair(ax, 1 - i, (u[k + "0"], u[k + "1"]), [(u[f"{k}{j}_lo"], u[f"{k}{j}_hi"]) for j in (0, 1)])
    ax.set_yticks([1, 0]); ax.set_yticklabels([f"Black children\n({int(u.n_black)} typical)", f"White children\n({int(u.n_white)} typical)"]); ax.axvline(0, color=DARK, lw=2.5); ax.set_ylim(-.5, 1.5); ax.set_xlim(0, .82); ax.set_xticks([])
    words(fig, .94, ((.27, "Original cutoff", "#6E6E6E"), (.55, "After the reset", BLUE)), 28); fig.text(.27, .05, "thin lines: 95% intervals", fontsize=24, va="center"); save(fig, "fig21_bias_60.png")

def fig_children():
    R = [("Home lab, Canada", 345, 72, "children, ages 4-9"), ("New lab, USA", 664, 171, "children, ages 5-11"), ("New lab, UK", 118, 19, "teens, ages 13-15"),
         ("Recordings, same Canada lab", 290, 54, "recordings, ages 4-9"), ("New language, Dutch", 120, 60, "children, ages 6-8")]
    fig, ax = canvas(1040, 780); fig.subplots_adjust(left=.01, right=.99, top=.91, bottom=.01); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(-4.4, .62)
    for i, (n, k, m, u) in enumerate(R):
        ax.text(0, -i + .38, n, fontsize=31, fontweight="bold", va="center"); ax.text(1040, -i + .38, f"{k} {u}", fontsize=28, va="center", ha="right")
        ax.barh(-i, m * 1.5, height=.34, color=BLUE); ax.barh(-i, (k - m) * 1.5, left=m * 1.5, height=.34, color=GRAY)
    words(fig, .965, ((.01, "Language disorder", BLUE), (.4, "Typical", "#6E6E6E"))); save(fig, "fig22_children.png")

def fig_tests():
    T = [("Real recordings, nobody helping", "0.88 vs 0.82 typed", "P"), ("Story changes flags (USA)", "59-75%, p < 0.0001", "P"), ("Story matters, order held fixed (Canada)", "11 points, p = 0.028", "P"),
         ("English screen on Dutch children", "0.72, needed 0.75", "F"), ("Dropping vocabulary shrinks racial gap", "\u22128 points [\u221219, +4]", "F"), ("Rebuild sentence breaks from words", "lost 0.06, limit 0.04", "F"),
         ("Mix of stories is more consistent", "not clear, p = 0.059", "F"), ("Matching story is closest to home lab", "no difference", "F"), ("Tester changes scores", "no clear effect, p = 0.12", "F"), ("Typist changes scores", "no clear effect, p = 0.15", "F"),
         ("Stop reading once the screen is sure", "no better", "F"), ("Pitch separates toddler from parent", "too much overlap", "F"), ("Voice filter, first step", "15.5 months off, limit 6", "F"),
         ("One sentence rule closes the lab gap", "result was built in", "R"), ("Best measure depends on language type", "Mandarin broke it", "R")]
    S = {"P": ("PASSED", BLUE), "F": ("FAILED", RED), "R": ("RETRACTED", "#6E6E6E")}
    fig, ax = canvas(1040, 1400); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(1400, 0); H = 1400 / len(T)
    for i, (n, r, k) in enumerate(T):
        y = i * H + H / 2; ax.text(0, y - 19, S[k][0], fontsize=26, fontweight="bold", color=S[k][1], va="center")
        ax.text(232, y - 19, n, fontsize=27, fontweight="bold", va="center"); ax.text(232, y + 21, r, fontsize=26, va="center")
    save(fig, "fig24_every_test.png")

def fig_same_child():
    d = pd.read_csv(os.path.join(fm.RES, "story_position.csv")); v = [float(d[d.test == f"S3 {k}"].effect.iloc[0]) for k in ("first 5 sentences", "first 10 sentences", "whole set")]
    ci = [(.32, .49), (.48, .63), (.75, .83)]   # 95% intervals logged in PROJECT_HANDOFF ISS-43
    fig, ax = canvas(1040, 550); fig.subplots_adjust(left=.01, right=.99, top=.99, bottom=.2)
    ax.bar(range(3), v, color=BLUE, width=.6); ax.axhline(0, color=DARK, lw=2.5)
    for i, (a, (l, h)) in enumerate(zip(v, ci)): ax.plot([i, i], [l, h], color=DARK, lw=2.5); ax.text(i, h + .02, f"{a:.2f}", ha="center", fontsize=40, fontweight="bold")
    ax.set_ylim(0, .96); ax.set_yticks([]); ax.set_xticks(range(3)); ax.set_xticklabels(["5 sentences", "10 sentences", "3 whole stories"], fontsize=31)
    fig.text(.5, .04, "rank agreement (1 = same order both times), 95% intervals", ha="center", va="center", fontsize=25); save(fig, "fig25_same_child.png")

def fig_seven():
    fig, ax = canvas(760, 400); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 760); ax.set_ylim(400, 0)
    for i in range(100):
        x, y = 19 + (i % 20) * 38, 24 + (i // 20) * 80; c = BLUE if i < 7 else "#C8C8C8"
        ax.add_patch(Circle((x, y), 11, color=c, lw=0)); ax.add_patch(FancyBboxPatch((x - 13, y + 14), 26, 28, boxstyle="round,pad=0,rounding_size=10", color=c, lw=0))
    save(fig, "fig26_seven_in_100.png")

def fig_recordings():
    a, c = [pd.read_csv(os.path.join(fm.RES, n)) for n in ("enni_audio.csv", "enni_audio_cutoff.csv")]
    fig, (l, r) = canvas(1480, 715, ncols=2, gridspec_kw=dict(wspace=.62, width_ratios=[1, 1.15])); fig.subplots_adjust(left=.125, right=.99, top=.81, bottom=.07)
    for i, m in enumerate(("AS IS", "OTHER LAB")):
        z = [a[a.version.str.startswith(v) & (a.screen == m)].iloc[0] for v in ("A", "D")]; pair(l, 1 - i, [q.auc for q in z], [(q.lo, q.hi) for q in z], "{:.2f}", h=.3)
    l.set_yticks([1, 0]); l.set_yticklabels(["Built in\nsame lab", "Built in\nother lab"]); l.set_xlim(0, 1.2); l.set_ylim(-.5, 1.5); l.set_title("How well it sorts (AUC)", fontsize=28, fontweight="bold", loc="left", pad=8)
    rows = [("Caught,\nsame-lab cutoff", "ENNI", "caught", "caught"), ("Caught,\nother-lab cutoff", "Gillam", "caught", "caught"), ("False alarms,\nsame-lab cutoff", "ENNI", "false_alarms", "fa"), ("False alarms,\nother-lab cutoff", "Gillam", "false_alarms", "fa")]
    for i, (_, s, m, e) in enumerate(rows):
        z = c[(c.screen == s) & (c.cutoff == "board rule")].set_index("input"); z = [z.loc[k] for k in ("typed", "recording")]; pair(r, 3 - i, [q[m] for q in z], [(q[e + "_lo"], q[e + "_hi"]) for q in z], fs=30)
    r.set_yticks([3, 2, 1, 0]); r.set_yticklabels([x[0] for x in rows], fontsize=26); r.set_xlim(0, 1.2); r.set_ylim(-.5, 3.5); r.set_title("Children flagged", fontsize=28, fontweight="bold", loc="left", pad=8)
    for x in (l, r): x.set_xticks([]); x.axvline(0, color=DARK, lw=2.5)
    words(fig, .955, ((.125, "Typed by a person", "#6E6E6E"), (.385, "Recording, nobody helping", BLUE))); fig.text(.125, .03, "words-only screen; thin lines: 95% intervals", fontsize=24, va="center"); save(fig, "fig27_recordings.png")

def fig_validation():
    fig, ax = canvas(1040, 740); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(740, 0)
    def box(x, y, w, h, s, c, fs): ax.add_patch(plt.Rectangle((x, y), w, h, color=c, lw=0)); ax.text(x + w / 2, y + h / 2, s, ha="center", va="center", fontsize=fs, fontweight="bold", color="white" if c == BLUE else DARK, linespacing=1.2)
    ax.text(0, 28, "Home lab: 345 children, 5 rounds", va="center", fontsize=32, fontweight="bold")
    for i in range(5): box(i * 211, 65, 196, 150, "test" if i == 4 else "train", BLUE if i == 4 else "#D9D9D9", 32)
    ax.text(0, 250, "each child tested once, while left out of training", va="center", fontsize=28)
    ax.annotate("", (520, 385), (520, 290), arrowprops=dict(arrowstyle="-|>,head_width=.8,head_length=1", lw=6, color=DARK))
    ax.text(0, 425, "New labs: never trained on", va="center", fontsize=32, fontweight="bold"); box(0, 465, 512, 170, "664 children\nUSA", BLUE, 36); box(528, 465, 512, 170, "118 teens\nUK", BLUE, 36)
    ax.text(0, 675, "782 new children in total", va="center", fontsize=28); save(fig, "fig28_validation.png")

if __name__ == "__main__":
    t, p, y = numbers(); fig_reset(t); fig_local(p, y); fig_bias(t); fig_children(); fig_tests(); fig_same_child(); fig_seven(); fig_recordings(); fig_validation()
