#!/usr/bin/env python3
# FirstWords - Extension: CUT-FIRST child-voice filter (planned as ISS-38; plan by Mihir, 2026-12).
#
# Problem: the current filter (ISS-36, ext_voice_filter.py) transcribes the WHOLE recording, then
# drops sentences that sound adult. On the first 15 minutes that barely helps (+29 mo -> +26 mo),
# because Whisper merges parent and child speech into run-on sentences BEFORE the filter sees them.
# Fix tested here: find the child's speech in the AUDIO first, cut it out, transcribe only that.
#
# Conditions, each for the first 15 minutes AND the full session, per child:
#   a) raw        whole window through transcribe_timed()
#   b) current    transcribe, then keep utterances the ISS-36 filter calls child (rerun here)
#   c) cutfirst   NEW: VAD -> 1 s windows every 0.25 s scored child/adult on Whisper encoder
#                 frames -> keep child audio -> join with 1 s silence -> transcribe_timed()
#   d) ceiling    cut the child's speech by the HUMAN time stamps, join with 1 s silence, transcribe
# Reference = the human transcript of the child in the same window (ext_asr_childspeech.gold_utts).
#
# Fixed settings (set before any language-age result; do not tune):
#   encoder: Whisper base.en over 30 s chunks, one 512-number vector per 20 ms frame
#   classifier: logistic regression on 1 s frame averages, StandardScaler, class_weight=balanced,
#               C=0.01; labels from human time stamps; windows with both child and adult dropped
#   validation: LEAVE ONE FAMILY OUT (each child's filter trains on the other 4 families only).
#               models/voice_filter.json (trained on all 5) is NEVER used here.
#   held-out:   faster-whisper VAD (default options); 1 s windows every 0.25 s; keep p(child)>=0.5;
#               join kept pieces < 0.5 s apart; drop pieces < 0.3 s; pad 0.1 s each side
#   decoding:   temperature=0 for EVERY condition (Whisper's temperature fallback samples randomly
#               and made ISS-36's base.en transcripts non-reproducible). audio_screen.py's own
#               default is NOT changed; this script wraps the model instead.
# Pass marks (set before running): mean ABSOLUTE language-age error over the 5 children
#   first 15 min, cutfirst <= 6 months   AND   full session, cutfirst <= current filter (same rerun).
# Step 1 gate: if the ceiling (d) on the first 15 min already has mean |error| > 6 months, no filter
#   can pass; the script stops there and reports it.
#
# Data (never commit): data/providence_audio/<Child>_<session>.wav (16 kHz mono) and
#   data/childes/Providence/<Child>/<session>.cha. Caches go to results/cutfirst_cache/ (git-ignored).
# Limits: 5 typical toddlers (~33 months), one home recording each. Says nothing about ages 4-10
#   or children with DLD.
# USAGE: python src/ext_voice_filter_cutfirst.py          (CPU; slow first run, cached after)
#        --no-gate   run past the Step 1 gate. CODE TESTING ONLY, never for reported numbers.
import os, re, sys, json, argparse, zlib
import numpy as np
import pandas as pd
import pylangacq
import ctranslate2
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_screen as asc
import ext_asr_childspeech as ac
import ext_voice_filter as vf

# Path overrides, only so the code can be smoke-tested on synthetic stand-in data.
if os.environ.get("CUTFIRST_AUDIO"): ac.AUDIO = os.environ["CUTFIRST_AUDIO"]
if os.environ.get("CUTFIRST_CHA"): ac.CHA = os.environ["CUTFIRST_CHA"]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
CACHE_DIR = os.environ.get("CUTFIRST_CACHE", os.path.join(RESULTS, "cutfirst_cache"))
OUT_CSV = os.environ.get("CUTFIRST_OUT", os.path.join(RESULTS, "voice_filter_cutfirst.csv"))
SR = ac.SR
FRAME = 0.02                      # Whisper encoder frame (s)
WIN, HOP, TRAIN_HOP = 1.0, 0.25, 0.5
THR, MERGE_GAP, MIN_PIECE, PAD = 0.5, 0.5, 0.3, 0.1
C = 0.01
WINDOWS = {"first15": 15 * 60, "session": None}
GATE_MAE = 6.0
GRID = 0.01                       # time grid (s) for label masks and precision/recall


# ---------- temperature=0 for every transcription, without touching audio_screen.py ----------
class _Temp0:
    """Wraps the cached WhisperModel so every transcribe() call decodes at temperature 0."""
    def __init__(self, m): self._m = m
    def transcribe(self, audio, **kw):
        kw["temperature"] = 0.0
        return self._m.transcribe(audio, **kw)
    def __getattr__(self, k): return getattr(self._m, k)


