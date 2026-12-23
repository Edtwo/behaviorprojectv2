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
#   fig35_what_a_flag_means.png  100 American children; false flags by who set the screen up
#   fig39_flag_100.png   the left half of fig35, for the thinner board
#   fig36_how_many_stories.png   children found with one, two and three stories
#   fig37_local_or_borrowed.png  typical children flagged: set up locally vs with the other country's children
#   fig38_flag_line.png     children caught against typical children flagged, for flag lines from 5% to 40%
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

    for m in (4, 6, 10, 15) if which == "ENNI" else (4, 8, 12, 15):      # children per age year; the smallest age year limits how far this can go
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
    fo = pd.read_csv(os.path.join(RES, "story_screen_followup.csv")); f2 = pd.read_csv(os.path.join(RES, "story_screen_followup2.csv")); get = lambda w, l, d=d: d[(d.data == w) & (d.what == l)].iloc[0]
    # 29 four places
    fig, ax = canvas(1480, 735); fig.subplots_adjust(left=.235, right=.97, top=.86, bottom=.17); rows = []
    rows.append(("Canada\n(English)", get("ENNI", "3 stories, tool AUC", fo), get("ENNI", "3 stories, trained screen AUC", fo)))      # three stories, as the page asks for
    for w, n in (("Gillam", "USA\n(English)"), ("Dutch", "Netherlands\n(Dutch)")): rows.append((n, get(w, "tool AUC"), get(w, "present AUC")))
    rows.append(("Russia\n(locked test)", ru.loc["PRIMARY AUC, T2"], ru.loc["S1 present English screen AUC"]))
    for i, (n, t, p) in enumerate(rows):
        for v, dy, c in ((t, .17, B), (p, -.17, "#7A7A7A")):
            y = 3 - i + dy; ax.plot([v.lo, v.hi], [y, y], color=c, lw=5); ax.plot(v.value, y, "o", ms=20, color=c); ax.text(1.0, y, f"{v.value:.2f}", va="center", ha="right", fontsize=34, fontweight="bold", color=c)
    ax.axvline(.75, color=K, lw=2.5, ls=(0, (4, 3))); ax.axvline(.5, color=K, lw=2.5); ax.set_xlim(.44, 1.0); ax.set_ylim(-.5, 3.5); ax.set_yticks([3, 2, 1, 0]); ax.set_yticklabels([r[0] for r in rows], fontsize=30)
    ax.set_xticks([.5, .75]); ax.set_xticklabels(["0.50\ncoin flip", "0.75\npass mark"], fontsize=27)
    words(fig, .945, ((.1, "Set up with 60 typical children", B), (.55, "Trained on diagnosed children", "#6E6E6E")), 28); fig.text(.985, .06, "AUC, 95% intervals", ha="right", fontsize=24); save(fig, "fig29_setup_places.png")
    # 30 how few: sorting stays flat, the flag line gets steadier (ext_story_screen_size.py)
    sz = pd.read_csv(os.path.join(RES, "story_screen_size.csv")); fig = plt.figure(figsize=(1080 / s.PX, 385 / s.PX))
    for j, (w_, t, lim, ticks, ref) in enumerate((("AUC", "Sorting (AUC)", (.5, .95), ([.5, .75], ["0.50", "0.75"]), .75), ("typical flagged", "Typical flagged", (0, .5), ([0, .2, .4], ["0%", "20%", "40%"]), .2))):
        ax = fig.add_axes([.085 + j * .5, .27, .405, .56]); z = sz[(sz.what == "by setup size (range: 9 in 10 groups): " + w_) & sz.value.notna()]
        for w, c, dx in (("ENNI", B, -.9), ("Gillam", RED, .9)): q = z[z.data == w].sort_values("n"); ax.vlines(q.n + dx, q.lo, q.hi, color=c, lw=4.5); ax.plot(q.n + dx, q.value, "o", ms=12, color=c)
        ax.axhline(ref, color=K, lw=2.5, ls=(0, (4, 3))); ax.set_ylim(*lim); ax.set_yticks(*ticks, fontsize=24); ax.set_xlim(4, 96); ax.set_xticks([20, 40, 60, 80], ["20", "40", "60", "80"], fontsize=24); ax.spines["bottom"].set_visible(True); fig.text(.085 + j * .5, .92, t, fontsize=28, fontweight="bold", va="center")
    words(fig, .05, ((.02, "Canada", B), (.15, "USA", RED), (.25, "by typical children in setup. Lines: 9 in 10 groups", K)), 25); save(fig, "fig30_setup_size.png")
    # 31 who is flagged by mistake
    a = [get("Gillam", "typical Black flagged at own line"), get("Gillam", "typical white flagged at own line")]; bi = ru[ru.index.str.contains("bilingual")].iloc[0]; mo = ru.loc["D5 typical children flagged (about 20% by design)"]
    fig, ax = canvas(1080, 385); fig.subplots_adjust(left=.36, right=.98, top=.99, bottom=.1)
    for y, v, n in ((3.35, a[0], f"Black, USA ({int(a[0].n)})"), (2.5, a[1], f"White, USA ({int(a[1].n)})"), (.95, bi, "Bilingual (29)"), (.1, mo, "Russian only (40)")):
        c = B if y in (3.35, .95) else G; ax.barh(y, v.value, height=.68, color=c); ax.plot([v.lo, v.hi], [y, y], color=K, lw=2.5); ax.text(v.hi + .015, y, f"{v.value:.0%}", va="center", fontsize=34, fontweight="bold"); ax.text(-.012, y, n, ha="right", va="center", fontsize=28)
    ax.set_yticks([]); ax.set_xticks([]); ax.axvline(0, color=K, lw=2.5); ax.set_xlim(0, .85); ax.set_ylim(-.35, 3.8); fig.text(.02, .045, "Bilingual: Russian and Dutch. Thin lines: 95% intervals", fontsize=24, va="center"); save(fig, "fig31_who_is_flagged.png")
    # 32 every test
    e, g2 = get("ENNI", "AUC, ages 7-8 only", fo), get("Gillam", "AUC, ages 7-8 only", fo); c0, c1 = (get("ENNI", f"impaired caught, {n}", f2).value for n in ("60 typical", "4 of the 60 impaired")); u0, u1 = (get("Gillam", f"impaired caught, {n}", f2).value for n in ("60 typical", "4 of the 60 impaired"))
    T = [("Pass mark set before the run", [("Self-setup screen in Russian", "AUC 0.60, needed 0.75. Locked, then run once", "NO"), ("Trained screen in Dutch", "AUC 0.72, needed 0.75. Too few children to settle", "NO"), ("Trained screen on real recordings", "AUC 0.88, needed 0.75. False flags: see panel 8", "YES"),
             ("Self-setup screen on the same recordings", "AUC 0.84, needed 0.75. False flags: 23%", "YES"), ("... and as good as the trained screen there", "lost 0.036 of AUC, limit 0.03", "NO"), ("Leaving out vocabulary narrows racial gap", "\u22128 points [\u221219, +4]", "NO")]),
         ("Self-setup screen, checked afterwards", [("What if 4 of the 60 have DLD and nobody knows?", f"of 100 with DLD, misses {100*(c0-c1):.0f} more (Canada), {100*(u0-u1):.0f} (USA): unsure", ""), ("Did Russian fail because of the ages (7-8)?", f"unlikely: English at 7-8 scored {e.value:.2f} and {g2.value:.2f}", ""), ("What broke in Russian?", f"sentence length: AUC {ru.loc['D2 sentence alone'].value:.2f} there, about 0.80 in English", ""), ("Is sentence length alone enough?", "0.78, not 0.84 (Canada); 0.81, not 0.79 (USA): unsure", "")])]
    fig, ax = canvas(1040, 1400); fig.subplots_adjust(0, 0, 1, 1); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(1400, 0); y, H = 0, 100
    for h, L in T:
        ax.text(0, y + 36, h, fontsize=37, fontweight="bold", va="center"); ax.plot([0, 1040], [y + 72, y + 72], color=K, lw=2.5); y += 92
        for n, r, k in L: x0 = 130 if k else 0; ax.text(0, y + 24, k, fontsize=33, fontweight="bold", color=B if k == "YES" else RED, va="center"); ax.text(x0, y + 24, n, fontsize=31, fontweight="bold", va="center"); ax.text(x0, y + 66, r, fontsize=29, va="center"); y += H
        y += 26
    ax.plot([0, 1040], [1262, 1262], color=K, lw=2.5); ax.text(0, 1330, "16 other tests: 2 held up, 12 did not, and we took back\n2 results after checking them.", fontsize=29, va="center")
    save(fig, "fig32_every_test.png")
    # 33 children
    R = [("Canada", 75, 285, "285", "4-9"), ("USA", 149, 390, "390", "5-9"), ("Dutch", 60, 60, "94", "6-8"), ("Russian", 39, 40, "96 others", "7-8"), ("Bilingual", None, 29, "30 Russian", "7-8"), ("Canada, recordings*", 54, 236, "236", "4-9")]
    fig, ax = canvas(1040, 390); fig.subplots_adjust(left=.005, right=.995, top=.99, bottom=0); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(390, 0); X = (415, 565, 850, 1035)
    for x_, t, c in zip(X, ("DLD", "Typical", "60 drawn from", "Ages"), (B, "#6E6E6E", K, K)): ax.text(x_, 20, t, fontsize=27, fontweight="bold", color=c, va="center", ha="right")
    ax.plot([0, 1040], [42, 42], color=K, lw=2.5)
    for i, (n, a_, t_, p_, g_) in enumerate(R):
        y = 64 + i * 41; ax.text(0, y, n, fontsize=27, fontweight="bold", va="center")
        for x_, v, c in zip(X, ("" if a_ is None else a_, t_, p_, g_), (B, "#6E6E6E", K, K)): ax.text(x_, y, v, fontsize=27, va="center", ha="right", color=c, fontweight="bold" if c != K else "normal")
    ax.text(0, 330, "Typical = judged. Setup children are never judged, so Russian\nand Dutch needed extra typical children. * some of the 360", fontsize=24, va="center", linespacing=1.3); save(fig, "fig33_children.png")
    # 34 how it works: one real line, typical ENNI children, story A3
    import json; kids = json.load(open(os.path.join(os.path.dirname(RES), "web", "demo_children.json"))); kids = kids.get("kids", kids) if isinstance(kids, dict) else kids
    pts = np.array([(k["age"], np.mean([len(l.split()) for l in k["texts"][2].splitlines() if l.split()])) for k in kids]); m, c = np.polyfit(pts[:, 0], pts[:, 1], 1)
    fig = plt.figure(figsize=(1040 / s.PX, 740 / s.PX)); ax = fig.add_axes([.1, .15, .88, .72]); ax.plot(pts[:, 0] / 12, pts[:, 1], "o", ms=13, color=G); xs = np.array([48, 119]); ax.plot(xs / 12, m * xs + c, color=B, lw=7)
    ax.plot(6.5, 3.6, "D", ms=20, color=RED); ax.annotate("", (6.5, m * 78 + c - .1), (6.5, 3.95), arrowprops=dict(arrowstyle="<->,head_width=.6,head_length=.8", lw=4, color=RED)); ax.text(6.65, 3.55, "a new child (made up):\nfar below the line = flag", fontsize=28, color=RED, fontweight="bold", va="center")
    fig.text(.1, .95, f"{len(pts)} typical children, one of the three stories", fontsize=30, fontweight="bold", va="center"); ax.text(8.75, 5.15, "line = usual for age", ha="center", fontsize=28, color=B, fontweight="bold")
    ax.spines["bottom"].set_visible(True); ax.spines["left"].set_visible(True); ax.set_ylim(2.5, max(11.5, pts[:, 1].max() + .5)); ax.set_xticks(range(4, 11)); ax.set_xlabel("Age in years"); ax.set_ylabel("Words per sentence"); save(fig, "fig34_how_it_works.png")

    # 35 what a flag means: 100 American children, and who the setup children were
    f = lambda w, l: get(w, l, fo); hit, false = round(f("Gillam", "per 100: impaired found").value), round(f("Gillam", "per 100: typical flagged").value); print("of 100 (USA): found", hit, "typical flagged", false)
    fig = plt.figure(figsize=(2188 / s.PX, 860 / s.PX)); ax = fig.add_axes([0, 0, .49, 1]); ax.axis("off"); ax.set_xlim(0, 1072); ax.set_ylim(860, 0)
    ax.text(0, 32, "If 100 American children were screened", fontsize=34, fontweight="bold", va="center"); kinds = [("hit", hit), ("miss", 7 - hit), ("false", false), ("ok", 93 - false)]; seq = [k for k, n in kinds for _ in range(n)]
    C = dict(hit=(B, B), miss=("white", B), false=(RED, RED), ok=("#D9D9D9", "#D9D9D9"))
    for i, k in enumerate(seq): cx, cy = 34 + (i % 10) * 60, 105 + (i // 10) * 76; ax.add_patch(plt.Circle((cx, cy - 13), 11, fc=C[k][0], ec=C[k][1], lw=4)); ax.add_patch(s.FancyBboxPatch((cx - 14, cy + 6), 28, 28, boxstyle="round,pad=0,rounding_size=10", fc=C[k][0], ec=C[k][1], lw=4))
    for y, n, t, c in ((130, hit, "have DLD, flagged", B), (290, 7 - hit, "have DLD, missed", B), (450, false, "typical, flagged", RED), (610, 93 - false, "typical, not flagged", "#6E6E6E")): ax.text(655, y, n, fontsize=58, fontweight="bold", color=c, va="center"); ax.text(655, y + 58, t, fontsize=30, va="center")
    ax.text(655, 765, "Fewer than 1 in 5 flags\nis a child with DLD", fontsize=32, fontweight="bold", va="center")
    ax = fig.add_axes([.52, 0, .48, 1]); ax.axis("off"); ax.set_xlim(0, 1050); ax.set_ylim(860, 0); ax.text(0, 32, "Black children, USA: does local setup help?", fontsize=34, fontweight="bold", va="center")
    for y0, t, l in ((100, "Typical, flagged by mistake (40 children)", "Black typical flagged"), (475, "Children with DLD found (26 children)", "Black impaired caught")):
        ax.text(0, y0, t, fontsize=30, va="center")
        for j, (g, c) in enumerate((("white", G), ("Black", B))):
            v = f("Gillam", f"setup of 30 {g} children: {l}"); y = y0 + 85 + j * 120; ax.barh(y, v.value * 600, left=330, height=88, color=c); ax.plot([330 + v.lo * 600, 330 + v.hi * 600], [y, y], color=K, lw=2.5); ax.text(330 + v.hi * 600 + 18, y, f"{v.value:.0%}", fontsize=40, fontweight="bold", va="center"); ax.text(315, y, f"Set up with\n30 {g} children", fontsize=28, ha="right", va="center")
    ax.plot([330, 330], [130, 370], color=K, lw=2.5); ax.plot([330, 330], [500, 740], color=K, lw=2.5); q = [get("Gillam", f"Black children, AUC, set up by 30 {g}", f2).value for g in ("white", "Black")]; ax.text(0, 795, f"Sorting did not improve: AUC {q[0]:.2f}, then {q[1]:.2f}", fontsize=32, fontweight="bold", va="center"); ax.text(0, 843, "Mixed 60: 34% flagged. About 10 typical children left to judge each time", fontsize=24, va="center"); save(fig, "fig35_what_a_flag_means.png")
    im = plt.imread(os.path.join(s.OUT, "fig35_what_a_flag_means.png")); plt.imsave(os.path.join(s.OUT, "fig39_flag_100.png"), im[:, :int(im.shape[1] * .51)]); print("wrote fig39_flag_100.png")
    # 36 how many stories
    fig, ax = canvas(1040, 550); fig.subplots_adjust(left=.02, right=.98, top=.83, bottom=.2)
    for j, (w, c, n) in enumerate((("ENNI", B, "Canada"), ("Gillam", RED, "USA"))):
        for m in (1, 2, 3): v = f(w, f"{m} stories: impaired caught"); x_ = m + (j - .5) * .4; ax.bar(x_, v.value, width=.36, color=c); ax.plot([x_, x_], [v.lo, v.hi], color=K, lw=2.5); ax.text(x_, v.hi + .03, f"{v.value:.0%}", ha="center", fontsize=34, fontweight="bold")
    ax.axhline(0, color=K, lw=2.5); ax.set_ylim(0, 1); ax.set_xlim(.55, 3.45); ax.set_yticks([]); ax.set_xticks([1, 2, 3], ["1 story", "2 stories", "3 stories"], fontsize=30)
    words(fig, .94, ((.02, "Children with DLD found:", K), (.55, "Canada", B), (.75, "USA", RED)), 30); fig.text(.5, .035, "Every child who told that many. About 20% of typical flagged each time.", ha="center", fontsize=24); save(fig, "fig36_how_many_stories.png")
    # 37 local setup or the other country's (ext_story_screen_borrowed.py)
    bw = pd.read_csv(os.path.join(RES, "story_screen_borrowed.csv")); fig, ax = canvas(1040, 550); fig.subplots_adjust(left=.02, right=.98, top=.8, bottom=.2)
    for j, (lab, c) in enumerate((("set up locally", B), ("set up in the other country", G))):
        for m, w in enumerate(("ENNI", "Gillam")): v = get(w, f"typical flagged, {lab}", bw); x_ = m + (j - .5) * .4; ax.bar(x_, v.value, width=.36, color=c); ax.plot([x_, x_], [v.lo, v.hi], color=K, lw=2.5); ax.text(x_, v.hi + (.02 if v.value > .15 else .11), f"{v.value:.0%}", ha="center", fontsize=38, fontweight="bold")
    ax.axhline(.2, color=K, lw=2.5, ls=(0, (6, 5))); ax.axhline(0, color=K, lw=2.5); ax.set_ylim(0, .76); ax.set_xlim(-.55, 1.55); ax.set_yticks([]); ax.set_xticks([0, 1], ["Children in Canada", "Children in the USA"], fontsize=30)
    fig.text(.02, .945, "Typical children flagged by mistake", fontsize=32, fontweight="bold", va="center"); words(fig, .86, ((.02, "Local setup", B), (.3, "Other country's setup", "#6E6E6E"), (.75, "- - aim: 20%", K)), 30); fig.text(.5, .035, "Ages 5-9, stories differ by country. Thin lines: 95% intervals.", ha="center", fontsize=24); save(fig, "fig37_local_or_borrowed.png")
    # 38 where to put the flag line (ext_story_screen_line.py)
    ln = pd.read_csv(os.path.join(RES, "story_screen_line.csv")); fig = plt.figure(figsize=(1040 / s.PX, 715 / s.PX)); ax = fig.add_axes([.13, .17, .85, .71])
    ax.add_patch(plt.Rectangle((0, .8), .2, .2, fc="#DDEEDD", ec="none")); ax.text(.1, .9, "the usual goal:\n80% and 80%", ha="center", va="center", fontsize=26)
    for w, c, n, at in (("ENNI", B, "Canada", (.27, .86)), ("Gillam", RED, "USA", (.31, .65))):
        v = [[get(w, f"line at {l}%: {k}", ln).value for l in range(5, 45, 5)] for k in ("typical flagged", "caught")]; ax.plot(*v, "-o", color=c, lw=5, ms=13); ax.plot(v[0][3], v[1][3], "o", ms=27, mfc="none", mec=K, mew=3.5); ax.text(*at, n, fontsize=32, fontweight="bold", color=c, va="center")
    ax.set_xlim(0, .45); ax.set_ylim(.3, 1); ax.set_xticks([0, .2, .4], ["0%", "20%", "40%"], fontsize=27); ax.set_yticks([.4, .6, .8, 1], ["40%", "60%", "80%", "100%"], fontsize=27); ax.spines["bottom"].set_visible(True); ax.spines["left"].set_visible(True)
    ax.set_xlabel("typical children flagged", fontsize=28); fig.text(.02, .945, "Children with DLD caught", fontsize=32, fontweight="bold", va="center"); fig.text(.98, .945, "circled: our line", ha="right", fontsize=27, va="center"); save(fig, "fig38_flag_line.png")

if __name__ == "__main__":
    if "--numbers" in sys.argv:
        with ProcessPoolExecutor(3) as p: r = [q for z in p.map(numbers, QUOTA) for q in z]
        t = pd.DataFrame(r).round(4); t.to_csv(CSV, index=False); print(t.to_string())
    else: draw()
