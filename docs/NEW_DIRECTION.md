# New main question: fact sheet (2026-12-16)

**What this is:** checked facts and where they come from. **What this is not:** board text.
ISEF's 2027 rules say AI may not write the research plan, abstract, poster or conclusions, not even as a first
draft. Both of you write those from a blank page, then use this to check your numbers. (Organised by Claude:
log it on Form 2A with the rest.)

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
| Different groups of children (Gillam) | | After the reset, 51% of typical Black children are wrongly flagged vs 33% of white children. At the original cutoff: 31% vs 14% | Dropping vocabulary: gap -8 points [-19, +4]. **Not clear, so say it did not fix it** | `ext_fair_measures.py` (ISS-38) |
| Text with no sentence breaks | Better than nothing (0.80 vs 0.66) | AUC 0.86 to 0.80 at home, 0.81 to 0.75 at Gillam | Nothing yet | `ext_auto_sentences.py` (ISS-39) |
| Real recordings, nobody helping (ENNI, 290 recordings, 54 impaired) | AUC 0.88 [0.83-0.93] vs 0.82 [0.76-0.88] typed. Same cutoff: 96% vs 91% caught, 50% vs 47% false alarms (no clear change) | Word errors are worse for impaired children (39% vs 22%) | Nothing needed | `ext_enni_audio.py`, `ext_enni_audio_checks.py` (ISS-41) |
| A new lab AND real recordings (built at Gillam, used on ENNI) | AUC 0.88 [0.83-0.93] | Gillam's cutoff flags 82% of typical children | Cutoff from 60 local typical children: 84% caught, 23% false alarms | `ext_enni_audio_checks.py` (ISS-41) |

**The short version:** sorting children travels well. The cutoff does not travel between labs, but it did survive the
move from typed transcripts to recordings.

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

**How many local children does the reset need?** With 30, nine out of ten random groups catch between 68% and 92%.
With 60: 72% to 85%. With 100: 73% to 84%. Past about 60 it barely improves. (`fig16_how_many_local.png`)

**Small extra finding:** vocabulary diversity helped in the home lab (+0.038 AUC) but not in the US lab (+0.003).
The difference is 0.035 [0.002, 0.070], so it only just holds. Say it modestly.

## Three things a judge will catch if you don't say them first
1. Resetting the cutoff catches more children **partly because it flags more children**: false alarms go from 17% to
   36%. Show both numbers together.
2. Never show the benefit of one cutoff with the bias of the other. If the board shows the reset (80% caught), it has
   to show 51% vs 33%, not 31% vs 14%.
3. The 290 recordings were a harder group than the full set, and that test used words only (no word parts), so typed transcripts score 0.82 there, not 0.86, and our
   cutoff flags 47% of typical children there, not 36%. Compare typed and recorded only with each other.

## What changes on the board
- **New:** title, question, hypotheses, conclusion. "30 kids" becomes about 60.
- **New figures ready:** `results/poster/fig15_cutoff_moves.png`, `results/poster/fig16_how_many_local.png`,
  `results/poster/fig17_recordings.png` (typed vs recording; replaces fig13, the five toddlers).
- **Smaller:** growth chart (keep it in the demo).
- **Cut:** toddler comparison (fig12), the German and Cantonese samples, "one shared signal", "language has none".
- **Add:** AI disclosure, prior work (machine detection of language impairment from transcripts is not new: Gabani et
  al.; read it before citing it), and a short list of what you tested that failed.

## Questions to answer in your own words (3-4 sentences each, no AI)
1. Why should anyone care whether a screen still works in a new place?
2. What did you do, so clearly that another student could repeat it?
3. What held, what broke, and what fixed it?
4. What can your screen still not do, and who could be hurt by that?
5. What would you test next if you had another year?
