#!/usr/bin/env python3
# FirstWords - what happens when the screen moves from typed transcripts to REAL RECORDINGS of 4- to 9-year-olds,
# including children diagnosed with a language impairment?   (code written by Claude; plan from a mock-judge review)
#
# The recordings: ENNI (same children as our main dataset): one examiner, one child telling picture stories, ~8 min each.
# Every recording already has a human transcript with time stamps, so each machine step can be checked against a person.
#
# PLAN - WRITTEN 2026-12-16, BEFORE ANY ENNI RECORDING WAS DOWNLOADED OR HEARD
#  1. SPLIT BY CHILD, once, random seed 2026: 60 children for tuning, all others for the final test. Test children are
#     scored once. `--final` refuses to run twice unless the earlier result file is deleted by hand.
#  2. ONE PASS of the speech recognizer per recording (word times kept). Four versions are built from the same words, so
#     each step shows what one more machine part costs:
#       A human            human transcript (words, speakers, sentence breaks by a person)
#       B machine words    recognizer's words; person says who spoke and where sentences end
#       C + machine breaks recognizer's words and sentence breaks; person only says who spoke
#       D fully automatic  nobody helps. Speaker found by a classifier on the recognizer's own encoder (ISS-36 idea)
#  3. TUNING uses only the 60 tuning children and only sentence length: recognizer size (base.en or small.en), pause
#     length (0.3 / 0.5 / 0.8 s), and whether the recognizer's punctuation and segments end a sentence. Chosen to make
#     version D's words-per-sentence closest to the human transcript (mean absolute error). Diagnoses are never looked at.
#  4. THE SCREEN (words per sentence, vocabulary diversity, age) never sees a test child:
#       AS IS     trained on other ENNI children's HUMAN transcripts, then simply fed the recording   <- PRIMARY
#       REFIT     trained on other ENNI children's recordings (what a fix would look like)            secondary
#       OTHER LAB trained on Gillam transcripts only                                                  secondary
#  5. VERDICT, on version D, AS IS, test children:
#       WORKS    AUC >= 0.75, lower end of the 95% interval >= 0.65, and at most 0.07 below version A
#       PARTLY   AUC 0.65 to 0.75 (or >= 0.75 but missing another mark)
#       FAILS    AUC below 0.65
#     REFIT gets the same verdict and is reported next to it, never instead of it.
#  6. CHECKS that could explain a fake win: age, recording length, number of words, examiner's share of the talk, each
#     alone. Word errors and break errors are reported separately for typical and impaired children.
#  7. Reported whatever it shows.
#
# CHANGES TO THE PLAN, logged when made
#  - 2026-12-15 evening, recordings downloaded and matched to transcripts, none transcribed yet: the recognizer runs
#    through mlx-whisper on the Mac's graphics chip instead of faster-whisper, because the processor needed 6-16 hours.
#    Same Whisper models and the same voice detector. One difference: it picks the single best next word (greedy) where
#    the demo compares five options (beam 5). 351 recordings are usable: 61 for tuning, 290 for the final test.
#  - 2026-12-16 08:10, settings locked on the 61 tuning children, before any test recording was transcribed: small.en,
#    pause 0.5 s, punctuation and segments both end a sentence. On tuning children: speaker right 99%, word error rate
#    0.28, words per sentence off by 0.85 on average (r 0.77 with the human transcript).
#
# PRIVACY: children's voices and names are in these files. Audio, words and caches stay on this computer (git-ignored);
# the script prints totals only, never anything a child said. Do not upload the audio or the cache anywhere.
# DATA: data/enni_audio/ holding <id>.mp3 or .wav (any subfolders; ids are the .cha file names).
# USAGE: .venv/bin/python src/ext_enni_audio.py --check          which recordings are present and usable
#        .venv/bin/python src/ext_enni_audio.py --transcribe     the slow step; safe to stop and restart
#        .venv/bin/python src/ext_enni_audio.py --tune           picks the settings on the 60 tuning children
#        .venv/bin/python src/ext_enni_audio.py --final          the one test
import os, sys, re, glob, json, time, argparse, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score
import export_web_model as ew, stage2_level_estimator as s2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results")
AUDIO = os.environ.get("ENNI_AUDIO", os.path.join(ROOT, "data", "enni_audio"))
CHA = os.environ.get("ENNI_CHA", os.path.join(ROOT, "data", "childes", "ENNI"))
CACHE = os.environ.get("ENNI_CACHE", os.path.join(RES, "enni_audio_cache"))
OUT = os.environ.get("ENNI_OUT", os.path.join(RES, "enni_audio.csv"))
SEED, N_TUNE, SR, FRAME = 2026, int(os.environ.get("ENNI_NTUNE", 60)), 16000, 0.02
MODELS = ("base.en", "small.en")
GRID = [(p, q, s) for p in (.3, .5, .8) for q in (True, False) for s in (True, False)]     # pause, punctuation, segment
lr = lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))
norm = lambda w: re.findall(r"[a-z']+", w.lower().replace("’", "'"))

