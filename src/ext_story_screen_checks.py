#!/usr/bin/env python3
# FirstWords - could something simpler explain the English results? (code written by Claude, 2026-12-22)
# Extra checks from an audit, on Canadian (ENNI, three stories) and American (Gillam) children already analysed. Not planned
# tests, and nothing here touches the Russian children. Totals only. Each row: AUC, impaired caught, typical flagged.
#   words     how much the child says: total words alone; every story cut to its first 30 words; quiet, middle, talkative thirds
#   groups    each single year of age; boys and girls; the two sources of impaired American children
#   left out  Canada: children who told only one or two scorable stories are added back
# USAGE: .venv/bin/python src/ext_story_screen_checks.py      (about 2 minutes; results/story_screen_checks.csv)
import os, sys, re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ext_story_screen as x, story_screen as ss
from ext_story_screen_followup import left, again, Q
OUT = os.path.join(x.RES, "story_screen_checks.csv"); D = 150

def kids(which):
    """Canada is judged on story set A and set B, then averaged, like the main three-story result. USA has one set."""
    k = x.english(which)
    if which == "ENNI":
        for i, c in enumerate(k): c["sex"] = "boys" if re.search(r"\bmale", c["id"]) else "girls" if "female" in c["id"] else None; c["id"] = f"child {i}"   # one file is one child
        some = [[dict(c, stories={n: c["stories"].get(n, []) for n in t}) for c in k] for t in (("A1", "A2", "A3"), ("B1", "B2", "B3"))]
        return [[c for c in s if all(len(ss.flat(v)) >= ss.MIN_WORDS for v in c["stories"].values())] for s in some], some
    import glob; files = {os.path.basename(f): f for f in glob.glob(os.path.join(x.ef.GILLAM, "**", "*.cha"), recursive=True)}
    for c in k:
        m = re.search(r"\|CHI\|[^|]*\|(male|female)\|", x.read(files[c["id"]])); c["sex"] = {"male": "boys", "female": "girls"}.get(m and m[1]); c["src"] = "files named a-" if c["id"].startswith("a-") else "other files"
    return [k], None

def first30(k):
    def cut(s):
        out, n = [], 0
        for w in s:
            if n >= ss.MIN_WORDS: break
            out.append(w[:ss.MIN_WORDS - n]); n += len(out[-1])
        return out
    return [dict(c, stories={n: cut(s) if len(ss.flat(s)) >= ss.MIN_WORDS else s for n, s in c["stories"].items()}) for c in k]

def run(which, what, sets, version="T2", keep=None):
    V, B, n = [], [], [0, 0]
    rng = np.random.default_rng(x.SEED); banks = [(x.Bank(k), None if keep is None else keep(k)) for k in sets]
    for _ in range(D):
        v, w = [], []
        for b, m in banks:
            su = x.draw(b, rng, quota=Q[which]); te = left(b, su, m); y, s, f = b.y[te], b.score(b.z(su), version, te), b.flags(su, version, te); t = again(b, te, rng)
            for out, i in ((v, np.arange(len(te))), (w, t)): out.append((x.auc(y[i], s[i]), np.nanmean(f[i][y[i] == 1]), np.nanmean(f[i][y[i] == 0])))
            n = [n[0] + (y == 1).sum(), n[1] + (y == 0).sum()]
        V.append(np.mean(v, 0)); B.append(np.mean(w, 0))
    V, B = np.array(V), np.array(B); n = [round(q / D / len(sets)) for q in n]
    return [dict(data=which, what=f"{what}: {l}", impaired=n[0], typical=n[1], value=np.nanmean(V[:, j]), lo=np.nanpercentile(B[:, j], 2.5), hi=np.nanpercentile(B[:, j], 97.5)) for j, l in enumerate(("AUC", "impaired caught", "typical flagged"))]

def everything(which):
    sets, some = kids(which); go = lambda what, k=sets, **o: run(which, what, k, **o)
    is_ = lambda f: (lambda k: np.array([f(c) for c in k])); R = go("the tool") + go("total words alone", version="total") + go("first 30 words of each story", [first30(k) for k in sets])
    def third(j):
        def f(k): t = np.array([sum(len(ss.flat(s)) for s in c["stories"].values()) for c in k]); q = np.quantile(t, [0, 1/3, 2/3, 1]); return (t >= q[j]) & ((t < q[j + 1]) | (j == 2))
        return f
    for j, n in enumerate(("quietest third", "middle third", "most talkative third")): R += go(n, keep=third(j))
    for a in range(4 if which == "ENNI" else 5, 10): R += go(f"age {a}", keep=is_(lambda c, a=a: c["age"] // 12 == a))
    for g in ("boys", "girls"): R += go(g, keep=is_(lambda c, g=g: c["sex"] == g))
    if some: R += go("children with one or two stories added back", some)
    else:
        for g in ("files named a-", "other files"): R += go(f"impaired children from the {g} only", keep=is_(lambda c, g=g: not c["y"] or c["src"] == g))
    return R

if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p: r = [q for z in p.map(everything, ("ENNI", "Gillam")) for q in z]
    t = pd.DataFrame(r).round(4); t.to_csv(OUT, index=False); t["part"] = t.what.str.split(": ").str[-1]; t["what"] = t.what.str.rsplit(": ", n=1).str[0]
    print(t.pivot_table(index=["data", "what", "impaired", "typical"], columns="part", values="value", sort=False).round(3).to_string())
