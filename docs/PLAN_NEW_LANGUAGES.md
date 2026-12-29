# Plan: does the story screen work in a new language?

**Written by Claude (AI) on 2026-12-24, before any new-language file was downloaded or opened.** Asked for by Mihir. This is a technical plan for the code, not the students' research plan. It is committed on this laptop first; it was not pushed online first, so say that if asked.

## The question
Set up with typical children who speak a language, does version 2 sort children with and without a language disorder in that language?

## What counts as a real test
A dataset gets a one-time test with a pass mark only if all of these are true:
1. The language is not English, and no child in it was ever scored by this project. **No second try on Russian or on the Dutch Zwitserlood children.**
2. It has typed stories or connected speech (or recordings we can type automatically), each child's age, and a label for each child.
3. At least 40 typical children and 15 with a disorder (20 until the change below) have enough speech (50 words or more), with overlapping ages.
4. The label is not tied to who typed the file, where it was recorded or which task was used. If it is, it is a description only.

**Change on 2026-12-24, asked for by Mihir, before any story from a set that could be tested was opened:** the minimum with a disorder went from 20 to 15. We already knew the Portuguese set has 17, so say that if asked. A simulation showed the cost is small. With 100 typical children, a tool whose true score is 0.80 passes 84% of the time with 20 children, 81% with 15 and 71% with 10. A weak tool (true score 0.65) passes by luck 6%, 9% and 12% of the time. So 15 is nearly as good as 20, and 10 is clearly worse. The pass mark did not move, and the minimum will not change again.

Smaller sets, down to 10 with a disorder, are a **look**: reported with their range, no pass mark, not in the tally, never called a success.

## The screen (nothing is adjusted after seeing results)
- Three measures per child: words per sentence, word variety (average over runs of 50 words), and word surprise (Qwen2.5-1.5B, run on this laptop).
- Sentences are the ones the typist marked, cut at 30 words. Repeats, fillers and unclear words are removed the same way for everyone. In languages written without spaces, the typist's word breaks are used; if there are none, one word splitter is chosen before any score is seen and named here.
- Each measure is compared with what typical children of the same age do (a straight line by age). Shorter, less varied and more surprising all count toward a flag. The three are averaged with equal weight. No diagnosed child is used to build it.
- **90 or more typical children:** 60 random ones set it up, the rest are tested, repeated 500 times and averaged. **Fewer than 90:** each typical child is scored against all the other typical children, and children with a disorder against all typical children.
- The flag line is where 1 in 5 of the setup children fall.

## The rule
- **Pass:** sorting score (AUC) of **0.75 or higher**, the same mark Dutch and Russian had to meet, and the lower end of its 95% range above 0.60.
- One run per dataset. Children are redrawn 2,000 times for the range.
- If several datasets qualify, every one is run and every one is reported. We don't pick the best.
- Always reported beside it, with no pass mark: sentence length alone, length and variety without word surprise, children caught, typical children flagged, and age alone (which should be near 0.50).

## Before the run
Allowed: counting children, ages, files and words, and checking how the files were typed. Not allowed: comparing any measure between the two groups. Anything that has to change because of how files are typed is written below, before the run.

## After the run
Pass or fail, it goes in `PROJECT_HANDOFF.md` and `docs/EVERY_TEST.md` and counts in the tally. A pass may be claimed for that language, those ages and that task only.

## Datasets (filled in before each run)
**Waiting: Dutch VALID collection (archive down on 2026-12-24, nothing opened).** Kentalis: 63 with SLI and 24 typical in one source, 65 and 30 in another, ages 5 to 12, frog story. Amsterdam (Parigger 2012): 19 and 22, ages 7 to 8, frog story.
- Neither has 40 typical children alone. Joined, they might (46 to 52), but only if both told the same story and overlap in age. That has to be decided here before any file is opened for scoring.
- **Not fully unseen:** a search agent read the Amsterdam thesis for its methods and its text included published group results, sentence length among them. No file was opened. This must be said beside any result.
- **Label problem:** the Amsterdam SLI children were chosen partly for grammar problems, so sentence length is partly built into the label.
- Zwitserlood children stay out of it.
