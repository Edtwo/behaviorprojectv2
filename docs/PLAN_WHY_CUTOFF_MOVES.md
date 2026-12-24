# Analysis plan: why does the cutoff move? (ISS-42)

Written on 2026-12-20, before any of these results were computed. This is the analysis plan for the code
(authorship: README disclosure). It is NOT the ISEF research plan: the team writes that themselves.
Status: locked by a local git commit (plan + code) on 2026-12-20, before the code was run. Mihir chose not to push
it first, so the lock is a local timestamp, not a public one. Code: `src/ext_why_cutoff.py`.

## The question
Across labs the screen still sorts children well, but its cutoff breaks (ENNI to Gillam: catches 58%; Gillam to
ENNI: flags 80% of typical children). Is that because the CHILDREN differ, or because of HOW the sample was
collected: the STORY the child told, the ADULT who ran the session, or the RULES the typist used to end sentences?

## Data (all already on this computer; nothing new is downloaded)
- Gillam: 658 children told three stories in one session with one tester: McDonald's (a routine, no pictures),
  Late for School (a five-picture sequence, the closest match to ENNI's picture stories), Aliens (one picture).
  Every child told them in the same order (McDonald's, Late for School, Aliens), so "story" and "position in the
  session" cannot be fully separated. The board must say "story or position".
- Gillam headers also name the tester (346 children, 26 testers) and the typist (634 children, 31 typists).
- Conti4: 112 UK teens who did both a picture-book story and a conversation (second sample for the story test).
- ENNI: the home lab, used only for training and for the home reference values.

## The screen used in every test
Primary: the sentence-length screen (words per sentence + age), trained on ENNI only. Vocabulary is left out of
the primary screen because it changes with sample length in samples this short, and it added nothing at Gillam
(ISS-38). Secondary: the words-only screen (sentence length + vocabulary + age), reported next to it.
Cutoff: the board's rule (catch 90% of impaired ENNI children, chosen on children the model did not see).

## Tests, each run once (Holm correction across T1, T2, E, R1, R3)
**T1. Does the cutoff move with the story, in the same children?**
Each child's three stories are cut to the same length: the first 5 child sentences of each (children with at
least 5 sentences in every story; about 565). ENNI samples are cut to their first 5 sentences too, so short samples
are compared with short samples. Measure, among typical Gillam children, the share flagged at the ENNI cutoff in
each story. Test: Cochran's Q (the same children flagged or not in three stories). Each child is compared with
themself, so age is held constant automatically.
Counts as a real effect only if the gap between two stories is at least 10 points and the test passes after Holm.

**T2. Does the picture-sequence story travel best?**
For each story: distance from home = |share of typical children flagged - home share|, where home is ENNI at
the same 5-sentence length. The share of impaired children caught is reported next to it. Prediction: Late for School has the smallest distance, and the
95% interval (children resampled) for its difference from each other story excludes zero. If it holds, matching
the task could partly replace collecting local children. If not, the story is not the reason.

**E. Does the tester move typical children's scores?**
Typical Gillam children only, whole transcripts, testers with 15 or more typical children. Statistic: how much of
the variation in scores (after age) the tester explains, compared with 10,000 random shuffles of tester labels.
Real effect only if the shuffle test passes after Holm AND testers' false-alarm rates differ by at least 15 points.
Balance check, reported first: do testers' children differ in age, grade or ethnicity? Gillam was a national sample
and has no region field, so tester and region cannot be separated. The board must say so.

**R1. Does the typist move typical children's scores?** Same as E with typists, then again within testers
(typists shuffled only among children of the same tester), because typists and testers overlap (62%). It counts as
a typist effect only if the within-tester version also passes (p < 0.05).

**R3. Does using one sentence rule for both labs shrink the cutoff gap?**
Both labs' transcripts are re-cut by the same automatic sentence splitter (ext_auto_sentences.py, attempt 2,
trained on ENNI; it has never been run on Gillam). The screen and cutoff are rebuilt on re-cut ENNI and applied to
re-cut Gillam. Prediction: the distance from home (as in T2: typical children flagged, whole transcripts) shrinks by at least
5 points, with
a 95% interval excluding zero. Known cost: this splitter sorts children less well (ISS-39), so report sorting too.

**Second sample (not in the Holm family): Conti4.** Cutoff set on the teens' picture-book story (catch 90%,
chosen on teens the model did not see), applied unchanged to their conversation. Report how far the share caught
and the false alarms move. Same lab, same teens, only the task changes.

**Already measured, reported in the same section (no new test):** human vs machine typist on the 290 ENNI
recordings (ISS-41): same answers at the board's cutoff (caught 91% vs 96%, false alarms 47% vs 50%).

## Also reported (descriptive, no pass mark)
- Sorting (AUC) of each Gillam story on its own.
- Reliability inside the trained ages: how similar a child's scores are across the three stories (a lower bound,
  because story and position both change).
- A tiredness check: words per sentence in the first half vs the second half of the session, typical children.
- Expected interval widths, printed from the sample sizes before any result.

## Rules
- Change before running (2026-12-20): the mixed-effects model was replaced by Cochran's Q, because the needed
  package is not installed. Nothing had been computed.
- Change after a bug test with EVERY label scrambled (diagnoses, testers, typists, stories), before any real run:
  the distance from home first added the caught gap to the false-alarm gap. With scrambled labels R3 still
  "improved" by 0.20, because that measure rewards a version that simply flags more children. Distance now uses
  typical children only (calibration, which is what a reset with local typical children fixes).
- The code refuses to run twice (results file guard), as in ISS-41.
- No result is dropped. A failed prediction is reported as failed.
- Results go into the handoff as ISS-42 whatever they show.