# ------------------------------------------------------------------ data
def children():
    """One row per usable recording: audio file + human transcript with time stamps + age."""
    au = {os.path.splitext(os.path.basename(f))[0]: f for e in ("mp3", "wav", "m4a") for f in glob.glob(os.path.join(AUDIO, "**", "*." + e), recursive=True)}
    rows = []
    for f in sorted(glob.glob(os.path.join(CHA, "**", "*.cha"), recursive=True)):
        t = open(f, encoding="utf-8", errors="ignore").read(); m = re.search(r"^@Media:\s*([^,\s]+)", t, re.M)
        name, age = (m[1] if m else ""), re.search(r"^@ID:[^\n]*\|CHI\|(\d+);(\d+)\.?(\d*)", t, re.M)
        rows.append(dict(id=os.path.splitext(os.path.basename(f))[0], cha=f, audio=au.get(name), y=int(os.sep + "SLI" + os.sep in f),
                         child=s2.enni_child_id(f), age=(int(age[1]) * 12 + int(age[2]) + int(age[3] or 0) / 30.44) if age else np.nan,
                         timed=len(re.findall(r"\x15\d+_\d+\x15", t)) > 10))
    d = pd.DataFrame(rows); d["ok"] = d.audio.notna() & d.timed & d.age.notna(); return d

def human(cha):
    """Human transcript: [(is_child, start_s, end_s, [words])], using the project's own word rules."""
    out, cur = [], None
    for raw in open(cha, encoding="utf-8", errors="ignore").read().splitlines() + ["@End"]:
        if raw.startswith("\t") and cur is not None: cur += " " + raw.strip(); continue
        if cur and cur.startswith("*"):
            b = re.search(r"\x15(\d+)_(\d+)\x15", cur); who = cur[1:4]; u = ew.cha_utterances(cur.replace("*" + who, "*CHI", 1)); w = [x for y in u for x in y]
            if b and int(b[2]) > int(b[1]): out.append((who == "CHI", int(b[1]) / 1000, int(b[2]) / 1000, w))
        cur = raw
    return out

def split(d):
    """60 tuning children, balanced for diagnosis, chosen once by seed."""
    r = np.random.default_rng(SEED); k = d.groupby("child").y.max(); t = set()
    for y in (0, 1): c = sorted(k[k == y].index); t |= set(r.choice(c, round(N_TUNE * len(c) / len(k)), replace=False))
    return d.child.isin(t).to_numpy()

# ------------------------------------------------------------------ recognizer + encoder (one pass, cached)
def load_audio(p):
    from faster_whisper.audio import decode_audio
    return decode_audio(p, sampling_rate=SR)

def transcribe(d, size):
    import mlx.core as mx, mlx_whisper
    from mlx_whisper.transcribe import ModelHolder
    from mlx_whisper.audio import log_mel_spectrogram
    from faster_whisper.vad import get_speech_timestamps, VadOptions, SpeechTimestampsMap
    os.makedirs(os.path.join(CACHE, size), exist_ok=True); todo = [r for r in d.itertuples() if not os.path.exists(os.path.join(CACHE, size, r.id + ".npz"))]
    print(f"{size}: {len(d) - len(todo)} done, {len(todo)} to go", flush=True)
    if not todo: return
    repo = f"mlx-community/whisper-{size}-mlx"; t0, sec = time.time(), 0
    for n, r in enumerate(todo, 1):
        a = load_audio(r.audio); sec += len(a) / SR
        ch = get_speech_timestamps(a, VadOptions()); speech = np.concatenate([a[c["start"]:c["end"]] for c in ch]) if ch else a; back = SpeechTimestampsMap(ch, SR) if ch else None   # skip long silences, then put times back
        mx.random.seed(SEED)                                                                    # repeatable despite Whisper's random retries
        # condition_on_previous_text=False: one bad stretch cannot spoil the ones after it (the failure seen in the cut-first test)
        out = mlx_whisper.transcribe(speech, path_or_hf_repo=repo, language="en", word_timestamps=True, condition_on_previous_text=False, verbose=None); W = []
        for j, g in enumerate(out["segments"]):
            for w in g.get("words", []):
                if not norm(w["word"]): continue
                x, y = float(w["start"]), float(w["end"])
                if back: i = back.get_chunk_index((x + y) / 2); x, y = back.get_original_time(x, i), back.get_original_time(y, i)
                W.append((x, max(x, y), w["word"].strip(), j))
        m = ModelHolder.get_model(repo, mx.float16); fr = []
        for i in range(0, len(a), 30 * SR):
            x = a[i:i + 30 * SR]; mel = log_mel_spectrogram(np.pad(x, (0, 30 * SR - len(x))))[:3000]; e = np.array(m.encoder(mel[None].astype(mx.float16))[0].astype(mx.float32))
            k = max(5, min(1500, int(np.ceil(len(x) / SR / FRAME)))) // 5 * 5; fr.append(e[:k].reshape(-1, 5, e.shape[1]).mean(1).astype(np.float16))
        p = os.path.join(CACHE, size, r.id + ".npz"); np.savez_compressed(p + ".tmp.npz", frames=np.concatenate(fr), start=[w[0] for w in W], end=[w[1] for w in W], word=np.array([w[2] for w in W], dtype=str), seg=[w[3] for w in W], dur=len(a) / SR); os.replace(p + ".tmp.npz", p)
        if n % 10 == 0 or n == len(todo): el = time.time() - t0; print(f"  {n}/{len(todo)}  {sec/el:.0f}x real time, about {el/n*(len(todo)-n)/60:.0f} min left", flush=True)

