#!/usr/bin/env python3
# FirstWords - board figures for the self-setup story screen (code written by Claude, 2026-12-22)
# Drawn at printed size, like poster_figures_board48.py. The intervals here were worked out AFTER the Russian run, on
# children already analysed, so they describe; they are not a new test.
#   fig29_setup_places.png  sorting in four places: set up from 60 typical children vs trained on diagnosed children
#   fig30_setup_size.png    how much the share of typical children flagged moves with the size of the setup group
#   fig31_who_is_flagged.png typical children wrongly flagged: Black/white (USA), bilingual/one language (Russian)
#   fig32_every_test.png    every test with a pass mark set first, Russian added
#   fig33_children.png      who was tested, Russian added
#   fig34_how_it_works.png  how the setup and the tests were done
# USAGE: .venv/bin/python src/poster_figures_setup.py --numbers   (about a minute; results/story_screen_setup.csv)
#        .venv/bin/python src/poster_figures_setup.py             (draws from the saved numbers)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results"); CSV = os.path.join(RES, "story_screen_setup.csv")
QUOTA = dict(ENNI=10, Gillam=12, Dutch=20)

def numbers(which):
    import ext_story_screen as x
    k = x.dutch() if which == "Dutch" else x.english(which); q = QUOTA[which]; b = x.Bank(k); P = x.present(k, home=which == "ENNI")
    only = np.array([c.get("setup_only", False) for c in k]); rng = np.random.default_rng(x.SEED); lohi = lambda v: np.nanpercentile(v, [2.5, 97.5]); A, F, R = [], [], []
    def left(su): return np.where(~np.isin(b.id, b.id[su]) & ~only & b.scorable)[0]
    for d in range(600):          # each round: a new setup group AND the test children drawn again, by child
        su = x.draw(b, rng, quota=q); te = left(su); y = b.y[te]; s = b.score(b.z(su), "T2", te); kids, inv = np.unique(b.id[te], return_inverse=True)
        n = np.bincount(rng.integers(0, len(kids), len(kids)), minlength=len(kids))[inv]; t = np.repeat(np.arange(len(te)), n)
        A.append((x.auc(y, s), x.auc(y, P[te]), x.auc(y[t], s[t]), x.auc(y[t], P[te][t])))
        if d < 200: f = b.flags(su, "T2", te); F.append((np.nanmean(f[y == 1]), np.nanmean(f[y == 0]), np.nanmean(f[t][y[t] == 1]), np.nanmean(f[t][y[t] == 0])))
    A, F = np.array(A), np.array(F)
    for n, v, w in (("tool AUC", A[:, 0], A[:, 2]), ("present AUC", A[:, 1], A[:, 3]), ("AUC difference", A[:, 0] - A[:, 1], A[:, 2] - A[:, 3]), ("caught at own line", F[:, 0], F[:, 2]), ("typical flagged at own line", F[:, 1], F[:, 3])):
        R.append(dict(data=which, what=n, n=60, value=v.mean(), lo=lohi(w)[0], hi=lohi(w)[1]))
    if which == "Dutch": return R

    for m in (4, 6, 10, 15):      # children per age year; the smallest age year limits how far this can go
        f = []
        for _ in range(150):
            try: su = x.draw(b, rng, quota=m)
            except ValueError: break
            te = left(su); te = te[b.y[te] == 0]; f.append(np.nanmean(b.flags(su, "T2", te)))
        if len(f) == 150: R.append(dict(data=which, what="typical flagged, setup size", n=len(su), value=np.mean(f), lo=np.percentile(f, 5), hi=np.percentile(f, 95)))
    if which == "Gillam":
        eth = np.array([c["eth"] for c in k], object); h, n = np.zeros(len(k)), np.zeros(len(k))
        for _ in range(200):
            su = x.draw(b, rng, quota=q); te = left(su); te = te[b.y[te] == 0]; f = b.flags(su, "T2", te); h[te] += np.nan_to_num(f); n[te] += ~np.isnan(f)
        for g, l in (("African American", "typical Black flagged at own line"), ("European American", "typical white flagged at own line")):
            v = (h / np.maximum(n, 1))[(eth == g) & (n > 0)]; c = lohi([rng.choice(v, len(v)).mean() for _ in range(2000)]); R.append(dict(data=which, what=l, n=len(v), value=v.mean(), lo=c[0], hi=c[1]))
    return R

