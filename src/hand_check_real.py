"""Hand check on real stories (docs/HAND_CHECK.md, Part 5). Two people count alone, then the code counts, then all three are compared.
  make:  .venv/bin/python src/hand_check_real.py          writes data/hand_check/worksheet.txt and one answer file each (stays on this computer)
  mark:  .venv/bin/python src/hand_check_real.py --mark   only once every row of both answer files is filled in
Code by Claude (AI). The 30 stories are picked at random (fixed seed), and the worksheet does not say who has a diagnosis."""
import csv, glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import story_screen as ss

ROOT = os.path.join(os.path.dirname(__file__), ".."); OUT = os.path.join(ROOT, "data", "hand_check"); N, SEED, FIRST = 30, 15083, 50
WHO = ("mihir", "johnathan"); COLS = ["words", "sentences", f"different_in_first_{FIRST}"]
RULES = """HOW TO COUNT (these are the code's rules)
1. Each line starting with *CHI: is one sentence. Skip a line that has no words left after rule 3.
2. Do not count anything the child took back or repeated: the word, or the <group of words>, right before [/], [//], [///] or [/?].
3. Do not count: anything else in [ ], tokens that start with & or 0 or + or (. , um/uh/hm type fillers, xxx, yyy, www, numbers, punctuation.
4. Letters in ( ) are part of the word: (be)cause is one word. A word joined by _ or - is one word.
5. different_in_first_50: take the first 50 counted words, count how many are different. "dog" and "dogs" are different.
Work alone. Do not compare with your partner until both of you have run --mark. Keep your mistakes in the notebook.
"""

def pick():
    """[(raw child lines, sentences as the code reads them)] for N random stories long enough to score."""
    files = sorted(glob.glob(os.path.join(ROOT, "data", "childes", "ENNI", "**", "*.cha"), recursive=True)); rng = np.random.default_rng(SEED); got = []
    for i in rng.permutation(len(files)):
        text = re.sub(r"\n\t", " ", open(files[i], encoding="utf-8", errors="ignore").read()); read = ss.sentences(text)
        names = [n for n in read if n and FIRST + 5 <= len(ss.flat(read[n])) <= 130]
        if not names: continue
        name = names[rng.integers(len(names))]; cur, raw = None, []
        for ln in text.split("\n"):
            if ln.startswith("@G:"): cur = ln[3:].strip()
            elif ln.startswith("*CHI:") and cur == name: raw.append(re.sub(r"\s*\x15[^\x15]*\x15", "", ln).replace("\t", " "))
        got.append((raw, read[name]))
        if len(got) == N: return got
    sys.exit("Could not find enough ENNI stories in data/childes/ENNI.")

def truth(story): w = ss.flat(story); return [len(w), len(story), len(set(w[:FIRST]))]

def load(who):
    rows = list(csv.DictReader(open(os.path.join(OUT, f"answers_{who}.csv")))); empty = [r["story"] for r in rows if any(not (r[c] or "").strip() for c in COLS)]
    if len(rows) != N or empty: sys.exit(f"{who}: finish all {N} stories first. Not filled in: {', '.join(empty) or 'rows are missing'}")
    return np.array([[float(r[c]) for c in COLS] for r in rows])
def icc(a, b):
    """Agreement of two counters on the same stories (1 = the same every time). ICC(2,1)."""
    x = np.column_stack([a, b]); n = len(x); m = x.mean(); r = 2 * ((x.mean(1) - m) ** 2).sum() / (n - 1); c = n * ((x.mean(0) - m) ** 2).sum(); e = ((x - x.mean(1)[:, None] - x.mean(0) + m) ** 2).sum() / (n - 1)
    return 1.0 if r + e == 0 else (r - e) / (r + e + 2 * (c - e) / n)
def compare(a, b, A, B, each=False):
    print(f"\n{A} and {B}")
    for j, c in enumerate(COLS):
        d = a[:, j] - b[:, j]; print(f"   {c:24s} the same on {int((d == 0).sum())} of {N}, average difference {abs(d).mean():.2f}, biggest {abs(d).max():.0f}, agreement (ICC) {icc(a[:, j], b[:, j]):.3f}")
        if each:
            for i in np.flatnonzero(d): print(f"      story {i + 1}: {A} {a[i, j]:g}, {B} {b[i, j]:g}")
    h, t = a[:, 0] / a[:, 1], b[:, 0] / b[:, 1]; print(f"   {'words per sentence':24s} average difference {abs(h - t).mean():.2f}, biggest {abs(h - t).max():.2f}, agreement (ICC) {icc(h, t):.3f}")

if __name__ == "__main__":
    sheet, ans = os.path.join(OUT, "worksheet.txt"), [os.path.join(OUT, f"answers_{w}.csv") for w in WHO]
    if "--mark" not in sys.argv:
        if any(map(os.path.exists, ans)): sys.exit("An answer file already exists. Move it first, so your counts are not lost.")
        S = pick(); os.makedirs(OUT, exist_ok=True)
        with open(sheet, "w") as f: f.write(RULES + "".join(f"\n===== Story {i} =====\n" + "\n".join(r) + "\n" for i, (r, _) in enumerate(S, 1)))
        for a in ans:
            with open(a, "w", newline="") as f: csv.writer(f).writerows([["story"] + COLS] + [[i, "", "", ""] for i in range(1, N + 1)])
        print(f"Wrote {N} stories to {os.path.normpath(sheet)}\nEach fill in your own answers file in data/hand_check, then run this again with --mark."); sys.exit()
    if not all(map(os.path.exists, ans)): sys.exit("Make the worksheet first: run this without --mark.")
    M, J = map(load, WHO); T = np.array([truth(s) for _, s in pick()], float)          # both people must be finished before the code's counts are shown
    compare(M, J, *WHO); compare(M, T, WHO[0], "code", True); compare(J, T, WHO[1], "code", True)
    print("\nFor every mismatch, go back to the story and write down who was wrong. Report these first numbers. Do not change the answer files afterwards.")
