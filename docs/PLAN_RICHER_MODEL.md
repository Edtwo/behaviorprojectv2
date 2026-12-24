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

## Change made before any score was seen (2026-12-23)
A check of the measures, without looking at who has a disorder, showed 4.9 "extra" words per 100 in the new US stories and about 0.5 elsewhere. Cause: those typists left repeated words in ("the the boy", 3.9 per 100 words against 0.3), while the other two groups' files mark them and our cleaning drops them. So repeats of 1 to 4 words are now dropped the same way in all three groups before measures 1 to 5. Sentence length and word variety stay exactly as in the earlier tests.
Still different and not fixable: restarts with new words ("the boy the girl went") are marked in two places and not in the third.
Agreement with mistakes marked by hand in the files (rank correlation, before this change): 0.34 Canada, 0.36 first US lab. That is weak to moderate; hand marks are also incomplete (about half the children have none).

## Dutch, a small extra look (written before any Dutch score with these measures)
Children already used (Zwitserlood, first session), so practice only, with no pass mark. The same language model also reads Dutch, so nothing Dutch has to be built by hand. No grammar corrector is used for Dutch.
Question: does adding word surprise (all words) to the present three measures help when the tool is trained on Dutch children? Tested by 5-fold cross-validation, 20 shuffles, with a 95% range of the gain from redrawing children 2,000 times. Also reported: word surprise alone.
