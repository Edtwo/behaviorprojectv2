# What was tried and changed on December 24, 2026 (while Mihir was away)

> Written by Claude (AI). Practice results use children we have already used, so none of them is proof. Newest status first.

**Status: still running. Seven research agents, eight rounds of tests, judged after each board change.**

## Short version
- **Biggest gain:** version 2 (with word surprise) passed both rules we set before running it on the 290 recordings: 0.92 against 0.84 without word surprise. The catch: the computer mishears children with DLD more often, and that alone scores 0.90. Checked further in round 8: with children matched on mishearing it falls to 0.80. The same stories typed by people score 0.89.
- **Newest idea that worked (practice):** the tool stops listening once it is sure. On the 290 recordings it needed 4.2 minutes instead of 8.6 and gave the same answer as the whole recording 99% of the time. It caught 88% instead of 90%.
- **Biggest problem, still open:** version 2 wrongly flags 42% of typical Black children in the first US lab, against 17% of white children. Five fixes failed. Four forms of dialect grammar explain at most about 5 of those 25 points.
- **Judges (AI, project only, out of 75):** morning board against the one before it, 58 and 59 against 56 and 56. Board with round 2 against the morning board, 57 and 57 against 56 and 55. The second gain (+1 and +2) is small enough to be noise. The same morning board got 58 and 59 in one round and 56 and 55 in the next, so read only the difference inside a round.
- **Two more board rounds, same judges' wording.** Shorter and larger text: 56 and 55.5 against 55.5 and 55.5. Then the cut facts put back in the empty space: 55.5 and 58 against 54.5 and 57. Both were kept because neither judge scored either change lower. Each gain is 1 point or less, so it could be noise.
- **Rounds 11 to 13, new against old in the same round:** stopping early 55.5 and 58 against 55 and 57. Mishearing chart and time fact 57 and 58 against 56 and 57. Clearer wording 56 and 56 against 55 and 55. All kept, and all small enough to be noise. Totals from different rounds can't be compared.
- **Rule from now on (Mihir):** a change stays only if neither judge scores it below the old board in the same round. A result that limits a claim is never cut for points.
- **After round 13, a few words changed on the board** (panels 7 and 10), mostly to put back a limit one judge noticed was gone (only half of the children with DLD had a match). That wording has not been scored.

## Waiting for Mihir and Johnathan
1. ~~Pass mark for version 2 on new children~~ **Decided by Mihir on Dec 24: 0.78.** Locked in `docs/PLAN_VERSION2_NEW_CHILDREN.md` before any data arrived.
2. ~~Does Johnathan agree to lead with the tool?~~ **Yes.**
3. Push these commits to the public GitHub? It would also show publicly that the 0.78 was set before the data. Nothing from today has been pushed.
4. The board and script text are AI drafts. ISEF does not allow that in the final version, so both need rewriting in your own words.

## Done today before the loop
- Seven agents searched for new languages: nothing open is big enough. Six research teams emailed.
- Minimum number of children with a disorder for a test lowered from 20 to 15, before any data was opened.