def use_temp0():
    m = asc._get_model()
    if not isinstance(m, _Temp0):
        asc._MODEL = _Temp0(m)


# ---------- helpers ----------
def encode_frames(audio):
    """Whisper base.en encoder over consecutive 30 s chunks -> (n_frames, 512), one row per 20 ms."""
    m = asc._get_model(); step = 30 * SR; out = []
    for a in range(0, len(audio), step):
        seg = audio[a:a + step]
        mel = m.feature_extractor(seg)
        mel = np.pad(mel, ((0, 0), (0, max(0, 3000 - mel.shape[1]))))[:, :3000]
        enc = np.array(m.model.encode(ctranslate2.StorageView.from_array(
            np.ascontiguousarray(mel[None].astype(np.float32))), to_cpu=True))[0]
        k = max(1, min(1500, int(np.ceil(len(seg) / SR / FRAME))))
        out.append(enc[:k].astype(np.float16))
    return np.concatenate(out)


def win_mean(frames, start_s):
    i = int(round(start_s / FRAME)); j = i + int(round(WIN / FRAME))
    i = max(0, min(i, len(frames) - 1)); j = max(i + 1, min(j, len(frames)))
    return frames[i:j].astype(np.float32).mean(0)


def loops(texts):
    """Diagnostic only: sentences Whisper itself would flag as a repetition loop (text compression
    ratio > 2.4, faster-whisper's default compression_ratio_threshold). With temperature fixed at 0
    the fallback that normally retries these is off, so they are counted, never removed."""
    return sum(1 for t in texts if len(t) > 20 and len(t.encode()) / len(zlib.compress(t.encode())) > 2.4)


def all_spans(cha):
    """Every time-marked utterance (no length minimum), in seconds: (child_spans, adult_spans)."""
    r = pylangacq.read_chat(cha, strict=False); ch, ad = [], []
    for u in r.utterances():
        if u.time_marks and u.time_marks[1] > u.time_marks[0]:
            (ch if u.participant == "CHI" else ad).append((u.time_marks[0] / 1000, u.time_marks[1] / 1000))
    return ch, ad


def mask(spans, T):
    m = np.zeros(int(np.ceil(T / GRID)) + 1, bool)
    for s, e in spans:
        a, b = max(0, int(s / GRID)), min(len(m), int(np.ceil(e / GRID)))
        if b > a: m[a:b] = True
    return m


def prec_rec(kept, truth, T):
    k, t = mask(kept, T), mask(truth, T)
    return (float((k & t).sum() / k.sum()) if k.sum() else np.nan,
            float((k & t).sum() / t.sum()) if t.sum() else np.nan)


def adult_share(kept, adult, T):
    """Share of kept seconds that are ADULT speech (human time stamps). Precision counts silence as
    'not child' too; this separates silence from adult speech."""
    k = mask(kept, T); a_ = mask(adult, T)
    return float((k & a_).sum() / k.sum()) if k.sum() else np.nan


def merge(iv, gap):
    out = []
    for s, e in sorted(iv):
        if out and s - out[-1][1] < gap: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return [tuple(x) for x in out]


def join_and_transcribe(name, audio, pieces):
    """Join audio pieces with 1 s silences and run the app's transcribe_timed()."""
    if not pieces: return []
    sil = np.zeros(SR, dtype="float32"); parts = []
    for s, e in pieces:
        parts += [audio[int(s * SR):int(e * SR)], sil]
    p = ac.tmp_wav(name + "_cut", np.concatenate(parts))
    try: return [list(u) for u in asc.transcribe_timed(p)]
    finally: os.remove(p)


def train_windows(frames, cha, T):
    """1 s frame averages every 0.5 s, labelled from human time stamps (all_spans: EVERY timed
    utterance, so a short adult "mhm" under 0.3 s still blocks a window from counting as child-only).
    child: >=50% child speech and no adult; adult: >=50% adult and no child; anything else dropped
    (silence, and every window where child and adult overlap)."""
    ch_sp, ad_sp = all_spans(cha)
    cm = mask(ch_sp, T)
    am = mask(ad_sp, T)
    n = int(WIN / GRID); X, y = [], []
    for t in np.arange(0, T - WIN + 1e-9, TRAIN_HOP):
        a = int(t / GRID); cf, af = cm[a:a + n].mean(), am[a:a + n].mean()
        if cf >= 0.5 and af == 0: lab = 1
        elif af >= 0.5 and cf == 0: lab = 0
        else: continue
        X.append(win_mean(frames, t)); y.append(lab)
    return np.array(X, np.float32), np.array(y, int)


