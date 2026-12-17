#!/usr/bin/env python3
# FirstWords - trying to break the ENNI recording result (ISS-41)   (code written by Claude)
#
# WRITTEN 2026-12-16 AFTER the one final test was seen (fully automatic 0.881, human transcript 0.821). Nothing here can
# change that verdict. These are extra checks, not planned ones: the machine beating the person was a surprise, and a
# surprise has to be attacked first. Report them as "checks added afterwards".
#
#  1. SOUND QUALITY  Can background sound ALONE (no speech) tell the groups apart? If yes, the rooms or microphones differ.
#  2. NUISANCE       Does the screen still separate the groups once sound quality, examiner's share of the talk, recording
#                    length and word count are accounted for? And among recordings matched on them?
#  3. WHICH PART     Sentence length or vocabulary? Which machine step brings the gain?
#  4. WHY            Pauses inside sentences: a typed transcript throws them away, the machine's breaks keep them.
#  5. EXAMINER       Does the gain come from the examiner interrupting? (examiner turns no longer allowed to end a sentence)
#  6. CUTOFF         Children caught and false alarms, typed vs recording, at a plain 0.5 cutoff and at the board's cutoff
#                    (catch 90% of impaired children, chosen on typed transcripts of training children only).
#  7. SAME FALSE ALARMS  Children caught when both versions are set to the same false alarm rate.
#  8. PAUSES AGAIN   The pause idea came from the 290 test children, so it needs other children. The 61 tuning children were
#                    used for sentence length only and their diagnoses were never looked at. Rule written before looking:
#                    train on the 290, test on the 61; the idea repeats if typed + pauses scores above typed alone.
#                    Only 12 of the 61 are impaired, so even a "yes" is weak evidence. Run once.
#  9. RESET          What does a cutoff set with 60 typical children heard through the recorder give? Those 60 are not scored.
# Prints totals only. USAGE: .venv/bin/python src/ext_enni_audio_checks.py
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
import ext_enni_audio as ea
from ext_enni_audio import lr, feats, versions, word_speaker, speaker_model, Rec

def sound(path, H):
    """Background sound only: 0.1 s slices at least 0.3 s away from anybody's labelled speech, plus how loud speech is above it."""
    a = ea.load_audio(path); n = len(a) // 1600; fr = a[:n * 1600].reshape(n, 1600); t = (np.arange(n) + .5) * .1; talk = np.zeros(n, bool); wide = np.zeros(n, bool)
    for _, s, e, _w in H: talk |= (t >= s) & (t <= e); wide |= (t >= s - .3) & (t <= e + .3)
    sp = np.abs(np.fft.rfft(fr * np.hanning(1600), axis=1)) ** 2; f = np.fft.rfftfreq(1600, 1 / 16000); db = 10 * np.log10((fr ** 2).mean(1) + 1e-10)
    q = ~wide if (~wide).sum() >= 20 else ~talk
    q = q & (db <= np.percentile(db[q], 30))                                     # the quiet third: room and microphone, not toys or page turns
    band = [10 * np.log10(sp[q][:, (f >= lo) & (f < hi)].mean() + 1e-10) for lo, hi in ((60, 200), (200, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000))]
    noise = np.median(db[q]); return [noise, np.median(db[talk]) - noise, float((np.abs(a) > .99).mean() * 1e4)] + [b - band[2] for b in band if b is not band[2]]

