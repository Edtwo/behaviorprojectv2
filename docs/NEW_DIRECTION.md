# New main question: fact sheet (2026-12-16, updated 2026-12-21)

**What this is:** checked facts and where they come from. **What this is not:** board text.
ISEF's 2027 rules say AI may not write the research plan, abstract, poster or conclusions, not even as a first
draft. Both of you write those from a blank page, then use this to check your numbers. (Organised by Claude:
log it on Form 2A with the rest.)

## Update 2026-12-22: the project is now the tool
The question is now whether a story screen can be set up from about 60 typical children, and where that stops working. The
sections below are about the **first screen** (trained on diagnosed children) and still hold for it.

| Place | Set up from 60 typical | Trained on diagnosed | At its own flag line |
|---|---|---|---|
| Canada (English), three stories, as the tool asks | AUC 0.84 [0.78, 0.89] | 0.83 | catches 75% [64, 84], flags 21% of typical |
| Canada, all six stories (older figures) | 0.86 [0.81, 0.91] | 0.86 | catches 80% [69, 90], flags 23% |
| USA (English) | 0.79 [0.75, 0.84] | 0.83; the gap is clear, -0.03 [-0.07, -0.00] | catches 65% [55, 77], flags 23% |
| Netherlands (Dutch) | 0.71 [0.55, 0.86] | 0.72 | catches 55%, flags 26% (too few children to trust) |
| Russian, locked test | 0.60 [0.47, 0.73], needed 0.75: **failed** | 0.61 | no flag given |

- Wrongly flagged at the tool's own line (USA): typical Black children 34% [21, 48], n = 40; white 19% [15, 23], n = 273.
- Wrongly flagged in the Russian data: bilingual 53% [35, 71], n = 29; Russian only 21% [10, 32], n = 40. Planned as a description, not a finding: the 21% is about 20% by design, and it ran from 0% to 50% depending on who was in the setup group.
- Setup size: with 60 children and three stories, 9 in 10 groups flag between 11% and 32% (Canada) or 14% and 36% (USA) of typical children. More children barely narrows it.
- The Canada, USA and Dutch children had been analysed before, and these intervals were worked out after the Russian run.
  They describe; only the Russian test was a locked test. Sources: `results/story_screen_setup.csv`, ISS-45.
- Follow-up checks, also after the Russian run (`results/story_screen_followup.csv`, fig35, fig36):
  - Of 100 American children: 5 with DLD flagged, 2 missed, 21 typical flagged. About 1 in 5 flags is a child with DLD.
  - Caught with 1, 2, 3 stories: Canada 62%, 68%, 75%; USA 59%, 63%, 63%. About 20% of typical children flagged each time.
  - Sentence length alone: 0.82 Canada, 0.81 USA. Word variety did not clearly add to it.
  - Set up with 30 Black instead of 30 white children: typical Black children flagged 24% instead of 39% (n = 40), those with
    DLD found 51% instead of 67% (n = 26).
- **Read before the fair:** the June 2026 CUNY thesis (K. Aharodnik) that used machine learning on stories by Russian and Russian-Dutch children and the BiSLI corpus page.
  Our own notes once described its bilingual group two ways, so open it and check. Do not say "first in Russian".

## The question, as an idea to put in your own words
What happens to a language screen when it leaves the lab it was built in? What keeps working, what breaks, and what
does it take to fix it?

Be straight about the order: you found these results first and picked this question afterwards. Don't call them
predictions.

## The facts, one "move" at a time

