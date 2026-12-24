# Technical analysis plan: two locked tests on US children this project has never scored

**Written by AI (Claude) and committed before any result below was computed.** It is the technical specification for `src/ext_fresh_us.py`. It is not the students' research plan.

**What was looked at before this plan:** column names, group sizes, file links and transcript layout. No detector measure was compared between groups.

## Data
LDbase, ALPS project (Spencer, Enayati, Yang, Vucetic, Tolentino, Foster), licence ODC-By: `training.csv`, `test.csv`, `AJSLP-22-00365 Data Analysis File.sav`. Story samples (retell and own story) from US children in grades K to 3. The files hold birthdates, so they stay on one computer in `data/ldbase/` (ignored by git). Only totals are printed.

## Who counts
- English at home and as the most comfortable language, 60 to 119 months, 50 or more clean words of story text, sentence length available.
- **Language problem:** standardized oral language score (Woodcock-Johnson IV) of 85 or lower AND special education plan or parent concern about language.
- **Typical:** score above 85 AND no plan AND no concern.
- Everyone else is left out of the two tests and shown in the descriptions.
- **This is not a clinic diagnosis of DLD.** The plan can be for any disability. Say "low language score plus a plan or a parent concern".
- Leaving out the middle group makes the task easier than real screening. Say so next to any result.

**Sizes from `--check`:** 403 children in the two tests, 50 with a language problem and 353 typical. 567 English-speaking children in the descriptions.
**Linking:** `test.csv` lists each child's ID and story code. Stories in `training.csv` join a child only through a code already listed there (1,392 of 1,398 agree on birthdate and test score). Codes that do not appear there are left out, never guessed.

## The two parts of the detector
- **Core:** words per sentence, word variety (MATTR-50), age. Sentence length uses the data owners' own sentence splits, all story samples of a child pooled.
- **Grammar part:** 8 word-type rates (helper verbs, two kinds of joining words, determiners, pronouns, prepositions, adjectives, adverbs) and the share of verbs that carry tense, all read from a word list learned from the Canadian and older US transcripts. The list knows word types only, never diagnoses.
- Same simple model everywhere (logistic regression, balanced, C=1, no tuning).
- **Borrowed** = trained on the Canadian children (ENNI) only, then frozen. **Local** = trained on these US children, scored on children left out (5 parts, 10 repeats).

## Locked tests (each has one verdict, one run)
1. **Does the core work on new children?** Borrowed core, AUC. **Pass: 0.75 or higher.** Same mark as the earlier tests.
2. **Does the core travel while grammar must be learned locally?** Extra loss = (local minus borrowed, core plus grammar) minus (local minus borrowed, core only). **Pass: above 0 with a 95% interval that leaves out 0** (children resampled 2,000 times).

Seen in children already used: extra loss 0.06 (USA) and 0.10 (Canada) with this word list, 0.23 in Dutch with grammar tags.

## Descriptions, no verdict
All AUCs with ranges; three other ways to define the groups; catch and flag rates with the Canadian line and after resetting it on 60 local typical children; the same with a screen set up only from those 60; typical children flagged by ethnic group.

## What to expect
Test 1 may well fail. The data owners compared 50 and 50 of these children (doi 10.3390/children10111815) and found no reliable difference in different words or sentence complexity. The stories are also short.

Test 2 is small. In a rehearsal with shuffled labels its interval was about 0.10 wide on each side, about the size of the effect we look for, so it can fail even if the idea is right. A fail then means "not shown", not "shown to be false".

## Rules
Both results are logged whatever they are and added to the test tally. No second try, no new mark, no new group definition after the run.
