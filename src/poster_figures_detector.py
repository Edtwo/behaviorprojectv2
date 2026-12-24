#!/usr/bin/env python3
# FirstWords - numbers and figures for the board that leads with the detector (code written by Claude, 2026-12-23).
# One recipe everywhere: words per sentence, word variety (MATTR-50) and age, logistic regression. Trained on the 360
# Canadian children (ENNI) and used elsewhere unchanged; for the Canadian children it is trained on the US lab (Gillam).
# "Borrowed line" = flags 1 in 5 typical children where it was trained. "Reset line" = flags 1 in 5 of 60 local typical
# children, who are then left out. These numbers DESCRIBE children already scored; the fixed tests are in docs/EVERY_TEST.md.
# Totals only. The new US children come from data/ldbase (never commit it).
#   --numbers   results/detector_board.csv (parts run side by side, under a minute)     no option: draw the figures
import os, sys, re, glob
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); CSV = "results/detector_board.csv"
C, S = ["mluw", "mattr50", "age"], ["mluw", "age"]

def gillam():
    import ext_fresh_us as f, ext_crosscorpus as cc, ext_fairness_ethnicity as ef, stage2_level_estimator as s2
    files = {os.path.basename(x): x for x in glob.glob(os.path.join(ef.GILLAM, "**", "*.cha"), recursive=True)}
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["age_months"]); R = []
    for r in g.itertuples():
        u = [[x for x in w if x not in f.FILL] for w, _ in f.chi(files[r.file])]; u = [x for x in u if x]; w = [x for q in u for x in q]
        if len(w) >= 30: R.append(dict(cid=r.file, y=int(r.group == "SLI"), age=float(r.age_months), mluw=len(w) / len(u), mattr50=s2.mattr(w), eth=ef.ethnicity(files[r.file])))
    return pd.DataFrame(R)
def load(which):
    import ext_fresh_us as f
    if which == "usa": return gillam()
    E, LEX, FIN = f.old_children()
    if which == "canada": return E.reset_index(drop=True)
    d = f.new_children(LEX, FIN); return d[d.y >= 0].reset_index(drop=True)

def left_out(d, cols, seeds=5):
    """Average score of each child from models that never saw that child."""
    import ext_fresh_us as f; from sklearn.model_selection import StratifiedGroupKFold
    o = np.zeros((len(d), seeds))
    for s in range(seeds):
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=s).split(d, d.y, d.cid): o[te, s] = f.mk().fit(d.iloc[tr][cols], d.y.iloc[tr]).decision_function(d.iloc[te][cols])
    return o.mean(1)
