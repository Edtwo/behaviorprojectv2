# Every test we set a rule for first

> List put together by Claude (AI) from the project log and results files. Bring it in the binder. The older practice board (Canva page 2) shows six of these; the thinner one (page 6) shows Russian and the recordings.

Built on 2026-12-23 from PROJECT_HANDOFF.md (issue log 0c and sections 0g, 0h), docs/NEW_DIRECTION.md, docs/PLAN_*.md, the rule text at the top of the scripts, the git history, and results/*.csv. Read only. No transcript was opened. Numbers marked (csv) were checked against the results file; the others come from the log because no results file is in the repo.

> **Totals: 26 tests with a verdict, 7 passed, 19 failed, plus 2 results taken back.** Rows 26 and 27 were added last (Dec 24). Four of the 7 passes (rows 7, 16, 26, 27) use the same 290 recordings, so they are not four separate proofs.

## How the count was checked before rows 22 and 23 were added

**At that point (rows 1 to 21) two counts were in use, and they agreed with each other.**

- "4 passed of 20, plus 2 retractions" (docs/NEW_DIRECTION.md): 20 tests with a verdict = 4 passed + 16 failed. Plus 2 results taken back. 22 items.
- "16 other tests: 2 held up, 12 did not, 2 taken back" (board figure fig32): the board names 6 tests in full (2 YES, 4 NO), then 16 others. 6 + 16 = 22. Held up 2 + 2 = 4. Did not 4 + 12 = 16. Taken back 2.

Three things a judge should hear with the count, because the plain count hides them:

1. One of the 2 "taken back" results (R3) did meet its pass rule. By the rules alone, 5 of 21 passed, and one of those 5 was withdrawn after a check. So "4 passed of 20" is true only because R3 is moved out of the 20 and into the retractions.
2. The other "taken back" result (the July language-type idea, ISS-16) never had a pass rule. It is a withdrawn finding, not a test with a rule set first. Strictly, the list of tests with a rule set first has 21 rows: 4 held, 16 failed, 1 taken back.
3. "Rule set before the run" is shown by a commit made before the result commit for 16 of the 21 rows (often only minutes before, since plan, run and write-up were pushed in one sitting). For the other 5 it rests on the project's own word (see the last column and the notes).

## The table (27 rows, oldest first)

Proof column: A = plan and rule committed before the result commit. B = rule is written in the script, but the script was first committed together with its result. C = the log says a rule was set first; nothing in the repo shows when.

| # | Test, in plain words | Date | Rule set beforehand | Result | Verdict | ISS | Proof |
|---|---|---|---|---|---|---|---|
| 1 | Voice pitch alone tells the toddler from the parent | Nov 25 | "Signal check first". No number for the bar is on record | AUC 0.73 to 0.84; would drop about a third of the child's speech | Failed | ISS-32 | C. Script not kept in the repo |
| 2 | English screen used on Dutch children | Dec 12 (recorded Dec 21) | AUC at least 0.75 | 0.724 [0.63, 0.81], 120 children (csv) | Failed, near miss | ISS-44 | C. First left out, added 9 days later |
| 3 | Stop reading as soon as the screen is sure | Dec 12 | Must beat a fixed screen of the same average length. No number for the bar is on record | Canada: Youden J 0.426 vs 0.475. USA: 0.437 vs 0.417, difference [-0.052, +0.093] | Failed | none (handoff 0h) | C. Code not kept |
| 4 | Teammate's cut-first voice filter, step 1 | Dec 14 to 16 | Language age at most 6 months off | 15.5 months off | Failed | none (handoff 0g) | A, on a side branch only (script committed Dec 13 to 14, before the run) |
| 5 | Leaving out vocabulary shrinks the Black-white false-flag gap | Dec 15 to 16 | 95% interval of the change in the gap is below 0, and catch falls by no more than 5 points overall and 10 for Black children | Gap change -8 points [-19, +4] | Failed | ISS-38 | B. The script itself says a first look used the same children the day before |
| 6 | Put sentence breaks back from the words alone | Dec 16 | AUC falls by 0.04 or less in both labs | Fell 0.059 (Canada, 0.861 to 0.802) and 0.061 (USA, 0.806 to 0.745). A second try under the same rule also failed | Failed | ISS-39 | B |
| 7 | First (trained) screen on real recordings, nobody helping | Dec 16 | AUC at least 0.75, lower end of interval at least 0.65, at most 0.07 below typed | 0.881 [0.83, 0.93] vs 0.821 typed, 290 recordings (csv) | Passed | ISS-41 | A |
| 8 | The story changes how many typical children get flagged (USA, same children) | Dec 20 | Gap of at least 10 points between two stories, and p below 0.05 after correction | 59% to 75%, gap 16 points, p below 0.0001 (csv) | Passed | ISS-42 T1 | A (local commit, not pushed first) |
| 9 | The picture-sequence story lands closest to the home lab | Dec 20 | Its distance from home is the smallest, and the interval of the difference leaves out zero | Difference -0.01 [-0.06, +0.04] (csv) | Failed | ISS-42 T2 | A (local) |
| 10 | The tester changes typical children's scores | Dec 20 | Shuffle test passes after correction, and testers' false-flag rates differ by at least 15 points | p = 0.12 (0.37 corrected) (csv) | Failed | ISS-42 E | A (local) |
| 11 | The typist changes typical children's scores | Dec 20 | Passes, and also passes among children of the same tester | p = 0.15; same tester p = 0.38 (csv) | Failed | ISS-42 R1 | A (local) |
| 12 | One machine sentence rule for both labs closes the gap between labs | Dec 20 | Gap shrinks by at least 5 points, interval leaves out zero | Gap 0.16 to 0.01, change -0.15 [-0.19, -0.08], corrected p = 0.002 (csv). Met the rule. A check then showed the rule had borrowed the home lab's sentence lengths | Taken back | ISS-42 R3 | A (local) |
| 13 | The story, not its place in the session, moves the flags (Canada) | Dec 20 | Spread of at least 10 points, and p below 0.05 after correction | 11 points [7, 19], corrected p = 0.028 (csv). Only just | Passed | ISS-43 S1 | A |
| 14 | Six sentences from a mix of stories are more consistent than six from one story | Dec 20 | Gain of at least 0.10, and p below 0.05 | +0.08 [-0.00, +0.16], p = 0.059 (csv) | Failed | ISS-43 S2 | A. The log says a bug test let the likely answer be partly seen first |
| 15 | Self-setup screen (60 typical children) in Russian, locked, run once | Dec 22 | AUC at least 0.75 | 0.602 [0.47, 0.73], 77 children (csv) | Failed, clearly | ISS-45 | A |
| 16 | Self-setup screen on real recordings | Dec 22 | AUC at least 0.75, and at most 0.07 below typed | 0.845 [0.78, 0.91] vs 0.824 typed (csv). Same children as row 7 | Passed | ISS-50 | A |
| 17 | Self-setup screen is as good as the trained screen on those recordings | Dec 22 | At most 0.03 below the trained screen (0.881) | 0.036 below | Failed | ISS-50 | A |
| 18 | D1: a calculated flag line needs fewer setup children | Dec 23 | With 40 or fewer children, 9 in 10 groups flag within 10 points of 20%, in both countries, and catch no more than 3 points lower at 60 | USA with 40: 10.8% to 30.5% (limit 10% to 30%) (csv). Close call. On the other reading of the rule (share of groups inside the range) it is 91%, which would just pass; the stricter reading was kept | Failed (dropped) | ISS-51 D1 | A |
| 19 | D2: a second look at flagged children cuts false flags | Dec 23 | False flags fall by at least 7 points, catch falls by no more than 3 | False flags fell 9 to 13 points, catch fell 13 to 26 (csv) | Failed (dropped) | ISS-51 D2 | A |
| 20 | D3: one extra automatic measure sorts better | Dec 23 | AUC gain of at least 0.03 in both countries, interval above 0 in both, corrected for six tried | Best of six: +0.052 USA [0.021, 0.085], +0.018 Canada [-0.028, 0.063] (csv) | Failed (dropped) | ISS-51 D3 | A |
| 21 | D4: lead with the first screen moved to a new country, with a local flag line | Dec 23 | In both countries, catch no more than 3 points lower and false flags no more than 3 points higher than the 60-child version | USA met it (catch +3.1, flags -2.2). Canada missed: catch 3.7 points lower (csv) | Failed (dropped), close call | ISS-51 D4 | A |
| 22 | Self-setup screen on UK teenagers, one story, run once | Dec 23 | AUC at least 0.75 | 0.694 [0.521, 0.848], 118 teens (csv). Caught 54%, flagged 22%. An older model had already scored these teens (0.70) | Failed | ISS-56 A | A |
| 23 | Typical children are flagged evenly across ages (Croatian, Mandarin, Hebrew) | Dec 23 | Largest gap between age thirds, languages pooled, under 10 points | 6.8 points [1.8, 15.2], 463 children (csv). Hebrew alone: 24 points | Passed when pooled, uneven in Hebrew | ISS-56 B | A |
| 24 | Screen trained in Canada, used on US children never scored before, run once | Dec 23 | AUC at least 0.75 | 0.740 [0.661, 0.814], 403 children, 50 with a language problem (score plus plan or parent concern, not a clinic diagnosis) | Failed, near miss | ISS-58 | A |
| 25 | Grammar measures must be learned locally while the core travels (same children, run once) | Dec 23 | Extra loss from borrowing above 0, 95% interval leaves out 0 | +0.007 [-0.034, +0.053] | Failed | ISS-58 | A |
| 26 | Version 2 (with word surprise) on real recordings, nobody helping | Dec 24 | AUC at least 0.80, lower end of interval at least 0.70 | 0.923 [0.873, 0.960], 290 recordings of 276 children (csv). Caught 90%, flagged 22%. Same recordings as rows 7 and 16. Part of this score comes from the machine mishearing children with DLD more often; see ISS-68 | Passed | ISS-68 | A |
| 27 | Word surprise still helps on recordings | Dec 24 | At least +0.02 over length and variety, interval above 0 | +0.083 [0.036, 0.130] (csv). Counting surprise only on words the machine heard right: +0.057 [0.005, 0.113], checked afterwards | Passed | ISS-68 | A |

Also taken back, but not a test with a rule set first:

| Item | Date | What happened | ISS |
|---|---|---|---|
| "The best marker depends on the type of language" (a July finding) | found Jul 20, withdrawn Jul 20 (commit Jul 29) | Adding Mandarin contradicted it. No pass mark had been set | ISS-16 |

## Totals

| | Count | Rows |
|---|---|---|
| Tests with a verdict | 26 | all rows except 12 |
| Passed and kept | 7 | 7, 8, 13, 16, 23, 26, 27 |
| Failed | 19 | 1 to 6, 9 to 11, 14, 15, 17 to 22, 24, 25 |
| Taken back | 2 | row 12 and the July idea |
| All items | 28 | 27 rows plus the July idea |

The older board was made before rows 22 and 23. The six tests it (page 2) shows in full are rows 15, 2, 7, 16, 17 and 5 (YES for 7 and 16, NO for the other four). The 16 "other" are rows 1, 3, 4, 6, 9, 10, 11, 14, 18, 19, 20, 21 (12 that did not hold), rows 8 and 13 (2 that held), and row 12 plus the July idea (2 taken back). It adds up.

**Which count is right:** both, they are the same count split two ways. No number was adjusted to make them match.

**Same-looking numbers that are different tests:** the trained screen in Dutch is 0.724 [0.63, 0.81] in row 2 (all 120 children) and 0.72 [0.55, 0.87] on the board (same screen family, but judged next to the 60-child setup, which leaves only 20 typical children each time).

## Where the count could fairly be argued

- **Row 12 (R3)** passed its own rule. Say "5 met their rule, and we withdrew one after checking it". That is more exact than "4 of 20".
- **The July retraction** was not a pre-set test. Saying "2 retractions" next to the 20 is fine. Saying all 22 had a pass mark set first is not.
- **Weak proof for 5 rows.** Rows 1, 2 and 3 have no commit showing the rule came first, and rows 1 and 3 have no number for the bar anywhere. Rows 5 and 6 were committed with their results. (Row 4 has a commit, but on a side branch; rows 8 to 12 were committed locally, not pushed first.) All five failed, so the weak proof cannot have helped the project look better.
- **Not independent.** Rows 8 to 12 are one plan on one dataset. Rows 16 and 17 are one run on the same recordings as row 7. Rows 18 to 21 used children already analysed many times. Only row 15 (Russian) was a locked test on children never scored before, and it failed. Row 7 used test children never used for training or tuning.
- **Two of the four passes are narrow.** Row 13 cleared a 10-point bar with 11 points and an interval down to 7. Row 8 mixes story with story order.
- **Rules with a pass mark that the count leaves out** (each would change the count if added):
  - The rule for choosing the tool's version before the Russian run (Dec 22): the common-word list had to beat the plain version by 0.02 on average and never lose 0.01. It did not qualify (2 of 3 conditions false in the choice file), so the plain version went. A selection rule, not counted.
  - "Better than the English screen in Russian" (ISS-45 S1): by plan tested only after a pass, so never reached. The numbers were still printed: difference -0.004 [-0.04, +0.03].
  - First half of the "replaces the trained screen in English" rule: at most 0.02 below on typed stories. Met (-0.015). Row 17 is the second half, which failed, so the whole rule failed and is counted once.
  - The stated guess in ISS-43 that longer stories flag fewer children: +3 points [-1, +6], not supported. A direction with no pass mark.
  - Row 7's plan gave the same verdict rule to a retrained version (0.878, would pass). Reported next to the main result, not counted.
  - Row 6 was tried twice under the same rule and row 18 had two versions; row 20 had six candidate measures. Each is counted once.
- **Before November:** the summer work used "gates" (for example the Spanish level estimator failed its gate in July), but no pass mark for them is written down with a date, and NEW_DIRECTION.md says plainly that the board's first four hypotheses had no pass marks set first. They are outside this list.

## Practice runs with word surprise (not counted in the 26)

These used children who had already been used, so they can't pass or fail as tests. They are listed here because the board shows version 2.

- **Larger version** (word surprise plus a grammar corrector, trained on two groups and scored on the third): the plan, written first, asked for a gain of at least 0.03 with a range above 0. It got 0.073 [0.048, 0.100]. This met the rule, but it is practice, so it is not counted as a pass (ISS-64, `docs/PLAN_RICHER_MODEL.md`).
- **Version 2 on the board** (length, variety, word surprise, 60 typical local children): picked after seeing scores. Next to length and variety it gained 0.053 [0.030, 0.078] on average. Next to sentence length alone it gained 0.073 [0.050, 0.096] on average, and only 0.035 [0.007, 0.062] in the first US lab (`results/simple_version.csv`).
- **It flags more typical Black children:** 36% to 42% in the first US lab, 23% to 28% in the new US group. White children: 17% to 17% and 20% to 19%.
- **Improvement loop, Dec 24 (ISS-68, `docs/REPORT_DEC24_IMPROVEMENT_LOOP.md`):** each idea had a keep-or-drop rule written first. Kept: the check against rare words, the check against shuffled words, the setup card. Dropped: four fixes for the Black and white gap, reading local stories first, a story content score, locally judged grammar. Not steady enough: two halves of one child's stories in the US groups. Round 2: dialect grammar put into typical stories raised false flags by 5 points (first US lab) and 12 (Canada), and words marked as mistakes were more surprising than the child's other words (96% and 71% of the time). Round 3, failed: a list of the child's 5 most surprising words held a marked mistake more often than their 5 rarest words in Canada (66% against 38%) but not in the first US lab (42% against 46%).
- **Dutch look:** 0.698 to 0.825, but typed corrections appear only in files of children with DLD, so part of this may be the typist. No claim is made.

## Checks run without a rule set beforehand (exploratory, descriptions only)

- English groups the size and age of the Russian test, what one setup of 60 gives, and quiet children counted as flagged (ISS-57, Dec 23).
- Toddler and school-age transfer, and setting a cutoff from typical children only (ISS-34, ISS-35, ISS-31, ISS-28, Nov 24 to 25).
- Real home recordings of five toddlers, and the child-voice filter built from the speech model (ISS-29, ISS-36, Nov 25).
- Reproducing the board numbers from a fresh download (ISS-33), and the omission-code check (ISS-37).
- Checks added after the recordings result: background sound, examiner talk, pauses inside sentences, the other lab's cutoff on recordings (ISS-41, labelled "after").
- Checks added after ISS-42: whole-transcript flags without each story, UK teens story vs conversation (+8 points [-2, +18], no pass mark), tiredness within a story.
- How consistent one child's score is at 5 and 10 sentences and a whole set: 0.41, 0.56, 0.80 (ISS-43 S3, planned as a description).
- Around the Russian test: all ages, each measure alone, same-typist setup, bilingual children flagged 53% vs 21%, three robustness runs (planned descriptions, no verdict); a second scoring by a separate script (0.605).
- English development data for the self-setup tool: Stage A comparison with the trained screen, intervals worked out after the Russian run, one to three stories, what a flag means per 100 children, hidden undiagnosed children in the 60, setup by 30 Black instead of 30 white children, local vs borrowed setup (ISS-45 follow-ups 1 to 3).
- How few setup children (ISS-47), whether any flag line reaches 80% caught and 80% cleared (ISS-48), typing cost and the race gap with one measure (ISS-49). The "about 72 children" rule in ISS-49 was set after seeing the sizes, so it is a description.
- The full audit of numbers and sources (ISS-46) and the mock-judge rounds (ISS-47 to ISS-52). These are reviews, not tests of the tool.