def main():
    d = ea.children(); d = d[d.ok].reset_index(drop=True); t = ea.split(d); S = json.load(open(os.path.join(ea.CACHE, "settings.json"))); cfg = tuple(S["cfg"])
    R = [Rec(r, S["size"]) for r in d.itertuples()]; clf = speaker_model([r for r, x in zip(R, t) if x]); ws = [word_speaker(r, clf) for r in R]; V = [versions(r, w, cfg) for r, w in zip(R, ws)]
    y, ch, te = d.y.to_numpy(), d.child.to_numpy(), ~t; T = np.where(te)[0]; X = {k: np.array([feats(v[k], r.age) for v, r in zip(V, R)]) for k in "ABCD"}
    kids = np.unique(ch[te]); wh = {k: np.where(te & (ch == k))[0] for k in kids}; rng = np.random.default_rng(0); B = [np.concatenate([wh[k] for k in rng.choice(kids, len(kids))]) for _ in range(2000)]
    auc = lambda p, i=T: roc_auc_score(y[i], p[i]); folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=0).split(y, y, ch))
    def cv(Xtr, Xte=None):
        Xte = Xtr if Xte is None else Xte; p = np.full(len(y), np.nan)
        for a, b in folds: p[b] = lr().fit(Xtr[a], y[a]).predict_proba(Xte[b])[:, 1]
        return p
    ci = lambda f: "[%.2f, %.2f]" % tuple(np.percentile([f(b) for b in B if 0 < y[b].sum() < len(b)], [2.5, 97.5]))
    show = lambda n, p: print(f"  {n:58s} {auc(p):.3f} {ci(lambda b: auc(p, b))}")
    asis = {k: cv(X["A"], X[k]) for k in "ABCD"}; assert abs(auc(asis["D"]) - .881) < .001 and abs(auc(asis["A"]) - .821) < .001, "does not reproduce the final test"
    print("Reproduces the final test: typed %.3f, fully automatic %.3f\n" % (auc(asis["A"]), auc(asis["D"])))
    print("Typed transcript on all %d recordings, tuning children included: %.3f (the 61 tuning children happened to be easier)\n" % (len(y), roc_auc_score(y, asis["A"])))

    f = os.path.join(ea.CACHE, "sound.npy")
    if not os.path.exists(f): np.save(f, np.array([sound(r.audio, x.H) for r, x in zip(d.itertuples(), R)]))
    Q = np.load(f); print("1. SOUND QUALITY"); show("background sound alone (0.5 = groups sound the same)", cv(Q))
    for n, j in (("background noise level, dB", 0), ("speech above background, dB", 1)): print(f"  {n:34s} typical {Q[te & (y==0), j].mean():6.1f}   impaired {Q[te & (y==1), j].mean():6.1f}   AUC alone {max(auc(Q[:, j]), 1 - auc(Q[:, j])):.2f}")
    td = te & (y == 0); gap = X["D"][:, 0] - X["A"][:, 0]
    print(f"  typical children only: link between speech clarity and (automatic - typed) sentence length r = {np.corrcoef(Q[td, 1], gap[td])[0, 1]:+.2f}")

    ex = np.array([sum(b - a for c, a, b, _ in r.H if not c) / max(1, sum(b - a for c, a, b, _ in r.H)) for r in R]); dur = np.array([r.dur for r in R]); nw = np.array([sum(map(len, v["D"])) for v in V])
    print("\n2. NUISANCE"); N = np.c_[Q, ex, np.log(dur), np.log(nw), X["A"][:, 2]]; n0 = cv(N); show("nuisance things alone, all together (with age)", n0)
    for k, n in (("A", "typed transcript"), ("D", "fully automatic")): show(f"nuisance + {n}", cv(np.c_[N, X[k][:, :2]]))
    Nq = np.c_[Q, X["A"][:, 2]]; pq = cv(Nq)
    for name, z in (("sound quality", pq), ("examiner share", ex), ("recording length", dur)):
        g = pd.qcut(pd.Series(z[T]).rank(method="first"), 4, labels=False).to_numpy(); out = []
        for k in "AD":                                          # compare children only with children in the same quarter of the nuisance
            num = den = 0
            for q in range(4): i = T[g == q]; pos, neg = asis[k][i][y[i] == 1], asis[k][i][y[i] == 0]; num += (pos[:, None] > neg[None]).sum(); den += len(pos) * len(neg)
            out.append(num / den)
        print(f"  compared only within the same quarter of {name:17s} typed {out[0]:.3f}   automatic {out[1]:.3f}")

    print("\n3. WHICH PART (each with age, trained the same way on typed transcripts)")
    for k, n in zip("ABCD", ("typed", "machine words", "+ machine breaks", "fully automatic")):
        a, b = cv(X["A"][:, [0, 2]], X[k][:, [0, 2]]), cv(X["A"][:, [1, 2]], X[k][:, [1, 2]]); print(f"  {n:20s} sentence length {auc(a):.3f}   vocabulary {auc(b):.3f}")

    print("\n4. WHY: pauses of 0.5 s or more INSIDE one of the person's sentences")
    def pauses(r):
        mid = (r.s + r.e) / 2; n = k = 0
        for c, a, b, w in r.H:
            if not c: continue
            i = np.where((mid >= a - .1) & (mid <= b + .1))[0]; k += (r.s[i[1:]] - r.e[i[:-1]] > .5).sum(); n += max(0, len(i) - 1)
        return 100 * k / max(1, n)
    pz = np.array([pauses(r) for r in R]); print(f"  per 100 words: typical {pz[td].mean():.1f}   impaired {pz[te & (y==1)].mean():.1f}"); show("pauses + age alone", cv(np.c_[pz, X["A"][:, 2]])); show("typed transcript + pauses (retrained)", cv(np.c_[X["A"], pz])); show("typed transcript (retrained, for comparison)", cv(X["A"]))
    print(f"  link between pauses and (automatic - typed) sentence length, typical children only: r = {np.corrcoef(pz[td], gap[td])[0, 1]:+.2f}")
    only = {n: np.array([feats(versions(r, w, c)["D"], r.age) for r, w in zip(R, ws)]) for n, c in (("pauses only", (.5, False, False)), ("punctuation only", (99, True, False)), ("segments only", (99, False, True)))}
    for n, x in only.items(): show(f"automatic, sentences ended by {n}", cv(X["A"], np.where(np.isnan(x), np.nanmean(x, 0), x)))

    print("\n5. EXAMINER: child's words joined across examiner turns")
    def joined(r, w):
        class Z: pass
        z = Z(); z.s, z.e, z.seg, z.w, z.H = r.s[w], r.e[w], np.asarray(r.seg)[w], [x for x, k in zip(r.w, w) if k], []
        # a gap that held examiner talk is closed, so neither the turn nor its length can end the sentence
        s, e, off, idx = z.s.copy(), z.e.copy(), 0., np.where(w)[0]
        for j in range(1, len(idx)):
            if idx[j] - idx[j-1] > 1: off += max(0., z.s[j] - z.e[j-1])
            s[j], e[j] = z.s[j] - off, z.e[j] - off
        z.s, z.e = s, e; return versions(z, np.ones(len(s), bool), cfg)["D"]
    J = np.array([feats(joined(r, w), r.age) for r, w in zip(R, ws)]); show("automatic, examiner turns cannot end a sentence", cv(X["A"], J))

    print("\n6. CUTOFF"); rows = []
    import ext_crosscorpus as cc, ext_fairness_ethnicity as ef, ext_operating_point as op
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["mluw", "mattr50", "age_months"]); GX, gy, gc = g[["mluw", "mattr50", "age_months"]].to_numpy(), (g.group == "SLI").astype(int).to_numpy(), g.child_id.to_numpy() if "child_id" in g else np.arange(len(g))
    og = lr().fit(GX, gy); gil = {k: og.predict_proba(X[k])[:, 1] for k in "ABCD"}
    def rule(Z, yy, gg):                                     # the board's rule: inner folds of the training children pick the cutoff
        q = np.zeros(len(yy))
        for i, j in StratifiedGroupKFold(5, shuffle=True, random_state=1).split(Z, yy, gg): q[j] = lr().fit(Z[i], yy[i]).predict_proba(Z[j])[:, 1]
        return op.cutoff_for(yy, q)
    board = np.zeros(len(y))
    for a, b in folds: board[b] = rule(X["A"][a], y[a], ch[a])
    cuts = {("ENNI", "0.5"): .5, ("ENNI", "board rule"): board, ("Gillam", "0.5"): .5, ("Gillam", "board rule"): rule(GX, gy, gc)}; PP = dict(ENNI=asis, Gillam=gil)
    for (m, cn), c in cuts.items():
        F = {k: PP[m][k] >= c for k in "AD"}; rate = lambda k, v: (lambda b: F[k][b][y[b] == v].mean())
        for k, n in (("A", "typed"), ("D", "recording")): rows.append(dict(screen=m, cutoff=cn, input=n, auc=auc(PP[m][k]), caught=rate(k, 1)(T), false_alarms=rate(k, 0)(T), **{f"{w}_{e}": x for w, v in (("caught", 1), ("fa", 0)) for e, x in zip(("lo", "hi"), np.percentile([rate(k, v)(b) for b in B if 0 < y[b].sum() < len(b)], [2.5, 97.5]))})); print(f"  built at {m:7s} cutoff {cn:10s} {n:10s} caught {rate(k, 1)(T):.0%} {ci(rate(k, 1))}   false alarms {rate(k, 0)(T):.0%} {ci(rate(k, 0))}")
        for v, n in ((1, "caught"), (0, "false alarms")): f = lambda b: rate("D", v)(b) - rate("A", v)(b); print(f"     change when recorded, {n:13s} {100*f(T):+.0f} points [%+.0f, %+.0f]" % tuple(100 * np.percentile([f(b) for b in B if 0 < y[b].sum() < len(b)], [2.5, 97.5])))
    print("\n7. SAME FALSE ALARMS, and sound quality alone as the nuisance")
    for goal in (.10, .22, .35):
        c = {k: (lambda b, k=k: (asis[k][b][y[b] == 1] >= np.quantile(asis[k][b][y[b] == 0], 1 - goal)).mean()) for k in "AD"}; print(f"  at {goal:.0%} false alarms: typed catches {c['A'](T):.0%} {ci(c['A'])}   recording catches {c['D'](T):.0%} {ci(c['D'])}")
    for k, n in (("A", "typed transcript"), ("D", "fully automatic")): show(f"sound quality + {n} (retrained)", cv(np.c_[Q, X[k]]))
    print("  link between pauses and speech clarity, typical children only: r = %+.2f" % np.corrcoef(Q[td, 1], pz[td])[0, 1]); show("sound quality + typed + pauses", cv(np.c_[Q, X["A"], pz]))

    print("\n8. PAUSES AGAIN: trained on the 290, tested on the 61 tuning children (%d impaired)" % y[t].sum()); U = np.where(t)[0]; uk = np.unique(ch[t]); uw = {k: np.where(t & (ch == k))[0] for k in uk}; UB = [np.concatenate([uw[k] for k in rng.choice(uk, len(uk))]) for _ in range(2000)]; UB = [b for b in UB if 0 < y[b].sum() < len(b)]
    out = {n: lr().fit(x[te], y[te]).predict_proba(x[t])[:, 1] for n, x in (("typed alone", X["A"]), ("typed + pauses", np.c_[X["A"], pz]), ("pauses + age", np.c_[pz, X["A"][:, 2]]))}; pos = {j: i for i, j in enumerate(U)}; a = lambda n, b: roc_auc_score(y[b], out[n][[pos[j] for j in b]])
    for n in out: print(f"  {n:18s} {a(n, U):.3f} [%.2f, %.2f]" % tuple(np.percentile([a(n, b) for b in UB], [2.5, 97.5])))
    df = [a("typed + pauses", b) - a("typed alone", b) for b in UB]; g0 = a("typed + pauses", U) - a("typed alone", U); print(f"  difference {g0:+.3f} [%+.3f, %+.3f]  ->  {'REPEATS (weak evidence)' if g0 > 0 else 'DOES NOT REPEAT'}" % tuple(np.percentile(df, [2.5, 97.5]))); print(f"  pauses per 100 words: typical {pz[t & (y==0)].mean():.1f}   impaired {pz[t & (y==1)].mean():.1f}")
    print("\n9. RESET: set the cutoff with 60 typical children heard through the recorder (3000 random groups)"); typ, imp = np.where(te & (y == 0))[0], np.where(te & (y == 1))[0]
    for m in PP:
        for goal in (.22, .35):
            r = []; z = PP[m]["D"]
            for _ in range(3000): c = rng.choice(typ, 60, replace=False); th = np.quantile(z[c], 1 - goal); rest = np.setdiff1d(typ, c); r.append(((z[imp] >= th).mean(), (z[rest] >= th).mean()))
            r = np.array(r); rows.append(dict(screen=m, cutoff=f"reset, aim {goal:.0%}", input="recording", auc=auc(z), caught=r[:, 0].mean(), false_alarms=r[:, 1].mean())); q1, q2 = np.percentile(100 * r, [5, 95], axis=0); print(f"  built at {m:7s} aiming for {100*goal:.0f} in 100 false alarms: caught {r[:,0].mean():.0%} (9 in 10 groups: {q1[0]:.0f} to {q2[0]:.0f}), false alarms {r[:,1].mean():.0%} ({q1[1]:.0f} to {q2[1]:.0f})")
    pd.DataFrame(rows).to_csv(os.path.join(ea.RES, "enni_audio_cutoff.csv"), index=False)

if __name__ == "__main__":
    main()
