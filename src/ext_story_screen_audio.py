#!/usr/bin/env python3
# FirstWords - does the self-setup story screen work from RECORDINGS, with nobody helping?   (code written by Claude, 2026-12-22)
# This is S3 in docs/PLAN_STORY_SCREEN.md, fixed there before it was run. The children were already used in ISS-41, so it
# is a planned reanalysis, not a fresh test. Run it on the computer that holds results/enni_audio_cache (never uploaded).
#   - the 290 ISS-41 test recordings, version D (fully automatic), same words and settings; no new transcription
#   - a story starts at the first timed line after its @G; words before the first @G are dropped
#   - 200 setups of 60 typical test children (10 per age year) from their own machine transcripts; same draws with version A
#   - WORKS if AUC >= .75 and at most .07 below version A. "Worse than the present screen" if more than .03 below ISS-41's score
# Totals only are printed, never anything a child said.
# USAGE: .venv/bin/python src/ext_story_screen_audio.py --self-test   (no recordings needed: fake "recordings" made from transcripts)
#        .venv/bin/python src/ext_story_screen_audio.py               (the real run, once; about a minute or two)
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import ext_enni_audio as ea, ext_story_screen as x
OUT = os.path.join(ea.RES, "story_screen_audio.csv"); PRESENT = .881      # ISS-41, version D, AS IS, same 290 children

def segments(cha):
    """[(story, start second, end second)] from the @G marks."""
    out, g = [], None
    for l in open(cha, encoding="utf-8", errors="ignore").read().replace("\n\t", " ").splitlines():
        if l.startswith("@G"): g = l.split(":", 1)[-1].strip()[:2]
        b = re.search(r"\x15(\d+)_(\d+)\x15", l)
        if b and g:
            if re.match(r"[AB][123]$", g): out.append([g, int(b[1]) / 1000, np.inf])
            elif out and out[-1][0] != "": out.append(["", int(b[1]) / 1000, np.inf])
            g = None
    for a, b in zip(out, out[1:]): a[2] = b[1]
    return [s for s in out if s[0]]

def stories(r, child_word, cfg):
    A, D = {}, {}; mid = (r.s + r.e) / 2; full = r.H
    for g, a, b in segments(r.cha):
        A.setdefault(g, []).extend(h[3] for h in full if h[0] and h[3] and a - .01 <= h[1] < b - .01)
        D.setdefault(g, []).extend(u for u in ea.versions(r, child_word & (mid >= a) & (mid < b), cfg)["D"] if u)
    return A, D

def run(R, who, cfg, save=True):
    A, D = [], []
    for r, w in zip(R, who):
        a, d = stories(r, w, cfg); k = dict(id=str(r.child), age=float(r.age), y=int(r.y), stratum=int(r.age // 12)); A.append(dict(k, stories=a)); D.append(dict(k, stories=d))
    a, d = x.Bank(A), x.Bank(D); use = a.scorable & d.scorable; print(f"children {len(R)} ({d.y.sum()} impaired); too little speech, recording: {(~d.scorable & (d.y == 0)).sum()} typical, {(~d.scorable & (d.y == 1)).sum()} impaired")
    rng = np.random.default_rng(x.SEED); T = []
    for _ in range(200):
        su = x.draw(d, rng, np.where(use)[0], 10); te = np.where(~np.isin(d.id, d.id[su]) & use)[0]; y = d.y[te]; s = [b.score(b.z(su), "T2", te) for b in (a, d)]; f = d.flags(su, "T2", te); t = np.concatenate([rng.choice(np.where(y == c)[0], (y == c).sum()) for c in (0, 1)])
        T.append([x.auc(y, s[0]), x.auc(y, s[1]), np.nanmean(f[y == 1]), np.nanmean(f[y == 0]), x.auc(y[t], s[0][t]), x.auc(y[t], s[1][t])])
    T = np.array(T); m = T.mean(0); q = lambda v: np.percentile(v, [2.5, 97.5]); ok = m[1] >= .75 and m[1] >= m[0] - .07
    rows = [("AUC, typed by a person", m[0], *q(T[:, 4])), ("AUC, recording, nobody helping", m[1], *q(T[:, 5])), ("impaired children caught at its own line", m[2], np.nan, np.nan), ("typical children flagged at its own line", m[3], np.nan, np.nan)]
    for n, v, lo, hi in rows: print(f"{n}: {v:.3f}" + (f" [{lo:.2f}, {hi:.2f}]" if lo == lo else ""))
    print("VERDICT:", "WORKS" if ok else "DOES NOT WORK", "| present screen on the same recordings:", PRESENT, "->", "WORSE than the present screen" if m[1] < PRESENT - .03 else "not clearly worse than the present screen")
    if save: pd.DataFrame(rows, columns=["what", "value", "lo", "hi"]).assign(verdict="WORKS" if ok else "DOES NOT WORK").round(4).to_csv(OUT, index=False); print("saved", os.path.relpath(OUT, ea.ROOT))
    return A, D

class Fake:
    """A perfect recording: the human words, spread evenly over each timed line, a pause of 1 second between lines."""
    def __init__(s, r):
        s.H = ea.human(r.cha); s.cha, s.age, s.y, s.child = r.cha, r.age, r.y, r.child; W = []
        for j, (c, a, b, w) in enumerate(s.H):
            for i, q in enumerate(w): W.append((a + (b - a) * (i + .1) / len(w), a + (b - a) * (i + .9) / len(w), q, j, c))
        W.sort(); s.s, s.e = np.array([w[0] for w in W]), np.array([w[1] for w in W]); s.w = [w[2] for w in W]; s.seg = [w[3] for w in W]; s.kid = np.array([w[4] for w in W], bool)

def main():
    d = ea.children()
    if "--self-test" in sys.argv:
        d = d[d.timed & d.age.notna()].reset_index(drop=True); R = [Fake(r) for r in d.itertuples()]; A, D = run(R, [r.kid for r in R], (.5, True, True), save=False)
        n = lambda K: sum(len(u) for k in K for s in k["stories"].values() for u in s); print("words kept, typed vs fake recording:", n(A), n(D)); return
    if os.path.exists(OUT): sys.exit(f"{OUT} exists: this was already run.")
    d = d[d.ok].reset_index(drop=True); t = ea.split(d); S = json.load(open(os.path.join(ea.CACHE, "settings.json"))); R = []
    for r in d.itertuples(): q = ea.Rec(r, S["size"]); q.cha = r.cha; R.append(q)
    clf = ea.speaker_model([r for r, i in zip(R, t) if i]); T = [r for r, i in zip(R, t) if not i]
    if len(T) != 290: sys.exit(f"STOP: expected the 290 ISS-41 test recordings, found {len(T)}.")
    run(T, [ea.word_speaker(r, clf) for r in T], tuple(S["cfg"]))

if __name__ == "__main__": main()