| The screen moves to... | What held | What broke | What helped | Source |
|---|---|---|---|---|
| Children it never saw, same lab (ENNI) | AUC 0.86 [0.81-0.91]; catches 91% (68 of 75), clears 64% | | | `ext_operating_point.py` |
| A new lab in the USA (Gillam, 664 children) | AUC 0.80 [0.77-0.84] | Original cutoff catches 58% (17% false alarms) | Resetting the cutoff with local typical children: about 80% caught, but 36% false alarms | `ext_operating_point.py`, `poster_figures_moves.py` |
| UK teenagers (118, outside the trained ages) | AUC 0.70 [0.57-0.82] | Original cutoff catches 16% | Reset: 63% | `ext_operating_point.py` |
| A new language (Dutch, 120 children aged about 6-8, words-only screen) | Some sorting: AUC 0.72 [0.63-0.81] | Below the 0.75 pass mark we set before the run | Retraining on Dutch children did not help (0.69) | `ext_dutch_transfer.py` (ISS-44) |
| A different story, same children, same lab (Gillam, 436 typical) | | Typical children flagged: 59%, 69% or 75% depending on the story | Nothing tested yet | `ext_why_cutoff.py` (ISS-42) |
| Different groups of children (Gillam) | | After the reset, 51% of typical Black children are wrongly flagged vs 33% of white children. At the original cutoff: 31% vs 14% | Dropping vocabulary: gap -8 points [-19, +4]. **Not clear, so say it did not fix it** | `ext_fair_measures.py` (ISS-38) |
| Text with no sentence breaks | Better than nothing (0.80 vs 0.66) | AUC 0.86 to 0.80 at home, 0.81 to 0.75 at Gillam | Nothing yet | `ext_auto_sentences.py` (ISS-39) |
| Real recordings, nobody helping (ENNI, 290 recordings, 54 impaired) | AUC 0.88 [0.83-0.93] vs 0.82 [0.76-0.88] typed. Same cutoff: 96% vs 91% caught, 50% vs 47% false alarms (no clear change) | Word errors are worse for impaired children (39% vs 22%) | Nothing needed | `ext_enni_audio.py`, `ext_enni_audio_checks.py` (ISS-41) |
| A new lab AND real recordings (built at Gillam, used on ENNI) | AUC 0.88 [0.83-0.93] | Gillam's cutoff flags 82% of typical children | Cutoff from 60 local typical children: 84% caught, 23% false alarms | `ext_enni_audio_checks.py` (ISS-41) |

**The short version:** sorting children travels well. The cutoff does not travel between labs, but it did survive the
move from typed transcripts to recordings. The cutoff itself is a fixed number; what changes is how many typical
children it flags. Inside one lab, the story a child tells changes that share by up to 16 points (5-sentence
samples). Why the share changes BETWEEN labs is still unexplained (our guess about which story would match the home
lab failed). A new language (Dutch) did not pass.

**Rules for the recording result**
- Say it works **as well as** a typed transcript. Don't say the machine beats a person: the gap closes once sound and
  speaking pace are counted.
- The test of 0.88 was planned and locked before the recordings were heard. The cutoff numbers and the pause finding
  were checked afterwards. Keep those two groups apart.
- Likely reason it isn't worse: impaired children pause inside sentences about twice as often (3.9 vs 1.8 per 100
  words). Typing drops the pauses; the machine's sentence breaks keep them.
- **This part is not new.** Ortiz, Huang & Benway (JSLHR, October 2026) did automatic analysis on what looks like the
  same recordings, and also found that pauses help. Read the whole paper, credit it on the board, and say what you
  added: a screen moved without retraining, from another lab, and what happens to its cutoff.
- It was one lab, quiet rooms and story telling, with a bigger speech recognizer than the demo has. It is not a test of
  the demo, and toddlers at home with parents talking still don't work (12 months off).

**How many local children does the reset need?** With 30, nine out of ten random groups catch between 68% and 92% of
impaired children and flag between 22% and 51% of typical ones. With 60: 72% to 85% caught, 25% to 47% flagged. With
100: 73% to 84% caught, 27% to 44% flagged. Past about 60 it barely improves. Always show both ranges.
(`fig16_how_many_local.png`)

**Small extra finding:** vocabulary diversity helped in the home lab (+0.038 AUC) but not in the US lab (+0.003).
The difference is 0.035 [0.002, 0.070], so it only just holds. Say it modestly.

## What changes how many typical children a fixed cutoff flags? (ISS-42 and ISS-43, planned before running)
All of these use a simple screen (words per sentence + age, trained on ENNI, our usual "catch 90%" cutoff) on the
**first 5 sentences of each story**, so every child gives one sample per story.
- **Gillam: the three stories flag different shares (passed), but story and order are mixed.** The same 436 typical
  children were flagged 69% of the time telling McDonald's, 75% telling Late for School and 59% telling Aliens (gap
  16 points, p < 0.0001). Everyone told them in the same order, so this alone cannot say whether it is the story or
  its place in the session.
