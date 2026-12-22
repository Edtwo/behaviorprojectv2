# Technical analysis plan: the self-setup story screen, one locked test in Russian

> **Result (added after the run, Dec 22): FAILED.** AUC 0.602 [0.47, 0.73] against 0.75. See ISS-45 in PROJECT_HANDOFF.md. Nothing below this line was changed after the lock.

**Written by AI (Claude) and committed before any result below was computed.** This is the technical specification for `src/ext_story_screen.py`. It is not the students' research plan, which they wrote separately. The first commit of this file comes before Stage A; the version choice is committed before the Russian run.

**What to expect:** the plan is unlikely to show that the tool sorts children better than the present English screen. It can show a screen that needs no diagnosed children to build, tested once in a language it was not designed on. The main test ignores the cutoff.

## 0. Settled decisions
1. The project is the tool. Self-setup is a feature.
2. One primary test: AUC in Russian children aged 7-8, both groups typed by the same typist pair. Pass mark is .75, the mark Dutch missed.
3. The word list ships only if it helps on already-seen data.
4. No %mor or %gra measures. Russian has none and the browser cannot compute them.
5. Bilingual fairness is description only, with no verdict.
6. The recordings test (S3) is required. It is the only link between the new tool and speech.
7. Honest scope: **typed stories in Russian, spoken stories in English.**

## 1. The question
Can a free story screen that learns only from about 60 typical children tell apart Russian children with and without language disorder?

**Wording limits**

| Do not say | Say |
|---|---|
| "Nothing borrowed from English" | "No English scores, norms or trained weights. The recipe was designed on English and Dutch." |
| "No diagnoses needed" | "No diagnosed children needed to build it. The 60 must have no known language problem." |
| "Story checklist", "story content" | "Common words: words most local children say in this story" |
| "First in Russian", "untouched" | "Never scored by this project. Published results exist." |

**What may be new:** setup from typical children only, fully automatic, one recipe for every language, a same-typist comparison, and a rule fixed in advance.

**Not new, credit it:** local norms and cutoffs, machine detection of DLD (Russian included), and common-word lists.

## 2. Data (counts from the current loaders)

| Role | Data | Children |
|---|---|---|
| Seen | ENNI, 48-119 months | 285 typical / 75 impaired transcripts, 345 IDs |
| Seen | Gillam, 60-119 months | 390 / 149. Too little speech: 6 and 6 |
| Seen, failed .75 | Zwitserlood visit 1 | Setup only: 34 typical in the 4-6 cohort. Setup and test: 60 typical. Test: 60 DLD |
| Rehearsal | Mono-Dutch, typical | 162, of which 147 scorable |
| Russian setup pool | Typical, not typed by the shared pair, 48-119 months | 96, of which 93 scorable |
| **PRIMARY** | Shared typist pair, 84-107 months, first visit | **40 typical / 39 SLI**, 77 of 79 scorable, all with both stories |
| Description | All Russian, ages 4-8 | 127 / 103 |
| Description | Bilingual, 48-107 months | 120, of which 114 scorable. 29 are aged 7-8, scorable and typed by the shared pair |

**Fixed rules**
- **Shared pair:** the most common `@Transcriber` value in the SLI folder, lowercased with its words sorted. A child counts if any first-visit file has it. Never print names.
- **First visit:** lowest age-year in the file name. **Age:** from `@ID`. No age means excluded.
- **BiSLI story:** `cat` or `fox` from the file name. The six `@G` pictures are joined into one story.
- **Other stories:** ENNI uses the first two characters of `@G`. Gillam uses the three named stories. Dutch visit 1 is one unit.
- Child lines before the first `@G` are dropped, because an app starts at picture 1.
- A story needs 30 or more child words. A child with none gets "too little speech", and that count is printed by group.

**Pool typists are tied to age**

| Typist line | Age 4 | 5 | 6 | 8-9 |
|---|---|---|---|---|
| A | 25 | 23 | 0 | 0 |
| B (shares one name with the shared pair) | 0 | 2 | 26 | 0 |
| C | 0 | 0 | 0 | 20 |

So say "a different typist line, sharing one person for 28 of 96 children", not "typed by other people".