class Rec:
    def __init__(s, r, size):
        z = np.load(os.path.join(CACHE, size, r.id + ".npz")); s.F = z["frames"]; s.s, s.e, s.w, s.seg, s.dur = z["start"], z["end"], [str(x) for x in z["word"]], z["seg"], float(z["dur"])
        s.H = human(r.cha); s.age, s.y, s.child, s.id = r.age, r.y, r.child, r.id
    def pool(s, a, b):                       # mean encoder frame (0.1 s each) between two times
        i = int(np.clip(a / .1, 0, len(s.F) - 1)); j = int(np.clip(np.ceil(b / .1), i + 1, len(s.F))); return s.F[i:j].astype(np.float32).mean(0)

def speaker_model(recs):
    """Child or examiner? Learned from 1-second slices of human-labelled speech in the tuning children."""
    X, y = [], []
    for r in recs:
        for c, a, b, w in r.H:
            if b - a < .4 or any(c2 != c and a2 < b and b2 > a for c2, a2, b2, _ in r.H): continue
            for t in np.arange(a, max(a + .01, b - .5), 1.0): X.append(r.pool(t, min(b, t + 1.0))); y.append(int(c))
    return make_pipeline(StandardScaler(), LogisticRegression(C=.01, max_iter=3000, class_weight="balanced")).fit(np.array(X), y)

def word_speaker(r, clf):
    if not len(r.w): return np.zeros(0, bool)
    p = clf.predict_proba(np.array([r.pool(a - .25, b + .25) for a, b in zip(r.s, r.e)]))[:, 1]
    q = np.pad(p, 1, mode="edge"); return np.median(np.stack([q[:-2], q[1:-1], q[2:]]), 0) >= .5      # one odd word cannot flip a sentence

# ------------------------------------------------------------------ the four versions
def versions(r, child_word, cfg):
    pause, punct, segm = cfg; H = [h for h in r.H if h[0] and h[3]]; mid = (r.s + r.e) / 2 if len(r.w) else np.zeros(0)
    A = [h[3] for h in H]; B = []
    for _, a, b, _w in H: B.append([x for i in np.where((mid >= a - .1) & (mid <= b + .1))[0] for x in norm(r.w[i])])
    inside = np.zeros(len(r.w), bool)
    for c, a, b, _w in r.H:
        if c: inside |= (mid >= a - .1) & (mid <= b + .1)
    def cut(keep):
        out, cur, last = [], [], None
        for i in range(len(r.w)):
            if not keep[i]:
                if cur: out.append(cur); cur = []
                last = None; continue
            if cur and last is not None and ((r.s[i] - r.e[last] > pause) or (punct and r.w[last][-1:] in ".!?") or (segm and r.seg[i] != r.seg[last])): out.append(cur); cur = []
            cur += norm(r.w[i]); last = i
        return out + [cur] if cur else out
    return dict(A=A, B=[b for b in B if b], C=cut(inside), D=cut(child_word))

def feats(u, age):
    u = [x for x in u if x]; w = [x for s in u for x in s]
    return [np.mean([len(x) for x in u]), s2.mattr(w), age] if len(w) >= 10 else [np.nan, np.nan, age]