- **ENNI: the clean test, and a narrow one (passed).** ENNI children told six stories, and about half
  told them in the opposite order (178 children A set first, 165 B set first). With the order held fixed, the story
  still moved the flags by 11 points [7, 19] (p = 0.028 after correcting for two tests). The pass mark was 10 points,
  and the interval reaches down to 7, so it only just cleared it. An effect of the order was not detected (5 points,
  p = 0.76), but one up to 12 points cannot be ruled out. The clearest evidence is in `fig18_story_moves.png`: A2
  stands out for both order groups, although it was told 2nd by one group and 5th by the other.
- **Not clearly the tester or the typist (failed).** 7 testers: p = 0.12; 12 typists: p = 0.15. With so few groups a
  small effect could be missed, and the testers' children also differed in ethnicity and grade.
- **Retracted:** one machine sentence rule for both labs looked like it closed the gap between labs. It had borrowed
  ENNI's sentence lengths, so the result was built in. Without that, the gap stayed.
- **Limits, say them first:** most of the ENNI spread is one story (A2, 9 points above A1; the others are within 3).
  We predicted longer stories would flag fewer children; they did not. False alarms here are about 70% because each
  sample is only 5 sentences; the point is the differences between stories in the same children, not the level.
- **What it means, as an idea for your own words:** a screen's cutoff belongs to the task as well as the lab. If the
  story changes, the share of typical children a fixed cutoff flags changes. Do not compare its size with the lab
  shift on the board: the lab numbers come from whole transcripts, these from 5 sentences. This does NOT explain the
  change between labs: we predicted the Gillam story most like ENNI's (Late for School) would land closest to the
  home lab, and it did not. Use the same story everywhere, or reset the cutoff
  for each story. Check what is already published on how the task changes children's sentence length before you
  call this new; our part is what it does to a screen's cutoff.
- Fits our July retraction (ISS-16): which measure worked best turned out to depend on the task, not the language.

## How much speech does a child need? (corrects "about 10 sentences are enough")
- **Sorting a group:** 10 sentences give AUC 0.82, close to whole transcripts. That part stands.
- **Being sure about one child:** we compared each ENNI child's score from the A stories with their score from the
  B stories. Agreement: 0.41 with 5 sentences, 0.56 with 10, 0.80 with a whole set of three stories (ISS-43). So
  10 sentences are enough to sort children, but one child's 10-sentence score agrees only 0.56 with a second sample
  (1.0 would be perfect).
- These numbers follow a standard formula (Spearman-Brown), so they confirm known theory. Say "we checked it", not
  "we discovered it".
- Six sentences from a mix of stories were not clearly more consistent than six from one story (0.52 vs 0.44,
  p = 0.059, below the pass mark we set).

## Why it matters beyond talking (background from published studies; only abstracts read, read them in full)
- Cohen et al. 1993 (J Am Acad Child Adolesc Psychiatry 32:595-603, doi 10.1097/00004583-199305000-00016): of 288
  children aged 4-12 referred only for psychiatric problems, 99 (34%) had a language impairment no one had suspected.
- Cohen et al. 1998 (J Child Psychol Psychiatry 39:865-877, PubMed 9758195): 40% of 7- to 14-year-olds referred only
  for psychiatric problems had an unsuspected language impairment.
- Yew & O'Kearney 2013 (J Child Psychol Psychiatry 54:516-524, doi 10.1111/jcpp.12009): across 8 groups of children
  followed over time (553 with language impairment), these children were about twice as likely to reach clinical
  levels of emotional, behavior and ADHD problems later.
- Conti-Ramsden & Botting 2008 (J Child Psychol Psychiatry 49:516-525, doi 10.1111/j.1469-7610.2007.01858.x): at
  about 16, teens with a history of language impairment (139) had more anxiety and depression symptoms than peers (124).
- **How to use it:** one or two sentences in your background on why missing these children matters. Do NOT say our
  screen predicts mental-health problems; we never tested that.
- **A next step you could name:** try the screen where missed language problems are most common, such as children
  referred for behavior problems. That needs new data and ethics approval, so it is future work.

