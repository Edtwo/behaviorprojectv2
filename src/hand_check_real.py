"""Hand check on real stories (docs/HAND_CHECK.md, Part 5). You count, then the code counts, then they are compared.
  make:  .venv/bin/python src/hand_check_real.py          writes data/hand_check/worksheet.txt and answers.csv (stays on this computer)
  mark:  .venv/bin/python src/hand_check_real.py --mark   compares your answers.csv with the code, only once every row is filled in
Code by Claude (AI). The 12 stories are picked at random (fixed seed), and the worksheet does not say who has a diagnosis."""
import csv, glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import story_screen as ss

ROOT = os.path.join(os.path.dirname(__file__), ".."); OUT = os.path.join(ROOT, "data", "hand_check"); N, SEED = 12, 15083
COLS = ["words", "sentences", "different_in_first_30"]
RULES = """HOW TO COUNT (these are the code's rules)
1. Each line starting with *CHI: is one sentence. Skip a line that has no words left after rule 3.
2. Do not count anything the child took back or repeated: the word, or the <group of words>, right before [/], [//], [///] or [/?].
3. Do not count: anything else in [ ], tokens that start with & or 0 or + or (. , um/uh/hm type fillers, xxx, yyy, www, numbers, punctuation.
4. Letters in ( ) are part of the word: (be)cause is one word. A word joined by _ or - is one word.
5. different_in_first_30: take the first 30 counted words, count how many are different. "dog" and "dogs" are different.
Work alone first, then compare with your partner. Keep your mistakes in the notebook.
"""

def pick():
    """[(raw child lines, sentences as the code reads them)] for N random stories long enough to score."""
    files = sorted(glob.glob(os.path.join(ROOT, "data", "childes", "ENNI", "**", "*.cha"), recursive=True)); rng = np.random.default_rng(SEED); got = []
    for i in rng.permutation(len(files)):
        text = re.sub(r"\n\t", " ", open(files[i], encoding="utf-8", errors="ignore").read()); read = ss.sentences(text)
        names = [n for n in read if n and 40 <= len(ss.flat(read[n])) <= 130]
        if not names: continue
        name = names[rng.integers(len(names))]; cur, raw = None, []
        for ln in text.split("\n"):
            if ln.startswith("@G:"): cur = ln[3:].strip()
            elif ln.startswith("*CHI:") and cur == name: raw.append(re.sub(r"\s*\x15[^\x15]*\x15", "", ln).replace("\t", " "))
        got.append((raw, read[name]))
        if len(got) == N: return got
    sys.exit("Could not find enough ENNI stories in data/childes/ENNI.")

def truth(story): w = ss.flat(story); return [len(w), len(story), len(set(w[:30]))]

if __name__ == "__main__":
    S = pick(); sheet, ans = os.path.join(OUT, "worksheet.txt"), os.path.join(OUT, "answers.csv")
    if "--mark" not in sys.argv:
        if os.path.exists(ans): sys.exit(f"{ans} already exists. Move it first, so your counts are not lost.")
        os.makedirs(OUT, exist_ok=True)
        with open(sheet, "w") as f: f.write(RULES + "".join(f"\n===== Story {i} =====\n" + "\n".join(r) + "\n" for i, (r, _) in enumerate(S, 1)))
        with open(ans, "w", newline="") as f: csv.writer(f).writerows([["story"] + COLS] + [[i, "", "", ""] for i in range(1, N + 1)])
        print(f"Wrote {N} stories to {os.path.normpath(sheet)}\nFill in {os.path.normpath(ans)}, then run this again with --mark."); sys.exit()
    if not os.path.exists(ans): sys.exit("Make the worksheet first: run this without --mark.")
    rows = list(csv.DictReader(open(ans))); empty = [r["story"] for r in rows if any(not (r[c] or "").strip() for c in COLS)]
    if len(rows) != N or empty: sys.exit(f"Finish all {N} stories first. Not filled in: {', '.join(empty) or 'rows are missing'}")
    H = np.array([[float(r[c]) for c in COLS] for r in rows]); T = np.array([truth(s) for _, s in S], float)
    for j, c in enumerate(COLS):
        d = H[:, j] - T[:, j]; print(f"\n{c}: exact on {int((d == 0).sum())} of {N}, average miss {abs(d).mean():.2f}, biggest miss {abs(d).max():.0f}")
        for i in np.flatnonzero(d): print(f"   story {i + 1}: you {H[i, j]:g}, code {T[i, j]:g}")
    h, t = H[:, 0] / H[:, 1], T[:, 0] / T[:, 1]
    print(f"\nwords per sentence: average miss {abs(h - t).mean():.2f} words, biggest {abs(h - t).max():.2f}")
    print("For every mismatch, go back to the story and write down who was wrong, you or the code. Do not change answers.csv afterwards.")
