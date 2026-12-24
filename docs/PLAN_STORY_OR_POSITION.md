# Analysis plan: the story or its place in the session? One story or several? (ISS-43)

Written on 2026-12-20, after ISS-42 and before any of these results were computed. Analysis plan for the code
(authorship: README disclosure); NOT the ISEF research plan (the team writes that). Code: `src/ext_story_or_position.py`.
Locked by a public push of this plan with its code before the real run.

## Why
ISS-42 found that, in the same Gillam children, the story moved the share of typical children flagged by up to 16
points. Two weaknesses: Gillam's stories were always told in the same order (story and position mixed), and it is
one dataset. The judge also flagged that a child's score agreed only weakly from one story to the next (0.32-0.43).

## Data (on this computer)
ENNI: every child told six stories, A1 A2 A3 and B1 B2 B3 (A and B are matched sets, 1 = simplest, 3 = hardest).
Half the children told the A set first and half the B set first, so the same story was told first by some children
and fourth by others. This separates the story from its position. Files whose story order is not one of the two
standard orders are left out; a child with two files keeps the first.
Gillam (three stories, fixed order) is used only as a second sample for S2.

## The screen
Sentence-length screen (words per sentence + age), as in ISS-42. Inside ENNI every score comes from a screen that
never saw that child (5 folds by child). Cutoff: the board's rule (catch 90% of impaired samples), chosen inside the
training folds.

## S1. Does the story move the cutoff once position is accounted for? (Holm family)
First 5 sentences of each of the six stories (children with at least 5 in every story). Model on typical children:
flagged = child + story + position (linear, child means removed). Statistic: the spread of the six story effects
(largest minus smallest, in points). p-value: 10,000 shuffles of story labels within each child, keeping position.
Counts as a story effect only if the spread is at least 10 points and p < 0.05 after Holm.
Also reported: the spread of position effects (same method), flags by story in each order group, and the share of
impaired children caught by story. Direction, secondary: the hardest stories (A3, B3) flag fewer typical children
than the simplest (A1, B1).

## S2. With the same number of sentences, is a mix of stories more consistent than one story? (Holm family)
Matched-set design: each child gives two parallel samples, one from the A set and one from the B set.
- Mix: sentences 2 and 3 of each story in a set (6 sentences).
- One story: sentences 2 to 7 of one story (6 sentences), for A2 vs B2 and A3 vs B3.
Opening sentences are skipped in both, because story openings are formulaic.
Consistency = Spearman correlation between a child's A-sample and B-sample words per sentence, with age taken out.
Sorting uses screens trained on other children's samples of the same kind. Prediction: mix minus one story (average of the two pairs) is at least 0.10,
with a 95% interval (children resampled) above zero, p < 0.05 after Holm.
Also reported: sorting (AUC) for each kind of sample; Gillam (second sample, screen trained on ENNI): AUC of a mix
(sentences 2-3 of each of the three stories) vs one story (sentences 2-7), with intervals.

## S3. Consistency at longer lengths (descriptive; added after the judge's comment on ISS-42)
Spearman between a child's A-set and B-set scores using the first 10 sentences of each set and the whole set, with
AUC at each length. This checks the board's "10 sentences are enough" claim against consistency, not just sorting.

## Rules
- Change after a bug test with every label scrambled, before any real run: consistency first compared screen
  scores, which include age. Age is the same in both samples of a child, so scrambled labels still gave 0.87-0.91.
  Consistency now compares words per sentence with age taken out (the only part that can differ). The old version
  is still printed for comparison with ISS-42.
- Runs once (results file guard). A scrambled-label bug test (diagnoses, stories, order groups) runs first.
- Disclosure: the bug test scrambled labels but kept each child's own sentences, so its consistency numbers were close
  to real ones (S3 about 0.38 / 0.52 / 0.78; S2 mix and one story about equal). S3 is descriptive. S2's likely outcome
  was therefore partly visible before the real run; S2 was not changed because of it. Future bug tests also scramble
  sentences across children.
- Every result is reported, including failures, as ISS-43 in the handoff.
