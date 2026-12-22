#!/usr/bin/env python3
# FirstWords - does LOCAL setup beat borrowing another country's setup? (code written by Claude, 2026-12-22)
# A description on Canadian (ENNI) and American (Gillam) children already analysed, not a new test. No Russian child is used. Totals only.
# The same left-out children are scored twice: set up by 60 typical children from their own country, and by 60 from the other country.
# Ages 5-9 in both, 12 setup children per year of age, three stories each. The stories differ between countries, so story 1 to 3 are
# matched in every rotation and averaged. "local": the difference mixes place, story and lab, which is what a school borrowing a setup would face.
# USAGE: .venv/bin/python src/ext_story_screen_borrowed.py      (results/story_screen_borrowed.csv)
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x
from ext_story_screen_followup import left, row
from ext_story_screen_followup2 import boot
OUT = os.path.join(x.RES, "story_screen_borrowed.csv"); D = 200    # draws per bank, six banks
NAMES = ["AUC", "impaired caught", "typical flagged"]

def bank(ca, us, first, turn):
    U = ("Aliens", "Late", "McDonalds"); U = U[turn:] + U[:turn]; kids = []
    for who, K, names in (("ENNI", ca, [first + n for n in "123"]), ("Gillam", us, U)):
        for k in K:
            st = {f"s{i}": k["stories"][n] for i, n in enumerate(names) if n in k["stories"]}
            if 60 <= k["age"] < 120 and st: kids.append(dict(k, id=f"{who}/{k['id']}", who=who, stories=st))
    return x.Bank(kids)

def job(a):
    first, turn = a; rng = np.random.default_rng([x.SEED, ord(first), turn]); b = bank(x.english("ENNI"), x.english("Gillam"), first, turn)
    who = np.array([k["who"] for k in b.kids]); out = []
    for d in range(D):
        wr = np.random.default_rng([x.SEED, d]); ids = sorted({f"{k}" for k in b.id}); w = {i: wr.poisson(1) for i in ids}
        su = {g: x.draw(b, rng, pool=np.where(who == g)[0], quota=12) for g in ("ENNI", "Gillam")}
        for home, other in (("ENNI", "Gillam"), ("Gillam", "ENNI")):
            te = left(b, su[home], who == home); y = b.y[te]; V = {}
            for tag, g in (("local", home), ("borrowed", other)):
                f = b.flags(su[g], "T2", te); s = b.score(b.z(su[g]), "T2", te)
                V[tag] = [[x.auc(y[i], s[i]), np.nanmean(f[i][y[i] == 1]), np.nanmean(f[i][y[i] == 0])] for i in (np.arange(len(te)), boot(b, te, w))]
            out.append((home, d, V["local"], V["borrowed"]))
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor() as p: A = [r for rs in p.map(job, [(f, t) for f in "AB" for t in range(3)]) for r in rs]
    R = []
    for home in ("ENNI", "Gillam"):
        M = np.array([[r[2], r[3]] for r in A if r[0] == home]); dd = np.array([r[1] for r in A if r[0] == home])   # draw x (local, borrowed) x (value, resampled) x measure
        B = np.array([M[dd == d][:, :, 1].mean(0) for d in range(D)])                                              # banks share children, so average them first
        for j, n in enumerate(NAMES):
            for t, lab in enumerate(("set up locally", "set up in the other country")): R.append(row(home, f"{n}, {lab}", 60, M[:, t, 0, j], B[:, t, j]))
            R.append(row(home, f"{n}, local minus borrowed", 60, M[:, 0, 0, j] - M[:, 1, 0, j], B[:, 0, j] - B[:, 1, j]))
    d = pd.DataFrame(R).round(4); d.to_csv(OUT, index=False)
    for r in d.itertuples(): print(f"{r.data:7}{r.what:46}{r.value:7.3f} [{r.lo:.3f}, {r.hi:.3f}]")