## 3. The tool
`src/story_screen.py` already contains the draft's five edits. Keep the rules as they are:
- **W:** words per child line.
- **V:** average share of different words in every run of 30.
- **C:** how many of 20 common words were said. Key = first 4 letters, words of 4+ letters, the 20 keys most setup children used, ties by alphabet.
- z = distance from the setup children's age line, divided by their spread. Average over stories, then over counts. Low = concern.
- Flag line = 20th percentile of setup children scored by a setup that left them out, built on the same set of stories the child told (already coded).

**Versions**
- **T2** = W + V
- **T3** = W + V + C
- **TW** = W + V + total words (the talkativeness control)
- **P** = the present screen: `op.lr()` on words per sentence, MATTR-50 and age, trained on ENNI 48-119 months, stories pooled

**Setup draw of 60 scorable typical children**
- ENNI: 10 per age year. Gillam: 12 per year. Dutch: 20 per cohort.
- Russian: 15 each from ages 4, 5, 6 and 8-9.
- No test child shares an ID with a setup child.


All random draws use `np.random.default_rng(2026)`.

## 4. Stage A: choose the version (development, not evidence)
Run 200 setup draws in each of ENNI, Gillam and Dutch. Score everyone else, with the same children for every version. Average the AUC.

**T3 goes to Russia only if all three hold:**
- mean AUC over the three sets is at least .02 above T2
- it is not more than .01 below T2 in any set
- mean AUC is at least .01 above TW

Otherwise T2 goes. No other version may be tried.

**Which screen English uses.** The new tool replaces P only if both hold:
- its mean AUC over ENNI and Gillam is no more than .02 below P
- in S3 it is no more than .03 below P

Otherwise English keeps P, and the new tool is used only on the setup page.

**Print for T2, T3, TW and P**
- AUC per set.
- Share caught with every screen set to flag the lowest 20% of typical test children. At equal false alarms, the net benefit gain is simply .07 x the extra share caught.
- Too-little-speech counts by group. The Dutch row has only 20 typical test children per draw, so call it noisy.

**Three descriptions, no claims**
- **Flag line check:** share of held-out typical children flagged at the tool's own line (target 20%), with the 5-95% range over draws.
- **Realistic setup, ENNI:** 56 typical plus 4 impaired children hidden in the 60. How far do AUC and share caught move?
- **Black-white panel, Gillam:** 40 Black vs 273 white scorable typical children. Flag the lowest 20% of all typical test children for both P and the tool, with child-bootstrap intervals. Say the data can show unfairness but are too few to prove fairness.

Save `results/story_screen_stage_a.csv` and `results/story_screen_choice.json`, then commit both.

## 5. Stage B: the locked Russian run, once

**PRIMARY.** AUC of the chosen tool in the clean group, averaged over 1,000 setup draws from the pool.
- **Interval:** 2,000 bootstraps. Each resamples test children within group and draws a setup of 15 per age group **with replacement**. That equals resampling the pool first, then drawing.
- **PASS: .75 or more. FAIL: below .75.** Nothing else can change this.
- If the 95% interval contains .75, add "not settled by a sample this small". This will happen unless AUC is roughly .86 or higher, or .64 or lower. Design the board around the interval.

**S1. Better than the present screen?** Tool vs P, same children, same bootstraps.
- Say "better" only if the primary passes, the 95% interval of the AUC difference is above 0, AND the tool catches more with both set to the lowest 20% of typical children.
- Otherwise say "no clear gain over the English screen with its cutoff reset".
- If T2 was chosen, add that it reads nearly the same information as P, so a tie was expected.

