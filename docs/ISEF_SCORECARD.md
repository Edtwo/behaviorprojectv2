# FirstWords: ISEF Scorecard (November 2026)

> **Out of date (2026-12-21).** These are Claude's own scores of its own work and were too generous. Use the blind
> mock judge's scores in PROJECT_HANDOFF Section 0h instead (project only, out of 75: 62, then about 66 after
> ISS-42 and about 67.5 after ISS-43).

An outside-style grade of the project against the ISEF Behavioral & Cognitive Sciences judging
rubric, written by an AI assistant (Claude) from the repo, the handoff and fresh re-runs.
**Re-scored 2026-12-08** after a second review: the November scores below were too generous on
creativity (an AI grading its own additions). The corrected column is the one to use. It is a
**coaching document for the team, not board text**. Scores are estimates; real judges vary a lot.

## Rubric scores

| Criterion (ISEF weight) | Before Nov 2026 | Nov 2026 self-score | **Re-scored Dec 8** | Why |
|---|---|---|---|---|
| Research question (10) | 8 | 9 | **9** | Clear, important, testable. Gap was "early screen" framing with no data under age 4. The toddler test shows the signal reaches 2.5 yr (ranking), and names what a toddler mode still needs (its own cutoff). |
| Design & methodology (15) | 13 | 15 | **14** | Child-independent splits, artifact controls, two locked-box outside labs, benchmark vs black box, a cross-age test. Mihir's Nov 23 fix closed the last design hole: the screening cutoff is now chosen inside training folds only (ISS-23, still 91% caught), and the stress test covers unequal errors (ISS-25). |
| Execution: data, analysis, interpretation (20) | 16 | 19 | **18** | Unusually rigorous issue log (now 36 entries, two self-retractions, one failed gate). The recording path is tested on real toddler audio, and its main failure (parents' speech) now has a measured partial fix (ISS-36). |
| Creativity (20) | 12 | 17 | **15** | Core method is known (Gabani et al., 2009/2011 did ML detection of language impairment). Real new credit: the child-voice filter made from the app's own speech model (ISS-36), and the cross-age transfer (fig12). Discounted on review: the cross-age result mainly shows that shorter sentences mark both groups, which is already known, and setting a cutoff from typical children is standard norm-referencing (it is useful, not new). Plus artifact control, words-only ASR-robust model, private in-browser demo, fairness audit. |
| Presentation: poster (10) | 7 | 7 | **8** | Clean flow, but dense, and the text is still an AI draft the team must rewrite. Board review (Nov 25) found 3 lines now contradicted by results (Section 6 "not yet tested", Section 9 "next: real recordings", the "30 typical kids" tile hides a 35% false-alarm cost). Fixes + fig13/fig12 swaps listed in BOARD_REVIEW.md: about 9 once the team applies them. |
| Presentation: interview (25) | 17 | 20 | **18-21** | Depends almost entirely on the team. Prepared answers cover toddlers, false alarms, real recordings and the strict cutoff; a timed drill page and an ownership exercise (`exercises/reimplement_classifier`: rebuild the classifier yourself, checker included) now exist. Main risk is unchanged: judges will test whether you own AI-written code. |
| **Total (100)** | **73** | **87** | **~82-85** | |

Rough read: before, a strong regional/state project with an ISEF-level shot. After, the two most
likely judge "gotchas" ("does it work on toddlers?", "does the recording work on real kids?") have
measured, honest answers, including where each one stops working. That matters most in the interview.

## Strengths judges will reward
- **Problem -> Solution -> Impact is tight.** ~7% prevalence, mostly missed, no "growth chart for language", a tool that needs ~10 sentences.
- **Validation is the real differentiator.** Never tested on a child it trained on; age-alone 0.42 and length-alone 0.49 prove the signal is language; 782 outside children without retraining.
- **Self-caught errors are documented** (ISS-07 data leak, ISS-15 age confound, ISS-16 retracted typology). Few high-school projects can show this.
- **Interpretable beats black box** (0.86 vs 0.82), with per-child "why" output.
- **Working demo** that a judge can touch.
- **Original pieces worth telling as stories:** the artifact controls (age and length alone score like coin flips), the ASR-robust words-only design, the child-voice filter built from the app's own speech model, the surprise in the bias check (it was vocabulary, not dialect endings), and one marker that works across ages (fig12).

## Weaknesses, ranked by points at risk

1. **Ownership of the work (interview, up to ~10 points).** Heavy AI involvement in code and stats. Judges ask "walk me through how you split the data" or "why logistic regression". If the team can't answer without notes, scores drop fast, and misrepresenting authorship can disqualify. *Fix: team only.* Re-run every script yourselves, read EXPLAINER.md, and be able to draw the validation diagram from memory.
2. **"Early screen" with no early data (partly fixed, see A).** The signal ranks late talkers at 2.5 yr (AUC 0.92), but the current cutoff flags every toddler. Never say "the flag works on toddlers".
3. **Recording path on real children (now tested, see B).** Works on child-only audio. Raw home audio counts parents' speech; a child-voice filter (ISS-36) fixes most of that on full recordings but not on short clips; it is an opt-in option in the offline demo only (refuses to screen with fewer than 10 child sentences).
4. **Real-world usefulness at the screening cutoff.** At 7% prevalence (strict cutoff: sens 0.91, spec 0.64), PPV ~16% and ~40% of a class flagged. A sharp judge will ask "so most flags are false alarms?" *Answer:* yes, that is normal for a first-line screen tuned to miss few kids; NPV ~99% means a pass is trustworthy; published screeners have similar tradeoffs (sensitivity 50-94%, specificity 45-96%). *Added Nov 2026:* `src/ext_operating_points.py` prints the full tradeoff per 100 children (e.g. catch 6.4 of 7 with about 37 false alarms, vs catch 3.5 of 7 with about 8; exact values shift by about 1 between data downloads). Note this table uses a simple in-sample cutoff rule, so its 91% row shows specificity ~0.59; the board's number is the strict nested one (0.64), so you can explain the choice instead of defending one number.
5. **Fairness gap (ISS-17).** Over-flags typical African American children on Gillam (31% vs 14%). Already handled honestly; keep it interview-only and never claim equal performance.
6. **Prior work comparison.** A BEHA judge who knows Gabani et al. (2009) may ask how your accuracy compares. *Fix:* look up their reported numbers in the paper (do not quote from memory) and have one honest sentence ready: same corpus, different goal (interpretable, artifact-controlled, words-only, works from audio).
7. **Language age is weak inside 4-10 years (ISS-24).** MAE 13.1 months, R² 0.39 within ENNI; the 0.81 headline spans 1.5-10 years. The demo now leads with the growth-chart percentile. Never say "accurate to 10 months" about one school-age child.
8. **Data privacy.** The committed CHILDES files include children's birthdates and locations; a private repo is safer (ISS-27, team decision).
9. **Poster density.** Still dense (Section 5 has 4 tiles + 3 figures). fig5 and fig9 are already swapped out (BOARD_REVIEW.md); consider dropping one Section 5 tile.

## What was added in November 2026 (all reproducible, scripts in `src/`)

### A. Toddler/preschool validation: `ext_young_delay.py`, figure `fig14_young_children.png`
- Data: EllisWeismer (Clinical-Eng), 130 children, late talkers vs typical, seen at 30, 42, 54, 66 months.
- Test: the ENNI-trained delay flag (trained only on 4-10 yr olds), applied with **no retraining**. One score per child per visit.
- **Result: AUC 0.92 [0.87-0.96] at 30 months**, 0.78 at 42, 0.77 at 54, 0.55 (chance) at 66.
- Reference: a model trained on EllisWeismer itself gets about the same at 30 months (0.89-0.92), so the transferred model is near the ceiling.
- Interpretation (CER):
  - Claim: the screen's language markers rank late talkers below typical peers at 2.5 years, even though it never saw a child under 4.
  - Evidence: AUC 0.92 with no refit; late talkers average 1.6 words per sentence vs 2.5 for typical peers.
  - Reasoning: the same markers (sentence length, vocabulary diversity) separate groups at every age; the AUC falls with age because many late talkers catch up, which matches the developmental literature.
- **Cutoff check (ISS-31), important:** AUC measures ranking only. At the ENNI cutoff the flag fires for **100% of 30-month-olds**, typical ones included, because its risk scale is built for 4-10 yr olds. Set from ~34 local *typical* toddlers instead (no diagnosed kids needed), it catches **87%** of late talkers with **77%** specificity on children not used to set it. So: keep the demo's 4-10 yr limit; a toddler mode is a concrete next step, not a current feature.
- Honest caveats to say out loud:
  - "Late talker" is not the same label as DLD/SLI; it is identified by small vocabulary at about 2 years, so 30-month agreement is partly expected. Call it "catches late talkers", not "predicts later disorder".
  - The 54-66 month drop is a real limit: the screen cannot tell which late talkers will stay behind.

### B. Real child-speech ASR test: `ext_asr_childspeech.py`
- Data: Providence (Eng-NA), 5 typical children, one ~1-hour home recording each at ~33 months, with time-aligned human transcripts. Model: Whisper base.en (what the demos use), CPU.
- **Word level:** Whisper gets most toddler words wrong. Word error rate on the child's speech ~0.95 (0.73-1.21 per child).
- **Screen features on child-only audio** (child's own utterances, run through the real `transcribe()`): sentence length off by 11% on average, vocabulary diversity by 10%, language age by **3.8 months**. Close, despite wrong words, because sentence breaks come from pauses. Encouraging but fragile: 5 kids, one age, all typical.
- **Unfiltered home audio (first 15 min only):** language age inflated by **~25 months** (about 15 without one outlier child; over a FULL recording the inflation is about 12 months, which is the number to quote), because parents' speech is counted as the child's. The "could not screen" guard caught 1 of 5. Wrong direction for a screen: a delayed child would look older and be missed.
- Interpretation (CER):
  - Claim: the recording path is usable only on audio that is mostly the child.
  - Evidence: language age within ~4 months on child-only audio vs ~12 months off on a full raw home recording.
  - Reasoning: the features depend on counting the child's sentences and words, so any adult speech in the recording directly corrupts them; word identity matters less.
- **Bigger model check (Whisper large-v3, same 5 children, cloud CPU):**

  | Measure | base.en | large-v3 |
  |---|---|---|
  | Word error rate, child-only | 0.95 | 0.84 (better for all 5 kids) |
  | Language-age error, child-only | 3.8 mo | 3.0 mo |
  | Language age, raw home audio | +25 mo (+15 without one broken child) | +10 mo |
  | Raw-audio results the guard caught | 1 of 5 | 0 of 5 (no wild failures) |

  - Read: a better recognizer helps a little on child-only audio and removes the one catastrophic raw-audio failure, but raw audio is still about 10 months too old for every child. Parents' speech remains the main problem, and better word accuracy does not fix it.
- **Child-voice filter (ISS-36, `ext_voice_filter.py`):** the app's own speech model also hears *who* is talking. Trained on 4 families, tested on the 5th, it tells child from adult sentences at AUC 0.94 (pitch: 0.73-0.84).
  - On full 1-hour raw recordings: language-age error **+11.7 -> +4.2 months**, 4 of 5 kids within 4 months. That is about as good as child-only audio (3.8).
  - On 15-minute clips it does not help: there Whisper glues speech into long run-on sentences, which a speaker filter cannot fix.
  - Also found: the small Whisper model gives different transcripts on repeat runs of the same audio, so single-run raw-audio numbers are noisy.
  - CER: Claim: speaker separation is doable with the model the app already ships. Evidence: +11.7 -> +4.2 mo on unseen families. Reasoning: the encoder's representation of a voice carries age information that pitch alone misses, because parents raise their pitch for toddlers but not their whole voice.
- Next step this points to: put the filter in the demo, and fix run-on segmentation on short recordings (or ask for longer ones).
- Scoring effect: turns "untested on real kids" into a measured, honest limitation with a specific fix. That is worth more with judges than an untested claim.

### C. Cross-age transfer and typical-only cutoffs (ISS-34, ISS-35): useful, but say them modestly
- **One marker across ages** (`ext_continuity.py`, `fig12_both_directions.png`): with no age and no retraining, the school-age model ranks 2½-year-old late talkers at 0.92, and a model trained only on 2½-year-olds ranks school-age DLD at 0.77 (ENNI) and 0.78 (Gillam), as well as ENNI's own language-only model (0.78). Both models lean hardest on sentence length in word-parts.
  - Safe claim: the same marker (sentence length in word parts) separates late talkers at 2½ and DLD at school age, so one tool can rank children at both ages.
  - Do NOT say "one shared language dimension" or "a developmental-science finding". Reasons a BEHA judge would give: (1) lower sentence length in both groups is already well known; (2) "late talker" is defined by small vocabulary at ~2 yr, so part of the 0.92 is built in, and the study picked clear-cut groups, which inflates AUC; (3) words-per-sentence points opposite ways in the two models (-0.93 toddler, +0.32 school-age), so the two models agree on one marker, not on everything.
  - Not evidence that the same children go on to DLD (needs longitudinal data, ruled out of scope).
- **Cutoff from typical kids only** (`ext_typical_only_calibration.py`): a new population sets its cutoff at a percentile of typical children's scores. On Gillam it hits the target false-alarm rate and gets the sensitivity the ranking allows (0.64 at 80% specificity); on toddlers ~34 typical kids are enough.
  - Say it as a practical recipe, not a new method: percentile cutoffs from typical children are how standardized language tests are normed. "Matches full labels" is nearly automatic once the false-alarm rate is fixed, so do not lean on it. The useful finding is that ~30 typical local children are enough to set it reliably.

## Recommended next moves (team decides)
1. **Board:** follow `docs/BOARD_REVIEW.md`: fix the 3 outdated lines, swap fig9 -> fig13 (real recordings) and fig5 -> fig12 (both directions). Team writes all wording.
2. **Pitch:** done. The recording answer now uses the Providence numbers.
3. **Interview drill:** use `docs/INTERVIEW_DRILL.md` (29 questions, pointers to evidence, no scripted answers). Practice out loud with someone who has not seen the project.
4. **Demo check done:** every Gillam child matching the 4 demo transcripts' ages scores outside the 0.36-0.45 band, so the demo outcomes are unchanged by the new cutoff (ISS-30). Still open the 4 HTML reports once before judging.
5. **Do not add new analyses** after this. Research is closed; remaining points are in presentation.