def draw():
    import poster_figures_board48 as s
    plt, B, G, K, RED, canvas, save, words = s.plt, s.BLUE, s.GRAY, s.DARK, s.RED, s.canvas, s.save, s.words
    d = pd.read_csv(CSV); ru = pd.read_csv(os.path.join(RES, "story_screen_russian.csv")).set_index("what")
    get = lambda w, l: d[(d.data == w) & (d.what == l)].iloc[0]
    # 29 four places
    fig, ax = canvas(1480, 735); fig.subplots_adjust(left=.235, right=.97, top=.86, bottom=.17); rows = []
    for w, n in (("ENNI", "Canada\n(English)"), ("Gillam", "USA\n(English)"), ("Dutch", "Netherlands\n(Dutch)")): rows.append((n, get(w, "tool AUC"), get(w, "present AUC")))
    rows.append(("Russia\n(locked test)", ru.loc["PRIMARY AUC, T2"], ru.loc["S1 present English screen AUC"]))
    for i, (n, t, p) in enumerate(rows):
        for v, dy, c in ((t, .17, B), (p, -.17, "#7A7A7A")):
            y = 3 - i + dy; ax.plot([v.lo, v.hi], [y, y], color=c, lw=5); ax.plot(v.value, y, "o", ms=20, color=c); ax.text(1.0, y, f"{v.value:.2f}", va="center", ha="right", fontsize=34, fontweight="bold", color=c)
    ax.axvline(.75, color=K, lw=2.5, ls=(0, (4, 3))); ax.axvline(.5, color=K, lw=2.5); ax.set_xlim(.44, 1.0); ax.set_ylim(-.5, 3.5); ax.set_yticks([3, 2, 1, 0]); ax.set_yticklabels([r[0] for r in rows], fontsize=30)
    ax.set_xticks([.5, .75]); ax.set_xticklabels(["0.50\ncoin flip", "0.75\npass mark"], fontsize=27)
    words(fig, .945, ((.1, "Set up with 60 typical children", B), (.55, "Trained on diagnosed children", "#6E6E6E")), 28); fig.text(.985, .06, "AUC, 95% intervals", ha="right", fontsize=24); save(fig, "fig29_setup_places.png")
    # 30 setup size
    fig, ax = canvas(1080, 385); fig.subplots_adjust(left=.125, right=.97, top=.97, bottom=.27); z = d[d.what == "typical flagged, setup size"]
    for w, c, n, dx in (("ENNI", B, "Canada", -1), ("Gillam", RED, "USA", 1)):
        q = z[z.data == w].sort_values("n"); ax.vlines(q.n + dx, q.lo, q.hi, color=c, lw=5); ax.plot(q.n + dx, q.value, "o", ms=15, color=c)
    ax.axhline(.2, color=K, lw=2.5, ls=(0, (4, 3))); ax.text(100, .11, "aim: 20%", ha="right", va="top", fontsize=26); words(fig, .92, ((.6, "Canada", B), (.78, "USA", RED)), 28)
    ax.set_ylim(0, .6); ax.set_yticks([0, .25, .5], ["0%", "25%", "50%"]); ax.set_xlim(12, 101); t = sorted(set(z.n)); ax.set_xticks([20, 40, 60, 80, 100]); ax.spines["bottom"].set_visible(True); ax.set_xlabel("Typical children in setup (lines: 9 in 10 groups)"); save(fig, "fig30_setup_size.png")
    # 31 who is flagged by mistake
    a = [get("Gillam", "typical Black flagged at own line"), get("Gillam", "typical white flagged at own line")]; bi = ru[ru.index.str.contains("bilingual")].iloc[0]; mo = ru.loc["D5 typical children flagged (about 20% by design)"]
    fig, ax = canvas(1080, 385); fig.subplots_adjust(left=.36, right=.98, top=.99, bottom=.1)
    for y, v, n in ((3.35, a[0], f"Black, USA ({int(a[0].n)})"), (2.5, a[1], f"White, USA ({int(a[1].n)})"), (.95, bi, "Two languages (29)"), (.1, mo, "Russian only (40)")):
        c = B if y in (3.35, .95) else G; ax.barh(y, v.value, height=.68, color=c); ax.plot([v.lo, v.hi], [y, y], color=K, lw=2.5); ax.text(v.hi + .015, y, f"{v.value:.0%}", va="center", fontsize=34, fontweight="bold"); ax.text(-.012, y, n, ha="right", va="center", fontsize=28)
    ax.set_yticks([]); ax.set_xticks([]); ax.axvline(0, color=K, lw=2.5); ax.set_xlim(0, .85); ax.set_ylim(-.35, 3.8); fig.text(.36, .045, "thin lines: 95% intervals", fontsize=24, va="center"); save(fig, "fig31_who_is_flagged.png")
    # 32 every test
    T = [("Real recordings, nobody helping", "0.88 vs 0.82 typed", "P"), ("Story changes flags (USA)", "59-75%, p < 0.0001", "P"), ("Story matters, order held fixed (Canada)", "11 points, p = 0.028", "P"),
         ("Self-setup screen in Russian", "0.60, needed 0.75", "F"), ("English screen on Dutch children", "0.72, needed 0.75", "F"), ("Dropping vocabulary shrinks racial gap", "\u22128 points [\u221219, +4]", "F"), ("Rebuild sentence breaks from words", "lost 0.06, limit 0.04", "F"),
         ("Mix of stories is more consistent", "not clear, p = 0.059", "F"), ("Matching story is closest to home lab", "no difference", "F"), ("Tester changes scores", "no clear effect, p = 0.12", "F"), ("Typist changes scores", "no clear effect, p = 0.15", "F"),
         ("Stop reading once the screen is sure", "no better", "F"), ("Pitch separates toddler from parent", "too much overlap", "F"), ("Voice filter, first step", "15.5 months off, limit 6", "F"),
         ("One sentence rule closes the lab gap", "result was built in", "R"), ("Best measure depends on language type", "Mandarin broke it", "R")]
    S = {"P": ("PASSED", B), "F": ("FAILED", RED), "R": ("RETRACTED", "#6E6E6E")}; fig, ax = canvas(1040, 1400); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(1400, 0); H = 1400 / len(T)
    for i, (n, r, k) in enumerate(T): y = i * H + H / 2; ax.text(0, y - 19, S[k][0], fontsize=26, fontweight="bold", color=S[k][1], va="center"); ax.text(232, y - 19, n, fontsize=27, fontweight="bold", va="center"); ax.text(232, y + 20, r, fontsize=26, va="center")
    save(fig, "fig32_every_test.png")
    # 33 children
    R = [("Home lab, Canada", 345, 72, "4-9"), ("New lab, USA", 664, 171, "5-11"), ("New lab, UK", 118, 19, "13-15"), ("Recordings, Canada", 290, 54, "4-9"), ("New language, Dutch", 120, 60, "6-8"), ("New language, Russian", 79, 39, "7-8")]
    fig, ax = canvas(1040, 390); fig.subplots_adjust(left=.005, right=.995, top=.87, bottom=0); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(-5.5, .5); k0, u = 425, .53
    for i, (n, k, m, g) in enumerate(R):
        ax.text(0, -i, n, fontsize=27, fontweight="bold", va="center"); ax.text(1040, -i, f"{k}, ages {g}", fontsize=27, va="center", ha="right"); ax.barh(-i, m * u, left=k0, height=.62, color=B); ax.barh(-i, (k - m) * u, left=k0 + m * u, height=.62, color=G)
    words(fig, .94, ((k0 / 1040, "Language disorder", B), (.77, "Typical", "#6E6E6E")), 27); save(fig, "fig33_children.png")
    # 34 how it works: one real line, typical ENNI children, story A3
    import json; kids = json.load(open(os.path.join(os.path.dirname(RES), "web", "demo_children.json"))); kids = kids.get("kids", kids) if isinstance(kids, dict) else kids
    pts = np.array([(k["age"], np.mean([len(l.split()) for l in k["texts"][2].splitlines() if l.split()])) for k in kids]); m, c = np.polyfit(pts[:, 0], pts[:, 1], 1)
    fig = plt.figure(figsize=(1040 / s.PX, 740 / s.PX)); ax = fig.add_axes([.1, .15, .88, .72]); ax.plot(pts[:, 0] / 12, pts[:, 1], "o", ms=13, color=G); xs = np.array([48, 119]); ax.plot(xs / 12, m * xs + c, color=B, lw=7)
    ax.plot(6.5, 3.6, "D", ms=20, color=RED); ax.annotate("", (6.5, m * 78 + c - .1), (6.5, 3.95), arrowprops=dict(arrowstyle="<->,head_width=.6,head_length=.8", lw=4, color=RED)); ax.text(6.65, 3.55, "a new child (made up):\nfar below the line = flag", fontsize=28, color=RED, fontweight="bold", va="center")
    fig.text(.1, .95, f"{len(pts)} typical children, same story", fontsize=30, fontweight="bold", va="center"); ax.text(8.75, 5.15, "line = usual for age", ha="center", fontsize=28, color=B, fontweight="bold")
    ax.spines["bottom"].set_visible(True); ax.spines["left"].set_visible(True); ax.set_ylim(2.5, max(11.5, pts[:, 1].max() + .5)); ax.set_xticks(range(4, 11)); ax.set_xlabel("Age in years"); ax.set_ylabel("Words per sentence"); save(fig, "fig34_how_it_works.png")

if __name__ == "__main__":
    if "--numbers" in sys.argv:
        with ProcessPoolExecutor(3) as p: r = [q for z in p.map(numbers, QUOTA) for q in z]
        t = pd.DataFrame(r).round(4); t.to_csv(CSV, index=False); print(t.to_string())
    else: draw()
