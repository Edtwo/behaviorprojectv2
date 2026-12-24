# Plan: can a richer model sort better? (written by Claude, 2026-12-23, before any score was seen)

**Status: development.** All three groups were scored before, so nothing here can prove a new tool works. A win here only earns a fresh locked test on new children. It is not in the 24-test tally.

**Children:** Canada (ENNI, 360), first US lab (Gillam, 662), new US children (LDbase, 403 with a clear label).
**Why this could work:** hand-counted grammar mistakes separate these children well (Guo et al. 2019, doi:10.1044/2019_AJSLP-18-0228, same Canadian stories). The present tool never looks at mistakes.
**Everything runs on one laptop.** No child's words are sent anywhere, printed or committed.

## Measures added to the present three (sentence length, word variety, age)
1. `mistakes`: words a grammar-correcting model (T5) changes, per 100 words.
2. `mistakes, fair count`: the same without changes that are normal in African American English (missing is/are/was/were/'s, -s and -ed endings, was/were swaps, ain't/don't type changes).
3. `kinds`: four rates: missing small word, wrong ending, other swapped word, extra word.
4. `surprise`: how unexpected each word is to a language model (Qwen2.5-1.5B), all words and small words only.
5. `meaning`: the language model's inner numbers, averaged over the child's words, shrunk to 20 numbers learned from the training children only.

## Versions compared
present tool; + mistakes; + fair count; + surprise; + mistakes + surprise; + fair count + surprise; + kinds + surprise; + meaning; + everything.
Same recipe for all: scaled, balanced logistic regression (strength 1; 0.01 for the two versions with `meaning`).

## Test
Learn from two places, score the third. Three turns.
The version is chosen inside the two training places only (learn from one, score the other, both ways, best average wins). So the choice never sees the place being scored.

## Rule, fixed now
Worth a locked test if the chosen version beats the present tool (trained on the same children) by at least **0.03 AUC on average over the three places**, and the 95% range of that average is above 0. Children are redrawn within each place, 2,000 times.
Also reported whatever happens: every version in every place, children caught when 1 in 5 typical children are flagged, and typical Black and white children flagged.
