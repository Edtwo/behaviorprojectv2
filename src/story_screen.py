# FirstWords - the self-setup story screen (engine only; it analyses nothing by itself).
#
# A place collects one picture story from about 60 typical local children. setup() learns, for each story:
#   - the common words: word-starts that most of those children say in this story (the "checklist" below),
#   - what is normal at each age for three counts: words per sentence, word variety, checklist words said.
# score() says how far a new child is from local children of the same age. No diagnosed child is needed to build it (the
# 60 must have no known language problem). It carries no scores, norms or trained weights from another language, but the
# recipe itself was designed on English and Dutch. The sums: a straight line, a subtraction, a division, an average.
# Counting common words is not new: Shivabasappa, Pena and Bedore 2018 (doi:10.1080/17549507.2017.1374462).
#
# A child is a dict: {"id", "age" (months), "stories": {story name: [[word, ...], ...]}} (one word list per sentence).
import re
from itertools import combinations
import numpy as np

MIN_WORDS = 30      # a story shorter than this is not scored
KEY = 4             # word-start length, so that most endings fold together ("jump", "jumped", "jumping")
ITEMS = 20          # words on a story's checklist. Only words of KEY letters or more count, which leaves out "the", "and"
MEASURES = ("sentence", "variety", "checklist")
FILL = {"uh", "um", "uhm", "ehm", "eh", "hm", "mm", "mhm", "uhu"}

def sentences(text, skip_before_g=True, keep_repeats=False):
    """Child sentences from a CHAT transcript in any alphabet, split by @G story marker: {marker: [[word, ...], ...]}."""
    text = re.sub(r"\n\t", " ", text); has_g = bool(re.search(r"^@G:", text, re.M))
    out, cur = {}, None
    for ln in text.split("\n"):
        if ln.startswith("@G:"): cur = ln[3:].strip(); continue
        if not ln.startswith("*CHI:"): continue
        if cur is None and has_g and skip_before_g: continue       # warm-up talk or practice story
        s = re.sub(r"\x15[^\x15]*\x15", " ", ln[5:])
        if not keep_repeats: s = re.sub(r"<[^<>]*>\s*\[/+\??\]", " ", s); s = re.sub(r"\S+\s*\[/+\??\]", " ", s)
        s = re.sub(r"\[[^\]]*\]", " ", s).replace("<", " ").replace(">", " "); w = []
        for t in s.split():
            if t.startswith(("&", "0", "+", "(.")) or re.match(r"^\(?\d", t): continue
            t = re.sub(r"@\S*$", "", t).replace("(", "").replace(")", "")
            t = "".join(c for c in t if c.isalpha() or c in "'-").lower().strip("'-")
            if not t or t in FILL or re.fullmatch(r"[xх]{2,}|yyy|www", t): continue   # Latin or Cyrillic x = unintelligible
            w.append(t)
        if w: out.setdefault(cur, []).append(w)
    return out

def flat(story): return [w for s in story for w in s]
def keys(story): return {w[:KEY] for w in flat(story) if len(w) >= KEY}

def variety(words, win=MIN_WORDS):
    """Average share of different words over every run of `win` words in a row."""
    return float(np.mean([len(set(words[i:i + win])) / win for i in range(len(words) - win + 1)]))

def build_checklists(kids):
    """For each story, the ITEMS word-starts that the most setup children said (ties broken by alphabet)."""
    out = {}
    for name in sorted({n for k in kids for n in k["stories"]}):
        c = {}
        for k in kids:
            if len(flat(k["stories"].get(name, []))) >= MIN_WORDS:
                for x in keys(k["stories"][name]): c[x] = c.get(x, 0) + 1
        out[name] = sorted(c, key=lambda x: (-c[x], x))[:ITEMS]
    return out

def measure(story, checklist):
    w = flat(story)
    if len(w) < MIN_WORDS: return None
    ks = keys(story)
    return dict(sentence=len(w) / len(story), variety=variety(w), checklist=float(sum(x in ks for x in checklist)), total=float(len(w)))

def _lines(kids, lists, use):
    norm = {}
    for name in lists:
        rows = [(k["age"], measure(k["stories"][name], lists[name])) for k in kids if k["stories"].get(name)]
        rows = [(a, m) for a, m in rows if m]
        if len(rows) < 10: continue
        a = np.array([x for x, _ in rows], float)
        for u in use:
            y = np.array([m[u] for _, m in rows]); b, c = np.polyfit(a, y, 1); sd = np.sqrt(((y - b * a - c) ** 2).sum() / (len(y) - 2))
            if sd > 1e-9: norm[name, u] = (b, c, sd)
    return norm

def _score(kid, lists, norm):
    z = {}
    for name, story in kid["stories"].items():
        m = measure(story, lists[name]) if name in lists else None
        if m is None: continue
        for u in MEASURES:
            if (name, u) in norm: b, c, sd = norm[name, u]; z.setdefault(u, []).append((m[u] - b * kid["age"] - c) / sd)
    if not z: return None, {}
    parts = {u: float(np.mean(v)) for u, v in z.items()}
    return float(np.mean(list(parts.values()))), parts

def setup(kids, flag_share=0.20, use=MEASURES, folds=10, seed=0):
    """Learn a place from its typical children. The flag line comes from children scored by a setup that did not
    include them: a checklist always fits the children it was built from, which would set the line too high.
    A line is kept for every set of stories, so a child who told one story is held to one-story scores."""
    kids = [kids[i] for i in np.random.default_rng(seed).permutation(len(kids))]
    names = sorted({n for k in kids for n in k["stories"]}); held = {}
    sets = [c for r in range(1, len(names) + 1) for c in combinations(names, r)]
    for f in range(folds):
        rest = [k for i, k in enumerate(kids) if i % folds != f]; l = build_checklists(rest); n = _lines(rest, l, use)
        for k in kids[f::folds]:
            for c in sets:
                if all(len(flat(k["stories"].get(x, []))) >= MIN_WORDS for x in c):
                    s = _score({**k, "stories": {x: k["stories"][x] for x in c}}, l, n)[0]
                    if s is not None: held.setdefault(c, []).append(s)      # None: fewer than 10 children told that story
    lists = build_checklists(kids)
    return dict(checklists=lists, norm=_lines(kids, lists, use), n=len(kids),
                line={c: float(np.quantile(v, flag_share)) for c, v in held.items() if len(v) >= 10})

def score(kid, place):
    """(score, parts, flagged). Lower = further below local children of the same age. None = not enough speech."""
    s, parts = _score(kid, place["checklists"], place["norm"])
    told = tuple(sorted(n for n, st in kid["stories"].items() if n in place["checklists"] and len(flat(st)) >= MIN_WORDS))
    return s, parts, (None if s is None or told not in place["line"] else s < place["line"][told])