def auc(y, s):
    from scipy.stats import rankdata
    r = rankdata(s); n = y.sum(); return (r[y == 1].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
def draws(y, s, k, B=2000, boot=False, seed=2026):
    """caught, flagged after a reset on k local typical children; boot=True also redraws the children."""
    r = np.random.default_rng(seed); t, i = np.where(y == 0)[0], np.where(y == 1)[0]; q = []; fl = np.zeros(len(y)); n = np.zeros(len(y))
    for _ in range(B):
        T = r.permutation(t); c = np.quantile(s[T[:k]], .8); rest = T[k:]
        a, b = (r.choice(i, len(i)), r.choice(rest, len(rest))) if boot else (i, rest)
        q.append(((s[a] > c).mean(), (s[b] > c).mean())); fl[rest] += s[rest] > c; n[rest] += 1
    return np.array(q), fl / np.maximum(n, 1)

def place(job):
    name, d, s, s1, cut = job; y = d.y.to_numpy(); r = np.random.default_rng(0); R = []; add = lambda w, v, lo=np.nan, hi=np.nan, n=len(y): R.append(dict(place=name, what=w, n=n, value=v, lo=lo, hi=hi))
    bt = []; one = []; df = []; ca = []; fa = []
    while len(bt) < 2000:
        i = r.integers(0, len(y), len(y))
        if not 0 < y[i].sum() < len(i): continue
        a, b = auc(y[i], s[i]), auc(y[i], s1[i]); bt.append(a); one.append(b); df.append(a - b); f = s[i] > cut; ca.append(f[y[i] == 1].mean()); fa.append(f[y[i] == 0].mean())
    p = lambda v: np.percentile(v, [2.5, 97.5])
    add("AUC", auc(y, s), *p(bt)); add("AUC, sentence length and age only", auc(y, s1), *p(one)); add("AUC gain from word variety", auc(y, s) - auc(y, s1), *p(df))
    add("caught, borrowed line", (s[y == 1] > cut).mean(), *p(ca), n=int(y.sum())); add("flagged, borrowed line", (s[y == 0] > cut).mean(), *p(fa), n=int((y == 0).sum()))
    q, fl = draws(y, s, 60); z, _ = draws(y, s, 60, boot=True)
    for j, w in enumerate(("caught", "flagged")): add(f"{w}, reset line", q[:, j].mean(), *p(z[:, j]), n=int((y == 1 - j).sum()))
    for k in (10, 20, 30, 60, 100):
        v = draws(y, s, k, 1000)[0]
        for j, w in enumerate(("caught", "flagged")): add(f"{w}, reset on {k}: 9 in 10 groups", v[:, j].mean(), *np.percentile(v[:, j], [5, 95]), n=k)
    if "eth" in d:
        for g, v in d[(d.y == 0)].groupby("eth"):
            if len(v) >= 30: x = fl[v.index]; add(f"typical flagged, reset line: {g}", x.mean(), *p([r.choice(x, len(x)).mean() for _ in range(2000)]), n=len(v))
        for g, v in d[(d.y == 1)].groupby("eth"):
            if len(v) >= 10:                                    # caught, same resets
                rr = np.random.default_rng(7); t = np.where(y == 0)[0]; h = np.zeros(len(v))
                for _ in range(1000): h += s[v.index] > np.quantile(s[rr.choice(t, 60, replace=False)], .8)
                h /= 1000; add(f"caught, reset line: {g}", h.mean(), *p([r.choice(h, len(h)).mean() for _ in range(2000)]), n=len(v))
    return R

def numbers():
    import ext_fresh_us as f
    with ProcessPoolExecutor(3) as ex:
        ca, us, new = ex.map(load, ("canada", "usa", "new")); o = list(ex.map(left_out, (ca, ca, us), (C, S, C)))
        mk = lambda d, c: f.mk().fit(d[c], d.y); m, m1, u, u1 = mk(ca, C), mk(ca, S), mk(us, C), mk(us, S)
        lc, lu = (np.quantile(v[(d.y == 0).to_numpy()], .8) for v, d in ((o[0], ca), (o[2], us))); sc = lambda k, d, c: k.decision_function(d[c])
        jobs = [("Canada, left out in turn", ca, o[0], o[1], lc), ("Canada, trained in USA", ca, sc(u, ca, C), sc(u1, ca, S), lu), ("USA, first lab", us, sc(m, us, C), sc(m1, us, S), lc), ("USA, new children", new, sc(m, new, C), sc(m1, new, S), lc)]
        t = pd.DataFrame([r for q in ex.map(place, jobs) for r in q])
    pts = ca[["age", "mluw", "y"]].copy(); pts.to_csv("results/detector_points.csv", index=False)
    t.to_csv(CSV, index=False); pd.set_option("display.width", 200); print(t.round(3).to_string())
    a = t[(t.place == "USA, new children")].set_index("what").value; assert abs(a["AUC"] - .7398) < .0005 and abs(a["caught, borrowed line"] - .30) < .005, "must match the locked run"

def draw():
    import poster_figures_board48 as b
    plt, B, G, K, RED, canvas, save, words = b.plt, b.BLUE, "#7A7A7A", b.DARK, b.RED, b.canvas, b.save, b.words
    d = pd.read_csv(CSV); fr = pd.read_csv("results/fresh_us.csv").set_index("what").value    # the locked run's own numbers win
    for w in ("caught", "flagged"): d.loc[(d.place == "USA, new children") & (d.what == f"{w}, reset line"), "value"] = fr[f"reset line, {w}"]
    get = lambda p, w: d[(d.place == p) & (d.what == w)].iloc[0]
    au = pd.read_csv("results/enni_audio.csv"); au = au[(au.version == "D fully automatic") & (au.screen == "AS IS")].iloc[0]
    ot = pd.read_csv("results/enni_audio.csv"); ot = ot[(ot.version == "D fully automatic") & (ot.screen == "OTHER LAB")].iloc[0]
    ru = pd.read_csv("results/story_screen_russian.csv").set_index("what").loc["S1 present English screen AUC"]
    # 40 does it sort children? filled = pass mark set first, run once; diamond = planned in the same run, no mark of its own; open = children already used
    H, U, N = get("Canada, left out in turn", "AUC"), get("USA, first lab", "AUC"), get("USA, new children", "AUC")
    R = [("USA, new children", "never used before", N.value, N.lo, N.hi, 1, "MISSED"), ("Canada, recordings", "same lab it learned from", au.auc, au.lo, au.hi, 1, "PASSED"), ("Netherlands", "Dutch", .724, .629, .812, 1, "MISSED"),
         ("Canada, recordings", "learned in the USA", ot.auc, ot.lo, ot.hi, 2, ""), ("Russia", "Russian", ru.value, ru.lo, ru.hi, 2, ""),
         ("Canada, typed", "other children, same lab", H.value, H.lo, H.hi, 0, ""), ("USA, first lab, typed", "used to build the project", U.value, U.lo, U.hi, 0, "")]
    fig, ax = canvas(2188, 1000); fig.subplots_adjust(left=.215, right=.995, top=.9, bottom=.125); gap = {1: 0, 2: .3, 0: .6}
    for i, (n, sub, v, lo, hi, kind, verdict) in enumerate(R):
        y = 6 - i - gap[kind]; c = B if kind else G
        ax.plot([lo, hi], [y, y], color=c, lw=7, solid_capstyle="butt"); ax.plot(v, y, "D" if kind == 2 else "o", ms=21 if kind == 2 else 25, mfc=c if kind == 1 else "white", mec=c, mew=5)
        ax.text(.985, y, f"{v:.2f}", va="center", ha="right", fontsize=42, fontweight="bold", color=c); ax.text(1.0, y, verdict, va="center", fontsize=32, fontweight="bold", color=K if verdict == "PASSED" else RED)
        ax.text(.432, y + .18, n, va="center", ha="right", fontsize=33, fontweight="bold"); ax.text(.432, y - .25, sub, va="center", ha="right", fontsize=26)
    ax.axvline(.75, color=K, lw=3, ls=(0, (4, 3))); ax.axvline(.5, color=K, lw=2.5); ax.set_xlim(.44, 1.085); ax.set_ylim(-1.15, 6.55); ax.set_yticks([])
    ax.set_xticks([.5, .75]); ax.set_xticklabels(["0.50\ncoin flip", "0.75\npass mark"], fontsize=31)
    lg = fig.add_axes([0, .91, 1, .09]); lg.axis("off"); lg.set_xlim(0, 1); lg.set_ylim(0, 1)
    for x, m, fc, c, t in ((.205, "o", B, B, "Pass mark set first, run once"), (.51, "D", "white", B, "Planned extra, no mark"), (.765, "o", "white", G, "Children used before")): lg.plot(x, .5, m, ms=20, mfc=fc, mec=c, mew=4); lg.text(x + .014, .47, t, color=c, fontsize=30, fontweight="bold", va="center")
    fig.text(.99, .045, "Sorting score (AUC), 95% intervals", ha="right", fontsize=27); save(fig, "fig40_detector_places.png")
    # 41 borrowed and reset flag lines
    P = [("USA, new children", "USA, new", "line from Canada"), ("USA, first lab", "USA, first lab", "line from Canada"), ("Canada, trained in USA", "Canada", "line from the USA")]
    fig = plt.figure(figsize=(1430 / b.PX, 700 / b.PX))
    for j, (w, t) in enumerate((("flagged", "Typical, flagged"), ("caught", "Problem, caught"))):
        ax = fig.add_axes([.225 + j * .39, .02, .375, .76]); ax.set_yticks([]); ax.set_xticks([]); ax.set_xlim(0, 1.34); ax.set_ylim(-.55, 2.5); ax.axvline(0, color=K, lw=2.5)
        for i, (p, n, sub) in enumerate(P):
            for v, dy, c in ((get(p, f"{w}, borrowed line"), .2, "#A6A6A6"), (get(p, f"{w}, reset line"), -.2, B)):
                y = 2 - i + dy; ax.barh(y, v.value, height=.37, color=c); ax.plot([v.lo, v.hi], [y, y], color=K, lw=2.5); ax.text(max(v.hi + .03, .25) if j == 0 else v.hi + .03, y, f"{v.value:.0%}", va="center", fontsize=36, fontweight="bold")
            if j == 0: ax.text(-.04, 2 - i + .16, n, va="center", ha="right", fontsize=33, fontweight="bold"); ax.text(-.04, 2 - i - .2, sub, va="center", ha="right", fontsize=27)
        if j == 0: ax.plot([.2, .2], [-.5, 2.45], color=K, lw=3, ls=(0, (4, 3))); ax.text(.72, 1.8, "aim: 20%", fontsize=30, va="center")
        fig.text(.225 + j * .39, .835, t, fontsize=31, fontweight="bold", va="center")
    words(fig, .945, ((.225, "\u25A0  Borrowed line", G), (.48, "\u25A0  Reset with 60 local children", B)), 32); save(fig, "fig41_flag_line.png")
    # 45 how many local children does a steady line need? (new US children)
    z = pd.read_csv("results/detector_followups.csv"); z = z[(z.part == "steady") & (z.how == "plain") & (z.place == "USA, new children") & z.k.isin([10, 20, 40, 60, 100, 150])]
    fig = plt.figure(figsize=(730 / b.PX, 700 / b.PX)); ax = fig.add_axes([.13, .165, .86, .64]); ax.spines["left"].set_visible(True); ax.spines["bottom"].set_visible(True)
    for x, r in enumerate(z.itertuples()): c = B if r.k == 60 else "#A6A6A6"; ax.bar(x, r.hi - r.lo, bottom=r.lo, width=.62, color=c); ax.text(x, r.hi + .012, f"{r.hi:.0%}", ha="center", fontsize=28, fontweight="bold"); ax.text(x, r.lo - .012, f"{r.lo:.0%}", ha="center", va="top", fontsize=28, fontweight="bold")
    ax.axhline(.2, color=K, lw=3, ls=(0, (4, 3))); ax.set_xticks(range(len(z))); ax.set_xticklabels([int(k) for k in z.k], fontsize=30); ax.set_xlabel("Local typical children used", fontsize=30); ax.set_ylim(0, .54); ax.set_yticks([0, .2, .4]); ax.set_yticklabels(["0", "20%", "40%"], fontsize=28); ax.set_xlim(-.5, 5.5)
    fig.text(.02, .945, "Typical flagged, new US children", fontsize=31, fontweight="bold", va="center"); fig.text(.02, .875, "middle 9 in 10 random groups", fontsize=29, va="center"); save(fig, "fig45_how_many_children.png")
    # 42 of 100 US children, using the new children: 353 typical and 164 in between count as "others"
    w3 = pd.read_csv("results/detector_followups.csv"); w3 = w3[(w3.part == "three ways") & (w3.place == "USA, new children") & w3.how.str.startswith("ours")].iloc[0]
    hit, false = round(7 * get("USA, new children", "caught, reset line").value), round(93 * (353 * get("USA, new children", "flagged, reset line").value + 164 * float(w3["between"])) / 517); print("of 100: caught", hit, "others flagged", false, "share right", round(hit / (hit + false), 3))
    fig = plt.figure(figsize=(1040 / b.PX, 690 / b.PX)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 1040); ax.set_ylim(690, 0)
    D = "#595959"; col = dict(hit=(RED, RED), miss=("white", RED), false=(D, D), ok=("#D9D9D9", "#D9D9D9")); seq = ["hit"] * hit + ["miss"] * (7 - hit) + ["false"] * false + ["ok"] * (93 - false)
    for i, k in enumerate(seq): cx, cy = 30 + (i % 10) * 54, 34 + (i // 10) * 68; ax.add_patch(plt.Circle((cx, cy - 12), 10, fc=col[k][0], ec=col[k][1], lw=4)); ax.add_patch(b.FancyBboxPatch((cx - 12, cy + 5), 24, 25, boxstyle="round,pad=0,rounding_size=9", fc=col[k][0], ec=col[k][1], lw=4))
    for y, n, t, c in ((50, hit, "problem, flagged", RED), (215, 7 - hit, "problem, missed", RED), (380, false, "others, flagged", D), (545, 93 - false, "others, not flagged", "#8A8A8A")): ax.text(590, y, n, fontsize=62, fontweight="bold", color=c, va="center"); ax.text(590, y + 62, t, fontsize=33, va="center")
    save(fig, "fig42_flag_100.png")
    # 43 mistaken flags by group
    g = lambda p, e: get(p, f"typical flagged, reset line: {e}"); L = [("USA, first lab", "African American", "Black"), ("USA, first lab", "European American", "White"), ("USA, new children", "African American", "Black"), ("USA, new children", "White", "White")]
    fig, ax = canvas(1040, 470); fig.subplots_adjust(left=.235, right=.99, top=1, bottom=0); ax.axis("off"); ax.set_xlim(0, .72); ax.set_ylim(-.5, 5.2)
    for y, (p, e, n) in zip((3.75, 2.9, 1.05, .2), L):
        v = g(p, e); c = "#595959" if n == "Black" else "#BDBDBD"; ax.barh(y, v.value, height=.74, color=c); ax.plot([v.lo, v.hi], [y, y], color=K, lw=2.5); ax.text(v.hi + .015, y, f"{v.value:.0%}", va="center", fontsize=38, fontweight="bold"); ax.text(-.012, y, f"{n} ({int(v.n)})", ha="right", va="center", fontsize=30)
    for y, t in ((4.62, "First US lab"), (1.92, "New US children")): ax.text(0, y, t, fontsize=32, fontweight="bold", va="center")
    ax.plot([0, 0], [2.45, 4.2], color=K, lw=2.5); ax.plot([0, 0], [-.25, 1.5], color=K, lw=2.5); save(fig, "fig43_flags_by_group.png")
    # 44 what it learned from: the 360 Canadian children
    q = pd.read_csv("results/detector_points.csv"); fig = plt.figure(figsize=(1040 / b.PX, 700 / b.PX)); ax = fig.add_axes([.115, .15, .87, .72])
    for y, c, m, z in ((0, "#A6A6A6", "o", 1), (1, RED, "^", 2)): v = q[q.y == y]; ax.plot(v.age / 12, v.mluw, m, ms=13 if y else 11, color=c, alpha=.85, zorder=z, mec="white", mew=1)
    ax.spines["bottom"].set_visible(True); ax.spines["left"].set_visible(True); ax.set_xticks(range(4, 11)); ax.set_xlabel("Age in years"); ax.set_ylabel("Words per sentence")
    words(fig, .94, ((.115, "\u25CF Typical (285)", G), (.5, "\u25B2 DLD (75)", RED)), 32); save(fig, "fig44_what_it_learned.png")
    # 46 the flag line itself: detector scores, line set in Canada
    q = pd.read_csv("results/detector_flagline_counts.csv"); fig = plt.figure(figsize=(1040 / b.PX, 700 / b.PX)); ax = fig.add_axes([.01, .09, .98, .9]); ax.axis("off"); ax.set_xlim(-9.1, 6.1); ax.set_ylim(-.12, 3.3)
    for y, k, n, c in ((2.1, "Canada, typical", "Typical, Canada", "#A6A6A6"), (1.05, "Canada, DLD", "DLD, Canada", RED), (0, "USA, typical", "Typical, USA (new)", "#A6A6A6")):
        v = q[q.group == k]; h = v["count"] / v["count"].max() * .68; on = v.left >= -1e-9
        for m, col_ in ((~on, "#DADADA" if c != RED else "#E3B8C1"), (on, "#595959" if c != RED else RED)): ax.bar(v.left[m], h[m], width=.25, bottom=y, align="edge", color=col_)
        ax.plot([-9.1, 6.1], [y, y], color=K, lw=2); ax.text(-9.05, y + .83, n, fontsize=32, fontweight="bold", va="center"); ax.text(6.05, y + .79, f"{v['count'][on].sum() / v['count'].sum():.0%}", fontsize=44, fontweight="bold", ha="right", va="center"); ax.text(6.05, y + .47, "flagged", fontsize=29, ha="right", va="center")
    ax.plot([0, 0], [-.05, 3.05], color=K, lw=4, ls=(0, (4, 3))); ax.text(.15, 3.18, "flag line", fontsize=32, fontweight="bold", va="center"); fig.text(.99, .035, "Detector score: more like DLD \u2192", fontsize=29, ha="right", va="center"); save(fig, "fig46_flag_line_picture.png")

if __name__ == "__main__":
    numbers() if "--numbers" in sys.argv else draw()