def cut_first(clf, frames, audio_win):
    """Held-out child speech finder. Returns kept pieces [(start_s, end_s)] in the window."""
    from faster_whisper.vad import get_speech_timestamps, VadOptions
    T = len(audio_win) / SR
    regions = [(d["start"] / SR, d["end"] / SR) for d in get_speech_timestamps(audio_win, VadOptions())]
    starts, owner = [], []
    for rs, re_ in regions:
        if re_ - rs >= WIN:
            st = list(np.arange(rs, re_ - WIN + 1e-9, HOP))
            if re_ - WIN - st[-1] > 1e-6: st.append(re_ - WIN)
        else:
            st = [max(0.0, min(T - WIN, (rs + re_) / 2 - WIN / 2))]
        starts += st; owner += [(rs, re_)] * len(st)
    if not starts: return []
    p = clf.predict_proba(np.array([win_mean(frames, s) for s in starts]))[:, 1]
    kept = [(max(s, rs), min(s + WIN, re_)) for s, (rs, re_), pp in zip(starts, owner, p) if pp >= THR]
    kept = [k for k in merge(kept, MERGE_GAP) if k[1] - k[0] >= MIN_PIECE]
    return merge([(max(0.0, s - PAD), min(T, e + PAD)) for s, e in kept], 0.0)


def old_train(n, audio, cha, rng, cache):
    """ISS-36 training embeddings, recomputed exactly as ext_voice_filter.main() does (same seed and
    family order). Reused from results/voice_filter_cache.json when that file has them."""
    old = os.path.join(RESULTS, "voice_filter_cache.json")
    U = vf.timed_utts(cha)
    ch = [u for u in U if u[0]]; ad = [u for u in U if not u[0]]
    pick = [ch[i] for i in rng.choice(len(ch), min(vf.N_TRAIN, len(ch)), replace=False)] + \
           [ad[i] for i in rng.choice(len(ad), min(vf.N_TRAIN, len(ad)), replace=False)]
    if "old_train" in cache: return cache["old_train"]
    if os.path.exists(old):
        oc = json.load(open(old)).get(n, {})
        if "train" in oc: return oc["train"]
    return [[int(isc), vf.embed(audio[int(s * SR / 1000):int(e * SR / 1000)]).tolist()] for isc, s, e in pick]