## Tests and changes
| # | Idea | Where it came from | Result | Kept? |
|---|---|---|---|---|
| 1 | Four fixes so word surprise flags fewer typical Black children (leave out grammar words, middle word, capped words, local word use) | Claude | None worked. Flagged now 42% and 27% (first US lab, new US); the fixes gave 43% to 44% and 26% to 28%. In the first US lab most of the gap is there before word surprise (37% against 17% of white children with length and variety only) | No |
| 2 | Setup card: say how sure the flag line is for any number of local children | Creativity agent | Held in all three groups. With 60 children, about 20% of typical children get flagged, usually 10% to 32%. With 15, usually 3% to 42% | Yes, as a clear statement of the limits. The math is old, not ours |
| 3 | Story content score that learns the story's usual words from local typical children | Creativity agent | Average score 0.009 lower [-0.021, +0.003] | No |
| 4 | Control: is word surprise just "uses rare words"? | Execution agent | No. Rarity instead of surprise scores 0.847, 0.777, 0.760 against 0.902, 0.837, 0.797 (Canada, first US lab, new US). In the new US group the range just reaches zero | Yes, it answers a question judges will ask |
| 5 | Grammar mistakes judged by what is normal locally | Language agent | US average +0.019 [0.002, 0.035]; needed 0.02. Flags more typical Black children (gap 0.26 to 0.37 in the first US lab) | No |
| 6 | Version 2 on the 290 real recordings (two rules, counted in the tally) | Claude, speech agent | **Both passed.** 0.92 [0.87, 0.96] against 0.84 without word surprise. But the machine mishears children with DLD twice as often, and that alone scores 0.90. With surprise counted only on words heard right: 0.90, still 0.06 better | Yes, always with the catch |
| 7 | Control: same words in shuffled order | Computing and execution agents | Scores drop 0.07 to 0.13, and the whole gain disappears. The model really uses word order | Yes |
| 8 | The model reads local typical stories before scoring a child | Fairness agent | No change at all (0.000) | No |
| 9 | Do the two halves of a child's stories give the same answer? | Execution agent | Same answer for 86% (Canada), 77% and 73% (US groups). Steady in Canada only | Yes, as a limit |
| 10 | Can dialect grammar alone cause false flags? Typical children's stories rewritten with four dialect forms | Fairness agent | It can cause some, but these forms explain little of the gap. Flags rose 5 points in the first US lab and 12 in Canada when used at every chance, 1 and 4 points at 1 chance in 4. The real gap in that US lab is 25 points | Yes, it is the first real answer to "why" |
| 11 | Are words experts marked as mistakes more surprising? | Execution and speech agents | Yes: 96% of the time in Canada, 71% in the first US lab. But leaving those words out does not change the score | Yes, in the script. It must be said with its second half |
| 12 | Round 3: when a child is flagged, list their 5 most surprising words so a specialist knows where to look | Claude | **Failed its rule** (10 points better than the child's 5 rarest words in both labs). List holds a marked mistake: Canada 66% against 38% for rarest words, first US lab 42% against 46% | No. The language model is not needed for this in the US lab |
| 13 | Round 4: stop listening when sure, first try | Claude | **Failed.** It stopped too soon and caught 6 points fewer in Canada | No |
| 14 | Round 4: let two groups pick the best of 63 mixes, score it on the third | Claude | **Failed its rule.** The same mix was picked all three times, but without plain word surprise in it | No |
| 15 | Round 4: is the fairness gap wrong sorting or a wrong line? | Claude | No steady answer across the two US groups | No |
| 16 | Round 5: stop when sure, setting picked on Canada only | Claude | **Met its rule in both US groups.** 49% and 34% fewer words, same answer as the whole story 99% of the time, against 91% for one fixed length | Yes, as practice |
| 17 | Round 5: use the mix from round 4 | Claude | Scores 0.025 higher than version 2, but flags about 5 more in 100 typical Black children | No |
| 18 | Round 5: a fairer mix, chosen honestly | Claude | **Failed.** The gap did not shrink | No |
| 19 | Round 6: stop when sure on the 290 recordings, one run | Claude | **Met its rule.** 4.2 minutes instead of 8.6, same answer 99%, caught 88% instead of 90% | Yes, as practice |
| 20 | Round 7: when it is sure, does a second story agree? | Claude | **Failed.** 87% and 82% in the US groups, needed 90% | No, but it is in the script |
| 21 | Round 7: is the recordings score only mishearing? | Claude | My matching was broken (it ignored age), so its 0.88 is not used | No |
| 22 | Round 8: the same check, repaired | Claude | 0.80 [0.65, 0.93] among children misheard equally often for their age. The rule was not met, because the gain could be zero | Yes, it limits our claim, so it is on the board |
| 23 | Round 7: does stopping early make the fairness gap worse? | Claude | No clear change: about 2 points smaller in one US group, 1 point bigger in the other | Yes, in the script |
| 24 | Version 2 as a demo on the laptop, tried on made-up stories full of mistakes like "runned" | Outside feedback, Claude | It works, but gives no flag on a long story with about 13 mistakes. It scores each wrong word high, and long, varied sentences outweigh them | Demo yes. The claim that version 2 fixes this: no |
| 25 | On the recordings, does version 2 beat sentence length alone? (checked afterwards) | Claude | Yes, by 0.05 [0.02, 0.08]: 0.92 against 0.88. Smaller than the 0.08 over length and variety that we had shown | Yes, it limits our claim, so it is on the board |
| 26 | At the same language test score, does version 2 still read Black children as weaker? (new US group) | Fairness agent | **Not settled.** 0.50 spreads before allowing for the score, 0.19 [-0.02, 0.40] after. A real leftover bias can't be ruled out | No |
| 27 | Does the way "typical" was defined cause the gap? | Fairness agent | **Failed its rule.** The gap grew 3.7 points [-2.6, 9.7], needed 4 | No |
| 28 | Cleaner board: one question, one main chart, weak spots in one panel | Structure agent, judge rounds 16 and 17 | **Ahead with all four judges:** +2, +1, then +2, +3 | Yes, now Canva page 7 |
| 29 | With a flag line that lets 3 in 10 typical children cross, how many more are caught? (after a speech-language pathologist's advice) | Claude | 84% instead of 72% (first US group), 73% instead of 70% (second), 89% instead of 85% (Canada). Also flags more typical Black children | Yes, as a choice, panel 7 |
| 30 | On recordings, does version 2 still work when typical children are misheard as much? (hiss added) | Fresh-ideas agent | **Leans on mishearing.** 0.78 [0.70, 0.85], and no lead over length and variety (-0.04 [-0.10, 0.02]). The hiss was too strong: typical children misheard 48%, DLD 39% | No, as Mihir decided before the run. Panel 5's wording was made more careful |
| 31 | Board wording fixed after judge round 18 | Judges, round 19 | **Ahead with both judges:** 59 against 58, 56.5 against 55. A few words changed after that are not judged | Yes, Canva page 7 |
| 32 | Our board (Canva page 7) against Johnathan's (page 5) | Mihir, judge round 20 | **Ours ahead with both judges:** 56 against 49, 58 against 52, mostly on creativity | Page 7 stays our board. His version is on its own branch, `johnathan-version` |
| 33 | Typed score, bilingual warning and acknowledgment label added to the board | Mihir, judge round 21 | **Almost no difference:** 55 to 56, 56 to 56.5. Judges were not fully blind. A few words changed after that are not judged | Yes, Canva page 7 |

## What the research changed about our claims
- **Do not say we were first to use a language model for this.** Gabani and others used word predictability on children's stories in 2009 ([paper](https://aclanthology.org/N09-1006/)). What we did not find anywhere: a ready-made model, set up with typical children only, tested across places. Say "we found no earlier one".
- **The fairness gap may come partly from the language model.** A 2021 report says such models find tweets in African American English harder to predict at every model size ([paper](https://arxiv.org/pdf/2112.11446), read only as a summary). A bigger model may not fix it.
- **Simply forgiving dialect forms can hide real signs.** In 81 bilingual children, those with DLD dropped "is" and "-s" more often than typical children did ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9132057)).
- **Afrikaans and isiXhosa:** "needs intervention" means the lowest two levels of a teacher's rating of that same story ([paper](https://arxiv.org/html/2507.13205v2)). It is not a diagnosis.