**S3. Does it work from speech?** (Student's Mac, already-seen children, planned reanalysis.)
- Use the 290 ISS-41 test recordings, fully automatic version D, cached words and locked settings. No new transcription.
- A story starts at the time of the first timed line after its `@G`. Drop words before the first `@G`.
- 200 draws of 60 typical test children (10 per age year), set up from their own machine transcripts. Repeat the same draws with version A, the human transcripts.
- **WORKS** if AUC is .75 or more and at most .07 below version A.
- Print P's ISS-41 "as is" score on the same children beside it (all 290: .881). Say "worse than the present screen" if the tool is more than .03 below P.
- This used the small.en recognizer and the demo uses base.en, so it is not a test of the demo itself.

**Fixed descriptions, no claims**
1. All ages 4-8, labelled "typist and diagnosis are mixed here". Pool children are scored only in draws that left them out.
2. Clean-group AUC of W, V, C, total words, age and sex, each alone.
3. T3 minus T2 in the clean group, whichever was chosen.
4. AUC counting only pairs of children of the same age-year.
5. **Same-typist setup** (`ss.setup` and `ss.score` themselves). 200 splits of the clean typical children: hold out 5 per age-year, set up on the rest (about 30).
   - Report AUC, share of SLI caught, and share of the 29 same-typist bilingual children flagged.
   - Intervals resample children on their average result, so they leave out setup error. Also print the 5-95% range over splits.
   - The held-out typical share lands near 20-22% by design. Never present it as a finding.
6. Three robustness runs of the primary: the unscorable children ranked as most concerning; lines before picture 1 kept; marked repeats kept.

**Pre-set reading rule:** if the primary passes but the same-typist AUC in 5 is below .70, add "the result depended on who typed the setup stories".

**Multiple testing:** one primary with no other route to a pass. S1 is tested only after a pass. S3 is an engineering check.

**Power (invented scores only)**

| True AUC | Chance of passing | Caught at 20% false alarms |
|---|---|---|
| .70 | 20% | 46% |
| .72 (like Dutch) | 31% | 49% |
| .75 | 52% | 54% |
| .80 | 85% | 64% |
| .85 | 98% | 73% |

- S1 detects .72 to .80 about 34-67% of the time, and .72 to .76 only 12-23%.
- Beside any pass, print: "a screen with a true AUC of .70 would still pass 1 time in 5".
- Planner's guess, not a calculation: about 40% chance of a pass.

## 6. Why Russian might or might not work (write before the run)
- **Might:** the local chart absorbs the fact that Russian counts words differently (no "a/the", often no "is", grammar packed into endings). V and C ignore where a typist ends a line.
- **Might not:**
  - Typical Russian errors are wrong endings, which word counts cannot see.
  - The 4-letter rule drops 3-letter nouns (кот, мяч) and splits short nouns by case (лиса, лису).
  - Verb prefixes split one action into several keys. Fillers such as потом stay on the list.
  - Stories are short.
  - According to PubMed, Rakhlin et al. 2026 found that most story word and sentence measures did not reliably separate rural Russian children at high and average risk of DLD ([DOI](https://doi.org/10.1044/2026_AJSLP-25-00442)).

## 7. What each outcome means

| Result | Honest reading |
|---|---|
| Pass | Set up from 60 typical children, the tool sorted Russian 7-8 year olds. One language, typed stories, research diagnoses, special vs ordinary schools. Not "any language". |
| Pass, total words alone does as well | The same, but it may mostly measure how much a child tells. |
| Fail | With Dutch, that is two languages missed. The counts, the setup or the sample may be to blame. This test cannot say which. |
| Clean group fails, all ages pass | Still a fail. The larger number may reflect who typed. |
| S1 tie | The new tool did not sort better. Its gain is that it needs no diagnosed children to build. |

**What the web page does**
- **After a pass:** a flag may be shown for typed Russian stories at ages 7-8, from a setup typed the same way.
- **After a fail, and for every other language:** the growth chart shows where the child falls, with no flag. `web/setup.js` already does this.
- No second try on Russian.

Always print beside the result: at 7 in 100 children affected and an AUC near .75, only about 1 flagged child in 6 has the disorder.

## 8. Bug tests, all before the lock
1. `tests/test_story_screen.py` and `tests/test_web_place.js` pass. Both pass today.
2. The loaders reproduce section 2.
3. **Dutch .724 again.** Use the ISS-44 recipe: every row of `s3.load_enni()`, warm-up lines kept, test cohorts 678 and 8910. Assert .724 within .005. Print P with the new reader beside it.
4. Fast and slow code give equal scores.
5. **Scrambled labels:** draw the setup first, then label 40 of the remaining children at random, 200 times. Mean AUC must be .47 to .53, on Mono-Dutch and on typical ENNI children cut to two stories (A1, B1).
6. **Planted problem:** delete 40% of the labelled children's words. AUC must exceed .65 in both sets.
7. **Planted typist:** split every setup child's sentences in half. Repeat 5 and 6. Scrambled must stay .47 to .53 and planted must stay above .65.
8. No child is in both setup and test. No raw line or name is printed.
9. `--unseal-russian` stops unless the choice file is committed and `src/` is clean. It writes a "started" file with commit ID and time before scoring, and stops if that file or the results file exists. Any crash and restart is logged. Never run it as a trial.

Passed on Dec 22 in the committed code (`--check`): scrambled .498 to .507; planted .71 to .86, and .76 to .94 with split setups. `--rehearse` ran the whole Russian script on typical Dutch children with made-up labels.

**What test 7 taught us, and the plan must say it:** a different typing habit in the setup group cannot invent a gap between two equal groups. It can change how much each count weighs, so it moved a real gap by .04 to .10 in this deliberately harsh rehearsal. That is why description 5 and the pre-set reading rule exist.

## 9. Prior work and disclosures

**Not read in full when this plan was locked.** The planning sessions could not open these sites and saw search extracts only. Nothing in them can change the test above. The students read them and credit them.
- **[Aharodnik dissertation, CUNY, June 2026](https://academicworks.cuny.edu/gc_etds/6785).** Machine learning on stories by Russian 4-9 year olds, typical vs DLD, plus Russian-Dutch bilinguals. Its abstract reports support for both hypotheses. It is very likely this corpus, but that is an inference. Check its AUC, its features, and whether it noticed the typist problem.
- **[BiSLI corpus page](https://childes.talkbank.org/access/Biling/BiSLI.html).** The extract says SLI children came from special schools and daycares in the Kemerovo region, and typical children from ordinary schools in St. Petersburg, Kemerovo and Sochi. Check the city of the 40 typical children, and whether children told or retold the stories.
- **[Tribushinina 2015](https://childes.talkbank.org/access/Biling/0docs/Tribushinina2015a.pdf) and [2017](https://www.cambridge.org/core/journals/bilingualism-language-and-cognition/article/abs/connective-use-in-the-narratives-of-bilingual-children-and-monolingual-children-with-sli/6D03AF82FBE5DE0ED9B3A84043650417).** Probably overlap the 7-year-olds. If they report length or sentence length by group, write "known before the run".

**Credit for the common-word list:** according to PubMed, Shivabasappa, Peña and Bedore 2018 took the 30 most frequent words from typical children's stories. Children with language impairment said fewer of them, even after controlling for total words ([DOI](https://doi.org/10.1080/17549507.2017.1374462)).

**Disclose in the plan**
- ENNI, Gillam and Conti4 were analysed many times. Dutch visit 1 failed (.724, and .691 retrained).
- Stage A and S3 are reanalysis.
- **Russian looks so far:**
  - files, ages, sex, visits and typists by group; lines per child by group
  - one scout's slip: total lines, letters and error marks by group (lengths looked about equal, error marks more frequent in the SLI folder)
  - pooled word counts and hesitation counts
  - transcription marks and lines before picture 1, by typist
  - one reviewer slip: mean lines per picture by typist, pooled over diagnosis (about 2)
  - clean-group sex (21 of 40 vs 27 of 39 boys) and mean age (94.7 vs 95.3 months)
- **Planning looks (Dec 22):** coverage and typist counts, bilingual counts, and the published statements above.
- The typical-only English and Dutch word lists chose the 20-word, 4-letter rule.
- The question came after the cutoff failures and the Dutch failure. The clean-group rule came after seeing who typed what, before any score.
- AI wrote the code. Keep the prompt log.

## 10. Limits that cannot be fixed
- Special school vs ordinary school is still tied to diagnosis.
- The typists probably knew the diagnosis and cleaned the speech, and "shared typists" is a pair whose split of the work is unknown.
- The clean group is small, and the setup pool has no 7-year-olds.
- Poverty and dialect cannot be tested. Next work only.

## 11. Details fixed in the code
- Description 5: the AUC reported, and used by the reading rule, is the mean over the 200 splits. Its interval resamples children on their average held-out score.
- In description 6, unscorable children in both groups are ranked as most concerning.
- S3 runs later on the computer that holds the recordings. It cannot change the Russian verdict.
- The run needs a committed and pushed plan, code and choice file, and writes `results/story_screen_russian_started.json` first.