def lofo(fit_data, child):
    others = [g for g in fit_data if g != child]
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=4000, class_weight="balanced")).fit(
        np.vstack([fit_data[g][0] for g in others]), np.concatenate([fit_data[g][1] for g in others]))


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-gate", action="store_true", help="code testing only: run past the Step 1 gate")
    a = ap.parse_args()
    os.makedirs(CACHE_DIR, exist_ok=True)
    cpath = os.path.join(CACHE_DIR, "cache.json")
    cache = json.load(open(cpath)) if os.path.exists(cpath) else {}
    save = lambda: json.dump(cache, open(cpath, "w"))
    use_temp0()
    scr = asc.ReducedScreener()
    tok = lambda u: re.findall(r"[a-z']+", u.lower())
    names = sorted(os.path.splitext(f)[0] for f in os.listdir(ac.AUDIO) if f.endswith(".wav"))
    print("Recordings:", ", ".join(names), flush=True)

    fam = {}
    for n in names:
        child, sess = n.split("_")
        cha = os.path.join(ac.CHA, child, f"{sess}.cha")
        audio = ac.read_wav(os.path.join(ac.AUDIO, n + ".wav"))
        gold, age = ac.gold_utts(cha)
        ch_sp, ad_sp = all_spans(cha)
        fam[child] = dict(n=n, cha=cha, audio=audio, T=len(audio) / SR, gold=gold, age=age, child_spans=ch_sp,
                          adult_spans=ad_sp)

    def row(child, w, cond, lists, kept=None, secs=None, texts=None):
        f = fam[child]; ft = ac.feat_from_wordlists(lists) if lists else None
        o = scr.screen({"mluw": ft["mluw"], "mattr50": ft["mattr50"]}, f["age"]) if ft else {}
        T = f["T"] if secs is None else min(secs, f["T"])
        truth = [(s, min(e, T)) for s, e in f["child_spans"] if s < T]
        pr, rc = prec_rec(kept, truth, T) if kept is not None else (np.nan, np.nan)
        ash = adult_share(kept, [(s, min(e, T)) for s, e in f["adult_spans"] if s < T], T) if kept is not None else np.nan
        return dict(child=child, recording=f["n"], window=w, condition=cond, age_months=f["age"],
                    n_utts=ft["n_utts"] if ft else 0, mluw=ft.get("mluw") if ft else np.nan,
                    mattr50=ft.get("mattr50") if ft else np.nan, lang_age=o.get("lang_age", np.nan),
                    reliable=o.get("reliable", np.nan), precision_s=pr, recall_s=rc, adult_share_s=ash,
                    loop_utts=loops(texts) if texts is not None else np.nan)

    # ---- Step 1: ceiling (human time stamps) + gold, both windows ----
    rows = []
    for child, f in fam.items():
        c = cache.setdefault(f["n"], {})
        for w, secs in WINDOWS.items():
            sel = [(s / 1000, e / 1000, ws) for s, e, ws in f["gold"] if secs is None or s / 1000 < secs]
            if f"ceiling_{w}" not in c:
                print(f"  ceiling {w}: {child}", flush=True)
                c[f"ceiling_{w}"] = join_and_transcribe(f["n"], f["audio"], [(s, e) for s, e, _ in sel]); save()
            rows.append(row(child, w, "gold", [ws for _, _, ws in sel]))
            rows.append(row(child, w, "d_ceiling", [tok(u[0]) for u in c[f"ceiling_{w}"]],
                            kept=[(s, e) for s, e, _ in sel], secs=secs, texts=[u[0] for u in c[f"ceiling_{w}"]]))
    df = pd.DataFrame(rows)
    err = lambda d, w, cond: (d[(d.window == w) & (d.condition == cond)].set_index("child").lang_age
                              - d[(d.window == w) & (d.condition == "gold")].set_index("child").lang_age)
    ge = err(df, "first15", "d_ceiling")
    gate = ge.abs().mean() if ge.notna().all() else np.inf   # a child with no language age counts as a fail
    print(f"\nStep 1 gate: ceiling, first 15 min, mean |language-age error| = {gate:.1f} mo (limit {GATE_MAE})"
          + ("" if ge.notna().all() else f"  [no language age for: {', '.join(ge[ge.isna()].index)}]"))
    if not gate <= GATE_MAE and not a.no_gate:
        df.to_csv(OUT_CSV, index=False)
        print("GATE FAILED: even perfect child segmentation is off by more than 6 months on 15 minutes,"
              " so no filter can pass. Stopping (Step 1).")
        print(df[["child", "window", "condition", "n_utts", "mluw", "mattr50", "lang_age"]].round(2).to_string(index=False))
        return

    # ---- encoder frames (full session; first 15 min = first 30 chunks of the same frames) ----
    rng = np.random.default_rng(0); old_fit, new_fit = {}, {}
    for child, f in fam.items():
        c = cache.setdefault(f["n"], {})
        fp = os.path.join(CACHE_DIR, f"{f['n']}_frames.npy")
        if not os.path.exists(fp):
            print(f"  encoder frames: {child}", flush=True); np.save(fp, encode_frames(f["audio"]))
        f["frames"] = np.load(fp)
        new_fit[child] = train_windows(f["frames"], f["cha"], f["T"])
        if "old_train" not in c:
            print(f"  ISS-36 training embeddings: {child}", flush=True)
            c["old_train"] = old_train(f["n"], f["audio"], f["cha"], rng, c); save()
        else:
            old_train(f["n"], f["audio"], f["cha"], rng, c)   # keep the rng sequence identical
        old_fit[child] = (np.array([t[1] for t in c["old_train"]]), np.array([t[0] for t in c["old_train"]]))

    # ---- a/b/c per held-out child ----
    for child, f in fam.items():
        c = cache[f["n"]]
        clf_old, clf_new = lofo(old_fit, child), lofo(new_fit, child)
        Xh, yh = new_fit[child]
        win_auc = roc_auc_score(yh, clf_new.predict_proba(Xh)[:, 1]) if 0 < yh.sum() < len(yh) else np.nan
        print(f"  {child}: held-out 1 s window AUC {win_auc:.3f} (child {yh.sum()}, adult {len(yh) - yh.sum()} windows; "
              f"trained on {sum(len(new_fit[g][1]) for g in new_fit if g != child)} windows from other families)", flush=True)
        for w, secs in WINDOWS.items():
            aw = f["audio"] if secs is None else f["audio"][:secs * SR]
            if f"raw_{w}" not in c:
                print(f"  raw transcript {w}: {child}", flush=True)
                p = ac.tmp_wav(f["n"], aw)
                try: utts = asc.transcribe_timed(p)
                finally: os.remove(p)
                c[f"raw_{w}"] = [[t, s, e, vf.embed(f["audio"][int(s * SR):int(e * SR) + 1]).tolist()]
                                 for t, s, e in utts]; save()
            raw = c[f"raw_{w}"]
            rows.append(row(child, w, "a_raw", [tok(r[0]) for r in raw], kept=[(r[1], r[2]) for r in raw], secs=secs,
                            texts=[r[0] for r in raw]))
            keep = clf_old.predict_proba(np.array([r[3] for r in raw]))[:, 1] >= vf_threshold() if raw else []
            kb = [r for r, k in zip(raw, keep) if k]
            rows.append(row(child, w, "b_current", [tok(r[0]) for r in kb], kept=[(r[1], r[2]) for r in kb], secs=secs,
                            texts=[r[0] for r in kb]))
            key = f"cut_{w}"
            if key not in c:
                print(f"  cut-first {w}: {child}", flush=True)
                fr = f["frames"] if secs is None else f["frames"][:int(round(secs / FRAME))]
                pieces = cut_first(clf_new, fr, aw)
                c[key] = {"pieces": pieces, "utts": join_and_transcribe(f["n"], f["audio"], pieces)}; save()
            rows.append(row(child, w, "c_cutfirst", [tok(u[0]) for u in c[key]["utts"]],
                            kept=[tuple(p) for p in c[key]["pieces"]], secs=secs, texts=[u[0] for u in c[key]["utts"]]))

    df = pd.DataFrame(rows)
    order = {"gold": 0, "a_raw": 1, "b_current": 2, "c_cutfirst": 3, "d_ceiling": 4}
    df = df.sort_values(["window", "child", "condition"], key=lambda s: s.map(order) if s.name == "condition" else s)
    g = df[df.condition == "gold"].set_index(["window", "child"]).lang_age
    df["err_signed"] = [r.lang_age - g[(r.window, r.child)] for r in df.itertuples()]
    df["err_abs"] = df.err_signed.abs()
    df.to_csv(OUT_CSV, index=False)
    pd.set_option("display.width", 220)
    print("\nPer child:")
    print(df[["window", "child", "condition", "n_utts", "mluw", "mattr50", "lang_age", "err_signed",
              "precision_s", "recall_s", "adult_share_s", "loop_utts"]].round(2).to_string(index=False))
    print("\nMean over children: signed error (mean |error|), precision / recall of child seconds")
    mae = {}
    for w in WINDOWS:
        for cond in ["a_raw", "b_current", "c_cutfirst", "d_ceiling"]:
            d = df[(df.window == w) & (df.condition == cond)]
            # pandas skips NaN in mean(); a child with no language age (too few sentences found) must
            # count as a FAIL, not silently drop out of the average
            mae[(w, cond)] = d.err_abs.mean() if d.err_abs.notna().all() else np.inf
            if d.err_abs.isna().any():
                print(f"  {w:8s} {cond:11s} no language age for: {', '.join(d[d.err_abs.isna()].child)}")
            print(f"  {w:8s} {cond:11s} {d.err_signed.mean():+6.1f} (|{d.err_abs.mean():4.1f}|)  "
                  f"P {d.precision_s.mean():.2f}  R {d.recall_s.mean():.2f}  adult share {d.adult_share_s.mean():.2f}  "
                  f"sentences {d.n_utts.sum():.0f}  loops {d.loop_utts.sum():.0f}")
    p15 = mae[("first15", "c_cutfirst")] <= GATE_MAE
    pss = mae[("session", "c_cutfirst")] <= mae[("session", "b_current")]
    print(f"\nPASS MARK first 15 min (cutfirst |err| <= 6): {mae[('first15', 'c_cutfirst')]:.1f} -> {'pass' if p15 else 'FAIL'}")
    print(f"PASS MARK full session (cutfirst <= current {mae[('session', 'b_current')]:.1f}): "
          f"{mae[('session', 'c_cutfirst')]:.1f} -> {'pass' if pss else 'FAIL'}")
    print("OVERALL:", "PASS" if (p15 and pss) else "FAIL", "| recordings:", ", ".join(f["n"] for f in fam.values()))
    if a.no_gate: print("NOTE: --no-gate was used; these numbers are for code testing only.")


def vf_threshold():
    return 0.5   # ISS-36 keeps p(child) >= 0.5 (ext_voice_filter.main)


if __name__ == "__main__":
    main()