def wer(ref, hyp):
    d = np.arange(len(hyp) + 1)
    for i, a in enumerate(ref, 1):
        p, d[0] = d[0], i
        for j, b in enumerate(hyp, 1): p, d[j] = d[j], min(d[j] + 1, d[j-1] + 1, p + (a != b))
    return d[-1] / max(1, len(ref))

# ------------------------------------------------------------------ steps
def tune(d, t):
    best = []
    for size in MODELS:
        if any(not os.path.exists(os.path.join(CACHE, size, i + ".npz")) for i in d.id[t]): print(f"{size}: tuning recordings not transcribed yet, skipped"); continue
        R = [Rec(r, size) for r in d[t].itertuples()]; ch = np.array([r.child for r in R]); ws = [None] * len(R)
        for k in range(5):                                        # speaker model never tested on its own child, even here
            te = np.array([hash_fold(c) == k for c in ch])
            if te.any(): clf = speaker_model([r for r, x in zip(R, te) if not x]); [ws.__setitem__(i, word_speaker(R[i], clf)) for i in np.where(te)[0]]
        for cfg in GRID:
            V = [versions(r, w, cfg) for r, w in zip(R, ws)]; a, b = np.array([feats(v["A"], r.age)[0] for v, r in zip(V, R)]), np.array([feats(v["D"], r.age)[0] for v, r in zip(V, R)])
            best.append((float(np.nanmean(np.abs(a - b))) if np.isfinite(b).mean() > .9 else np.inf, size, cfg, float(np.nanmean(b - a)), float(np.corrcoef(a[np.isfinite(b)], b[np.isfinite(b)])[0, 1])))
    best.sort(key=lambda x: x[0]); print("Words per sentence, fully automatic vs human, tuning children only (best 6 of %d):" % len(best))
    for e, s, c, bias, r in best[:6]: print(f"  off by {e:.2f} words (bias {bias:+.2f}, r {r:.2f})  {s}, pause {c[0]} s, punctuation {c[1]}, segments {c[2]}")
    e, s, c, *_ = best[0]; json.dump(dict(size=s, cfg=c, tuning_error=e), open(os.path.join(CACHE, "settings.json"), "w")); print("saved settings.json:", s, c)

def hash_fold(c): import zlib; return zlib.crc32(c.encode()) % 5

