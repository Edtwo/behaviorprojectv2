# FirstWords - the self-setup story screen (engine only; it analyses nothing by itself).
#
# A place collects one picture story from about 60 typical local children. setup() learns, for each story:
#   - which words those children use for these pictures (the story checklist),
#   - what is normal at each age for three counts: words per sentence, word variety, checklist words said.
# score() says how far a new child is from local children of the same age. No diagnosed child is needed, nothing is
# borrowed from another language, and there is no trained model: a straight line, a subtraction, a division, an average.
#
# A child is a dict: {"id", "age" (months), "stories": {story name: [[word, ...], ...]}} (one word list per sentence).
import re
import numpy as np

MIN_WORDS = 30      # a story shorter than this is not scored
KEY = 4             # word-start length, so that most endings fold together ("jump", "jumped", "jumping")
MEASURES = ("sentence", "variety", "checklist")
FILL = {"uh", "um", "uhm", "ehm", "eh", "hm", "mm", "mhm", "uhu", "э", "ээ", "эм", "мм", "угу"}
RULE = dict(min_share=0.20, ratio=2.0, max_items=30)   # provisional until the plan is locked

def sentences(text, skip_before_g=True):
    """Child sentences from a CHAT transcript in any alphabet, split by @G story marker: {marker: [[word, ...], ...]}."""
    text = re.sub(r"\n\t", " ", text); has_g = bool(re.search(r"^@G:", text, re.M))
    out, cur = {}, None
    for ln in text.split("\n"):
        if ln.startswith("@G:"): cur = ln[3:].strip(); continue
        if not ln.startswith("*CHI:") or "[+ bch]" in ln: continue
        if cur is None and has_g and skip_before_g: continue       # warm-up talk or practice story
        s = re.sub(r"\x15[^\x15]*\x15", " ", ln[5:])
        s = re.sub(r"<[^<>]*>\s*\[/+\??\]", " ", s); s = re.sub(r"\S+\s*\[/+\??\]", " ", s)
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
def keys(story): return {w[:KEY] for w in flat(story)}

def variety(words, win=MIN_WORDS):
    """Average share of different words over every run of `win` words in a row."""
    return float(np.mean([len(set(words[i:i + win])) / win for i in range(len(words) - win + 1)]))

def build_checklists(kids, rule=None):
    """Word-starts many local children use in this story and far fewer use in any other story they told."""
    r = {**RULE, **(rule or {})}; share = {}
    for name in sorted({n for k in kids for n in k["stories"]}):
        told = [keys(k["stories"][name]) for k in kids if k["stories"].get(name)]
        c = {}
        for ks in told:
            for x in ks: c[x] = c.get(x, 0) + 1
        share[name] = {x: n / len(told) for x, n in c.items()}
    out = {}
    for name, sh in share.items():
        others = [v for k, v in share.items() if k != name]
        keep = [(x, p) for x, p in sh.items() if p >= r["min_share"] and all(p >= r["ratio"] * o.get(x, 0) for o in others)]
        out[name] = [x for x, _ in sorted(keep, key=lambda t: (-t[1], t[0]))[:r["max_items"]]]
    return out

def measure(story, checklist):
    w = flat(story)
    if len(w) < MIN_WORDS: return None
    ks = keys(story)
    return dict(sentence=len(w) / len(story), variety=variety(w), checklist=float(sum(x in ks for x in checklist)))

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

def setup(kids, flag_share=0.20, use=MEASURES, rule=None, folds=10):
    """Learn a place from its typical children. The flag line comes from children scored by a setup that did not
    include them: a checklist always fits the children it was built from, which would set the line too high."""
    lists = build_checklists(kids, rule); held = []
    for f in range(folds):
        rest = [k for i, k in enumerate(kids) if i % folds != f]; l = build_checklists(rest, rule); n = _lines(rest, l, use)
        held += [s for s in (_score(k, l, n)[0] for i, k in enumerate(kids) if i % folds == f) if s is not None]
    return dict(checklists=lists, norm=_lines(kids, lists, use), line=float(np.quantile(held, flag_share)), n=len(held))

def score(kid, place):
    """(score, parts, flagged). Lower = further below local children of the same age. None = not enough speech."""
    s, parts = _score(kid, place["checklists"], place["norm"])
    return s, parts, (None if s is None else s < place["line"])
