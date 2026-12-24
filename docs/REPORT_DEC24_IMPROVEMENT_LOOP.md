# What was tried and changed on December 24, 2026 (while Mihir was away)

> Written by Claude (AI). Practice results use children we have already used, so none of them is proof. Newest status first.

**Status: finished. Seven research agents, three rounds of tests, four rounds of judging. The loop stopped because the weekly limit was close (about 89% used).**

## Short version
- **Biggest gain:** version 2 (with word surprise) passed both rules we set before running it on the 290 recordings: 0.92 against 0.84 without word surprise. The catch: the computer mishears children with DLD more often, and that alone scores 0.90.
- **Biggest problem, still open:** version 2 wrongly flags 42% of typical Black children in the first US lab, against 17% of white children. Five fixes failed. Four forms of dialect grammar explain at most about 5 of those 25 points.
- **Judges (AI, project only, out of 75):** morning board against the one before it, 58 and 59 against 56 and 56. Board with round 2 against the morning board, 57 and 57 against 56 and 55. The second gain (+1 and +2) is small enough to be noise. The same morning board got 58 and 59 in one round and 56 and 55 in the next, so read only the difference inside a round.
- **Two more board rounds, same judges' wording.** Shorter and larger text: 56 and 55.5 against 55.5 and 55.5. Then the cut facts put back in the empty space: 55.5 and 58 against 54.5 and 57. Both were kept because neither judge scored either change lower. Each gain is 1 point or less, so it could be noise.
- **Rule from now on (Mihir):** a change stays only if neither judge scores it below the old board in the same round. A result that limits a claim is never cut for points.
- **After the last round, two sentences were reworded on the board** (panels 5 and 9). That last wording has not been scored.

## Waiting for Mihir and Johnathan
1. Lock version 2 with a pass mark (0.80 suggested) and a fairness limit before any new data arrives?
2. Push these commits to the public GitHub? Nothing from today has been pushed.
3. Does Johnathan agree to lead with the tool?
4. Was the email to the Australian lab sent? The board and script say it was, but it is not in the connected Gmail.
5. The board and script text are AI drafts. ISEF does not allow that in the final version, so both need rewriting in your own words.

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

## What the research changed about our claims
- **Do not say we were first to use a language model for this.** Gabani and others used word predictability on children's stories in 2009 ([paper](https://aclanthology.org/N09-1006/)). What we did not find anywhere: a ready-made model, set up with typical children only, tested across places. Say "we found no earlier one".
- **The fairness gap may come partly from the language model.** A 2021 report says such models find tweets in African American English harder to predict at every model size ([paper](https://arxiv.org/pdf/2112.11446), read only as a summary). A bigger model may not fix it.
- **Simply forgiving dialect forms can hide real signs.** In 81 bilingual children, those with DLD dropped "is" and "-s" more often than typical children did ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9132057)).
- **Afrikaans and isiXhosa:** "needs intervention" means the lowest two levels of a teacher's rating of that same story ([paper](https://arxiv.org/html/2507.13205v2)). It is not a diagnosis.