## Every test since November with a pass mark set first (plus every retraction)
| Test | Result | Outcome | Where |
|---|---|---|---|
| Pitch alone separates toddler from parent in home audio | Too much overlap (AUC 0.73-0.84) | Failed | ISS-32 |
| English screen on Dutch children (pass 0.75) | 0.724 [0.63-0.81] | Failed (near miss) | ISS-44 |
| Stop as soon as the screen is sure (fewer sentences) | Not better than a fixed length | Failed (Dec 12; code not kept) | handoff 0h |
| Dropping vocabulary shrinks the Black-white false-alarm gap | -8 points [-19, +4] | Failed | ISS-38 |
| Put sentence breaks back from words alone (limit: lose 0.04) | Lost 0.06 | Failed | ISS-39 |
| Real recordings, nobody helping (limit: lose 0.07) | 0.88 vs 0.82 typed | Passed | ISS-41 |
| Johnathan's voice filter, step 1 (limit: 6 months off) | 15.5 months off | Failed | handoff 0g |
| Story changes typical flags, same children (Gillam) | 59-75%, p < 0.0001 | Passed | ISS-42 T1 |
| Late for School closest to the home lab | No difference from McDonald's | Failed | ISS-42 T2 |
| Tester changes scores | p = 0.12 | Failed | ISS-42 E |
| Typist changes scores | p = 0.15 | Failed | ISS-42 R1 |
| One sentence rule closes the gap between labs | Passed by plan, built into the rule | Retracted | ISS-42 R3 |
| Story, not position, moves the flags (ENNI) | 11 points, p = 0.028 | Passed | ISS-43 S1 |
| Self-setup screen in Russian (pass 0.75) | 0.60 [0.47, 0.73] | Failed | ISS-45 |
| Self-setup screen on real recordings (pass 0.75, lose at most 0.07) | 0.84 [0.78, 0.91] vs 0.82 typed | Passed | ISS-50 |
| Self-setup screen replaces the trained one in English (lose at most 0.03 on recordings) | Lost 0.036 | Failed | ISS-50 |
| Mix of stories more consistent than one | +0.08, p = 0.059 | Failed | ISS-43 S2 |
| "Marker depends on language type" (July) | Mandarin contradicted it | Retracted | ISS-16 |

What the list teaches: sorting children survives most moves, the cutoff does not, and the story is one thing that
moves it. Lead with that, not with the count (5 passed of 22, plus 2 retractions, counting two tests added in ISS-56; four later tries, D1 to D4 in ISS-51, all missed). Be ready to say that the board's
first four hypotheses (summer and fall) did not have pass marks set in advance; this list covers tests that did.
Showing it shows you did not only keep what worked.

## Things a judge will catch if you don't say them first
1. Resetting the cutoff catches more children **partly because it flags more children**: false alarms go from 17% to
   36%. Show both numbers together.
2. Never show the benefit of one cutoff with the bias of the other. If the board shows the reset (80% caught), it has
   to show 51% vs 33%, not 31% vs 14%.
3. The 290 recordings were a harder group than the full set, and that test used words only (no word parts), so typed transcripts score 0.82 there, not 0.86, and our
   cutoff flags 47% of typical children there, not 36%. Compare typed and recorded only with each other.

4. `fig18_story_moves.png` shows each story compared with the same children's own average (intervals follow the same
   children). On average about 70% of typical children are flagged there because each sample is only 5 sentences;
   the point is the differences. Most of the home-lab spread is one story (A2). At Gillam everyone told the stories in
   the same order, so there the story and its place cannot be separated. McDonald's is told without pictures.
5. "10 sentences are enough" is only partly true: enough to sort a group (0.82), not enough to be sure about one
   child (agreement 0.56 with a second sample). Say both.

## What changes on the board
- **New:** title, question, hypotheses, conclusion. "30 kids" becomes about 60.
- **New figures ready:** `results/poster/fig15_cutoff_moves.png`, `results/poster/fig16_how_many_local.png`,
  `results/poster/fig17_recordings.png` (typed vs recording; replaces fig13, the five toddlers),
  `results/poster/fig18_story_moves.png` (each story vs the same children's own average; left ENNI in both orders,
  right Gillam).
- **Fix:** the "10 sentences" claim (see above). Add a Dutch line to the list of what did not work.
- **Smaller:** growth chart (keep it in the demo).
- **Cut:** toddler comparison (fig12), the German and Cantonese samples, "one shared signal", "language has none".
- **Add:** AI disclosure, prior work (machine detection of language impairment from transcripts is not new: Gabani et
  al.; read it before citing it), and a short list of what you tested that failed (build it from the test list above).

## Questions to answer in your own words (3-4 sentences each, no AI)
1. Why should anyone care whether a screen still works in a new place?
2. What did you do, so clearly that another student could repeat it?
3. What held, what broke, and what fixed it?
4. What can your screen still not do, and who could be hurt by that?
5. What would you test next if you had another year?
