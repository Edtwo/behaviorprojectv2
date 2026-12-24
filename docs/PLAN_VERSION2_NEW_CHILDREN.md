# Plan: the one-time test of version 2 on new English-speaking children

**Locked on 2026-12-24.** Mihir chose the pass mark (0.78). Johnathan agrees with leading with the tool. No new child's data had been received, opened or counted when this was written. This is a technical plan for the code, drafted by Claude (AI), not the students' research plan. It is saved on this laptop with a date. It has not been put online yet, so say that if asked.

## The question
Does version 2, unchanged, sort children it has never seen?

## The rules (two, both counted in the tally)
1. **It works:** sorting score (AUC) of **0.78 or higher**.
2. **Word surprise helps:** version 2 scores higher than the same tool without word surprise (sentence length and word variety). The 95% range of the difference is reported beside it.

Rule 1 decides whether we may say "version 2 passed on new children". Rule 2 decides whether we may say "word surprise helped on new children". One can pass while the other fails, and both are reported either way.

**Why 0.78:** Mihir picked it, between the 0.75 used for version 1 in new places and the 0.80 used for version 2 on recordings. With a group the size of the Australian one (129 typical, 91 with a disorder), the chance of reaching it is about 100%, 95% or 68%, if the new children are like our Canadian, first US or newest US group (`src/plan_new_test.py`). These are guesses from children already used, and version 2 was picked on them, so the real chances may be lower.

## What counts as new
- English. No child in the set was ever scored by this project, and no result from it was used to pick anything.
- Typed stories, or recordings we type automatically, with each child's age and a label for each child.
- At least 40 typical children and 15 with a disorder, each with 50 words or more, and overlapping ages between 4 and 11.
- The label is not tied to who typed the file, where it was recorded or which task was used. If it is, the set is only described, not tested.
- If more than one set qualifies, every one is run and reported. We don't pick the best.

## Version 2, frozen
- Three measures: words per sentence, word variety (average over runs of 50 words), word surprise (Qwen2.5-1.5B). Each is compared with what the setup children do at that age (a straight line), then averaged with equal weight.
- Setup uses only typical children from the new place. **90 or more typical children:** 60 random ones set it up and are never scored, repeated 500 times and averaged. **Fewer than 90:** each typical child is scored against all the other typical children, and children with a disorder against all typical children.
- Flag line: where 1 in 5 of the setup children fall.
- The whole story is used. Stopping early is reported beside it, with no pass mark.
- Children with an unclear label are left out of the two rules and reported separately.
- Code, by fingerprint (`git hash-object`): `src/ext_simple_version.py` ba4e7c4e4bf7, `src/ext_fair_surprise.py` 34f418f3a247, `src/ext_richer_prep.py` 24aab18341b8. Language model snapshot 8faed761d45a. The only new code allowed is the part that reads the new files, written and checked before any score is computed.

## Always reported, no pass mark
Version 1, sentence length alone, and age alone. Children caught and typical children flagged. False flags for Black and white typical children, with the number in each group, if the set says. Everything goes in the log even if it looks bad.

## Before the run
Allowed: counting children, ages, files and words, and checking how files were typed. Not allowed: comparing any measure between the two groups. Any change forced by how files are typed is written here first, with the date.

## The run
Once. Children are redrawn 2,000 times for the 95% range. The result goes in `PROJECT_HANDOFF.md` and `docs/EVERY_TEST.md`, pass or fail. The marks above will not move.