def final(d, t):
    if os.path.exists(OUT): raise SystemExit(f"{OUT} exists: the final test was already run. Rule 1 says once.")
    S = json.load(open(os.path.join(CACHE, "settings.json"))); R = [Rec(r, S["size"]) for r in d.itertuples()]; clf = speaker_model([r for r, x in zip(R, t) if x])
    V = [versions(r, word_speaker(r, clf), tuple(S["cfg"])) for r in R]; y, ch = d.y.to_numpy(), d.child.to_numpy(); te = ~t; names = dict(A="A human transcript", B="B machine words", C="C + machine breaks", D="D fully automatic")
    X = {k: np.array([feats(v[k], r.age) for v, r in zip(V, R)]) for k in "ABCD"}; print(f"settings {S}\ntest: {te.sum()} recordings, {y[te].sum()} impaired; too little speech found in D: {int(np.isnan(X['D'][te]).any(1).sum())} (scored as typical-average, not dropped)")
    for k in X: m = np.nanmean(X[k][te & (y == 0)], 0); X[k] = np.where(np.isnan(X[k]), m, X[k])
    import ext_crosscorpus as cc, ext_fairness_ethnicity as ef, ext_auto_sentences as au
    P = {(k, m): np.full(len(y), np.nan) for k in "ABCD" for m in ("AS IS", "REFIT", "OTHER LAB")}
    for tr, ts in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(y, y, ch):
        for k in "ABCD": P[k, "AS IS"][ts] = lr().fit(X["A"][tr], y[tr]).predict_proba(X[k][ts])[:, 1]; P[k, "REFIT"][ts] = lr().fit(X[k][tr], y[tr]).predict_proba(X[k][ts])[:, 1]
    g = cc.extract_corpus(ef.GILLAM); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=["mluw", "mattr50", "age_months"]); og = lr().fit(g[["mluw", "mattr50", "age_months"]].to_numpy(), (g.group == "SLI").astype(int))
    for k in "ABCD": P[k, "OTHER LAB"] = og.predict_proba(X[k])[:, 1]
    rng = np.random.default_rng(0); kids = np.unique(ch[te]); wh = {k: np.where(te & (ch == k))[0] for k in kids}; B = [np.concatenate([wh[k] for k in rng.choice(kids, len(kids))]) for _ in range(2000)]; B = [b for b in B if 0 < y[b].sum() < len(b)]
    auc = lambda p, i: roc_auc_score(y[i], p[i]); T = np.where(te)[0]; rows = []; ref = P["A", "AS IS"]
    print(f"\n{'':22s}" + "".join(f"{m:>28s}" for m in ("AS IS (primary)", "REFIT", "OTHER LAB")))
    for k in "ABCD":
        line = f"{names[k]:22s}"
        for m in ("AS IS", "REFIT", "OTHER LAB"):
            p = P[k, m]; v = [auc(p, b) for b in B]; lo, hi = np.percentile(v, [2.5, 97.5]); dl = np.percentile([auc(p, b) - auc(ref, b) for b in B], [2.5, 97.5]); line += f"   {auc(p, T):.3f} [{lo:.2f}, {hi:.2f}]    "; rows.append(dict(version=names[k], screen=m, auc=auc(p, T), lo=lo, hi=hi, change=auc(p, T) - auc(ref, T), change_lo=dl[0], change_hi=dl[1]))
        print(line)
    for m in ("AS IS", "REFIT"):
        r = next(x for x in rows if x["version"] == names["D"] and x["screen"] == m); v = "WORKS" if r["auc"] >= .75 and r["lo"] >= .65 and r["change"] >= -.07 else "FAILS" if r["auc"] < .65 else "PARTLY"
        print(f"VERDICT, fully automatic, {m}: {v}  (AUC {r['auc']:.3f}, interval from {r['lo']:.2f}, change from human {r['change']:+.3f} [{r['change_lo']:+.3f}, {r['change_hi']:+.3f}])")
    print("\nCould something simple explain it? AUC of each alone (0.5 = no):"); ex = np.array([sum(b - a for c, a, b, _ in r.H if not c) / max(1, sum(b - a for c, a, b, _ in r.H)) for r in R])
    for n, v in (("age", X["A"][:, 2]), ("recording length", np.array([r.dur for r in R])), ("number of words found", np.array([sum(map(len, v["D"])) for v in V])), ("examiner's share of talk", ex)): a = auc(v, T); print(f"  {n:26s} {max(a, 1-a):.2f}")
    print("\nWhere the errors are (test children):"); ref_w = [[x for s in v["A"] for x in s] for v in V]
    for c, n in ((0, "typical"), (1, "impaired")):
        I = [i for i in T if y[i] == c]; sp = np.mean([np.mean(word_speaker(R[i], clf) == np.array([any(h[0] and h[1] - .1 <= m <= h[2] + .1 for h in R[i].H) for m in (R[i].s + R[i].e) / 2])) for i in I if len(R[i].w)])
        print(f"  {n:9s} word error rate {np.mean([wer(ref_w[i], [x for s in V[i]['B'] for x in s]) for i in I]):.2f} | right speaker {sp:.0%} | words per sentence: human {np.mean([X['A'][i][0] for i in I]):.1f}, automatic {np.mean([X['D'][i][0] for i in I]):.1f} | sentences: human {np.mean([len(V[i]['A']) for i in I]):.0f}, automatic {np.mean([len(V[i]['D']) for i in I]):.0f}")
    pd.DataFrame(rows).to_csv(OUT, index=False); print("\nwrote", os.path.relpath(OUT, ROOT))

def main():
    ap = argparse.ArgumentParser(); [ap.add_argument("--" + x, action="store_true") for x in ("check", "transcribe", "tune", "final")]; ap.add_argument("--model", default=None); a = ap.parse_args()
    d0 = children(); d = d0[d0.ok].reset_index(drop=True)
    print(f"Transcripts {len(d0)} | with a recording here {int(d0.audio.notna().sum())} | usable {len(d)} ({int(d.y.sum())} impaired, {d.child.nunique()} children)")
    if not len(d): raise SystemExit(f"No recordings found in {AUDIO}")
    t = split(d); print(f"Tuning: {t.sum()} recordings ({d.y[t].sum()} impaired) | final test: {(~t).sum()} ({d.y[~t].sum()} impaired)")
    if a.transcribe:
        for size in ([a.model] if a.model else MODELS): transcribe(d[t], size)                  # tuning children first, both sizes
        if a.model or os.path.exists(os.path.join(CACHE, "settings.json")): transcribe(d, a.model or json.load(open(os.path.join(CACHE, "settings.json")))["size"])
        else: print("Now run --tune, then --transcribe again for the test children with the chosen size.")
    if a.tune: tune(d, t)
    if a.final: final(d, t)

if __name__ == "__main__":
    main()
