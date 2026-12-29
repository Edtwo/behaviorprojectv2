# FirstWords
_ISEF project, Behavioral & Social Sciences. Two student authors; most code was written with an AI (Claude), see "Who did what"._

## Expert advice, and what we did with it
Nine professionals answered our emails (Dec 24 to 29, 2026). They gave advice. **None of them tested, approved or recommended the tool.**
Only the two who said yes to being named are named. Full table: [`docs/EXPERT_ADVICE.md`](docs/EXPERT_ADVICE.md).

| Expert | Advice | What we did |
|---|---|---|
| **Sydney Perricone, M.S., CCC-SLP** | Missing a child is worse than a false flag; bring daily struggles to the visit | Tested a more careful flag line; the demo lists what to bring |
| **Elizabeth Hull, M.A., CCC/SLP, BCS-CL** | Would miss children with strong dialect differences or not English dominant; schools need a referral system | Warning in the demo; referral is part of the plan for schools |
| Researcher A | Say what "screen" means, how samples were collected and scored, where the cutoff comes from | Clear answers in the judge script |
| Researcher B | Moving the cutoff won't fix the racial gap; look at each group separately; try sentence recall | Checked each group separately; sentence recall is the next measure to test |
| Researcher C | Measure tense and agreement | Tested: no clear gain (AUC 0.77 to 0.77) |
| Researcher D | Percent of sentences with no errors | Tested: no clear gain (AUC 0.77 to 0.78) |
| Researcher E | Too little talk can be a reason to follow up | The setup page now says so |
| Researcher F | Offered a call | To book |
| Researcher G | Can't share data (ethics approval) | That data set is off our list |

## The project
**What it is:** a free tool that helps spot children who may have Developmental Language Disorder (DLD), so they can be
sent to a specialist sooner. A child tells three picture stories. The tool compares sentence length and word variety with
typical children of the same age and says "worth a closer look" or "no flag". **It screens; it does not diagnose.** No school has used it yet.

**Question:** can a school set the tool up with only about 60 of its own typical children, and where does that stop working?

## Main results: the self-setup screen (`web/setup.html`)
Children used for setup are never judged. AUC = how often a child with DLD scores below a typical child (0.5 is a coin flip).

| Where | Result | What kind of result |
|---|---|---|
| Canada (ENNI, 3 stories) | AUC **0.84**; finds 75% of children with DLD, wrongly flags 21% of typical children. As good as a comparison screen trained on diagnosed children with the same two measures plus age (0.83) | Development: these children helped choose the design |
| USA (Gillam) | AUC **0.79**; finds 65%, wrongly flags 23%. Slightly worse than that comparison screen (0.83). Ages 5 to 9 | Development |
| **Russian (BiSLI)** | AUC **0.60** [0.47, 0.73], needed 0.75: **failed** | **The locked test:** plan and code fixed first, run once |
| Dutch (Zwitserlood) | AUC 0.71 [0.55, 0.86] | Development, few children |
| Another country's setup | Canada: wrongly flags 57% instead of 22%. USA: finds 39% instead of 66%. Sorting barely changes | Checked afterwards |
| Typical Black children, USA | Wrongly flagged 34%, white children 19%. Setting up with Black children lowers that but also finds fewer with DLD | Checked afterwards, small groups |
| Bilingual children (Russian and Dutch) | Wrongly flagged 53%, Russian-only children 21% | Part of the locked plan, 29 children |
| How much the child talks | Total words alone: 0.59 Canada, 0.74 USA | Checked afterwards |

Per 100 American children: about 7 have DLD; the tool finds 5, misses 2, and also flags 21 typical children.

## Earlier results: the first screen (`web/screen.html`, learned from diagnosed children)
- This original screen uses four measures, so its numbers differ from the comparison screen above. Home lab (Canada, 360 children): AUC 0.86; finds 91%, wrongly flags 36%. New lab (USA, 664 children): still sorts (0.80) but finds only 58% at the old cutoff. That is why we built the self-setup version.
- 290 real recordings, planned test, nobody helping: AUC 0.88, against 0.82 from typed transcripts of the same children. The self-setup screen also passed its planned recordings test: AUC 0.84 against 0.82 typed, 75% caught, 23% of typical children flagged (already-used children, one lab). It is a little weaker than the first screen on the same recordings (0.88).
- Dutch, planned test: AUC 0.72, needed 0.75, failed. UK teenagers: 0.70.

**Limits:** English, ages 4 to 9 only; typed stories; each study diagnosed children its own way; one study per country; real schools have
fewer children with DLD than these samples. Outside English the page shows a chart and gives no flag.

## Who did what
Claude (Anthropic) wrote most of the code, the web pages, the graphs and the documents in `docs/`. The students write the research plan, abstract, board and conclusions
themselves; the fair does not allow AI to write those. `scripts/export_ai_log.py` builds the AI log for Form 2A.

## Start here
- [`docs/PITCH.md`](docs/PITCH.md): practice pitch and answers. [`docs/SOURCE_SHEET.md`](docs/SOURCE_SHEET.md): outside sources to name when a judge asks.
- [`docs/INTERVIEW_DRILL.md`](docs/INTERVIEW_DRILL.md): practice questions. [`docs/HAND_CHECK.md`](docs/HAND_CHECK.md): score a child by hand.
- [`docs/PLAN_STORY_SCREEN.md`](docs/PLAN_STORY_SCREEN.md): the plan locked before the Russian test (written by Claude; not the research plan).
- [`PROJECT_HANDOFF.md`](PROJECT_HANDOFF.md): full history, newest first in Section 0h.

## Learn the older parts
- [`docs/EXPLAINER.md`](docs/EXPLAINER.md): teaches the whole project from scratch: the science
  (language development, DLD, the measures, and one retracted idea) then the computer science of
  every step (models, validation, metrics, confound control, each extension), plus a judge-question crosswalk.
- [`docs/READING_LIST.md`](docs/READING_LIST.md): curated background papers by topic, with why-read notes.
- [`docs/METHODS_WALKTHROUGH.md`](docs/METHODS_WALKTHROUGH.md): granular, code-level walkthrough of each analysis + how to explain it (for the team).

## Repository layout
```
.
├── README.md               # this file
├── PROJECT_HANDOFF.md      # FULL plan, all lessons, data facts, working rules - READ THIS FIRST
├── requirements.txt        # pinned deps (verified on Python 3.14)
├── src/
│   ├── story_screen.py             # THE TOOL: self-setup story screen (sentence length + word variety)
│   ├── ext_story_screen.py         # its tests: English and Dutch development, the locked Russian run
│   ├── ext_story_screen_followup.py, _followup2.py, _borrowed.py, _checks.py, _size.py, _line.py, _cost.py   # checks run afterwards
│   ├── independent_check.py        # the tool rebuilt from its description by a second AI agent, to check the first (docs/INDEPENDENT_CHECK.md)
│   ├── ext_story_screen_audio.py   # planned recordings test of the tool (needs the ENNI audio; run once on Dec 22, passed)
│   ├── ext_direction_line.py, _retest.py, _measure.py, _travel.py   # four new directions, all dropped (rules: docs/PLAN_DIRECTIONS.md)
│   ├── hand_check_real.py          # you hand-count 12 real stories, then it compares (docs/HAND_CHECK.md, Part 5)
│   ├── hand_check.py               # numbers for docs/HAND_CHECK.md
│   ├── poster_figures_setup.py     # current board figures (fig29-fig38; fig26-28 are in poster_figures_board48.py)
│   ├── stage1_check.py             # Stage 1: parse real data + verify core & delay signals
│   ├── stage2_level_estimator.py   # Stage 2: child-independent developmental-level estimator
│   ├── stage3_delay_classifier.py  # Stage 3: TD-vs-SLI delay classifier (ENNI, artifact-controlled)
│   ├── stage4_interpretability.py  # Stage 4: SHAP drivers + age-normed per-child readout
│   ├── stage5_demo.py              # Stage 5: paste-a-transcript screening demo (the judge-facing tool)
│   ├── ext_percentiles.py          # Extension: language "growth chart" (percentile curves)
│   ├── ext_crosscorpus.py          # Extension: cross-corpus generalization (Brown<->ENNI + Conti4 external)
│   ├── ext_shortsample.py          # Extension: short-sample robustness (AUC vs transcript length)
│   ├── ext_fairness.py             # Extension: fairness/subgroup audit (sex, age band)
│   ├── ext_morphprofile.py         # Extension: item-level grammatical profile (which markers flag SLI)
│   ├── ext_calibration.py          # Extension: delay-flag probability calibration (reliability, Brier)
│   ├── ext_taskreliability.py      # Extension: cross-task screening reliability (Conti4 frog vs conversation)
│   ├── ext_multilingual.py         # Extension: multilingual level estimator (English/German/Cantonese)
│   ├── ext_crosslingual_delay.py   # Extension: cross-lingual delay detection (German TD vs impaired)
│   ├── ext_unified_crosslingual.py # Extension: unified cross-lingual model (honest: per-language norms needed)
│   ├── ext_typology.py             # Tested + RETRACTED: marker-vs-typology hypothesis (Mandarin broke it)
│   ├── ext_clinical_utility.py     # Extension: decision-curve analysis (net benefit vs default policies)
│   ├── ext_benchmark.py            # Benchmark: interpretable features vs TF-IDF text model + naive rule
│   ├── demo_report.py              # Visual HTML demo report for judges (offline, no server)
│   ├── demo_server.py              # Offline backup demo app (localhost:5050)
│   ├── audio_screen.py             # Record-and-screen prototype (faster-whisper)
│   ├── export_web_model.py         # Trains + exports the words-only model for the web demo
│   ├── ext_operating_point.py      # Strict cutoff (chosen in training folds), outside-lab recalibration
│   ├── ext_level_by_range.py       # Language-age accuracy within each age range
│   ├── ext_asr_stress.py           # Transcription-error stress test
│   ├── ext_reliability.py          # Split-half reliability
│   ├── ext_fairness_ethnicity.py   # Ethnicity fairness audit on Gillam (interview only)
│   ├── ext_fairness_fix.py         # Exploratory: does dropping vocabulary shrink the gap?
│   ├── poster_figures.py           # Board figures fig1-fig8 (print-sized, recomputed)
│   ├── poster_figures_extra.py     # Board figures fig9-fig10
│   ├── ext_young_delay.py          # Nov 2026: toddler validation on EllisWeismer (late talkers, 30-66 mo) + cutoff check
│   ├── poster_figures_young.py     # Nov 2026: fig14 (toddler AUC by age) + fig12 (both directions)
│   ├── ext_asr_childspeech.py      # Nov 2026: real child-speech ASR test (Providence home audio)
│   ├── ext_voice_filter.py         # Nov 2026: child-vs-adult voice filter from the Whisper encoder (ISS-36)
│   ├── export_voice_filter.py      # Nov 2026: writes models/voice_filter.json for the offline demo's --child-only option
│   ├── poster_figures_audio.py     # Nov 2026: fig13 (real home recordings: raw vs voice filter vs child-only)
│   ├── ext_operating_points.py     # Nov 2026: false alarms vs misses per 100 children at each cutoff
│   ├── ext_continuity.py           # Nov 2026: toddler late talking <-> school-age DLD, transfer both ways (fig12)
│   ├── ext_typical_only_calibration.py # Nov 2026: set the cutoff in a new population from typical kids only
│   ├── ext_annotation_check.py     # Dec 2026: Gillam result unchanged with transcriber annotation codes removed (ISS-37)
│   ├── ext_fair_measures.py        # Dec 2026: does dropping vocabulary shrink the bias gap? (ISS-38, no)
│   ├── ext_auto_sentences.py       # Dec 2026: can sentence breaks be rebuilt from words alone? (ISS-39, no)
│   ├── ext_enni_audio.py           # Dec 2026: planned test on real ENNI recordings (ISS-41, works)
│   ├── ext_enni_audio_checks.py    # Dec 2026: checks added afterwards: sound quality, pauses, cutoff (ISS-41)
│   ├── ext_why_cutoff.py           # Dec 2026: why the cutoff moves: story, tester, typist, one sentence rule (ISS-42)
│   ├── ext_why_cutoff_checks.py    # Dec 2026: checks added after ISS-42 (the sentence-rule retraction)
│   ├── ext_story_or_position.py    # Dec 2026: story or its place in the session; one story or a mix (ISS-43)
│   ├── ext_dutch_transfer.py       # Dec 2026: English screen on Dutch children (ISS-44, failed its pass mark)
│   ├── poster_figures_moves.py     # Dec 2026: fig15-fig18 for the new question (--stories: fig18 only)
│   └── verify_pipeline.py          # no-download smoke test of the CHAT->features pipeline
├── web/                    # Web demo: index.html + surprise.js (word surprise, saved made-up examples), screen.html + app.js (earlier version), setup.html; web/models/ gitignored
├── scripts/                # fetch_web_model.sh (speech model files for the web demo)
├── docs/                   # EXPLAINER, METHODS_WALKTHROUGH, READING_LIST, PITCH, ISEF_SCORECARD, BOARD_REVIEW, INTERVIEW_DRILL
├── data/childes/           # the public CHILDES corpora used (CC BY-NC-SA; see data/README.md)
├── exercises/              # ownership exercise: rebuild the classifier yourself
└── results/                # outputs (gitignored) except poster/ figures + summary CSVs
```

## Setup
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# most of the CHILDES data is in data/childes/; the toddler (EllisWeismer) and home-audio (Providence) corpora are not
.venv/bin/python src/stage2_level_estimator.py   # builds results/features.csv (needed by most scripts)
.venv/bin/python src/stage3_delay_classifier.py  # first screen (AUC 0.861)
.venv/bin/python src/ext_operating_point.py      # first screen: cutoff + outside lab
.venv/bin/python src/ext_story_screen.py --stage-a       # the self-setup screen on English and Dutch children
.venv/bin/python src/ext_story_screen_followup.py  # Canada with three stories, per-100 numbers
```

## Data
CHILDES via TalkBank (https://talkbank.org/childes/), child-language transcripts (some older files still carry a birthdate line), used
under the CC BY-NC-SA license. Most corpora the project uses are in `data/childes/` (not EllisWeismer or Providence); read
[`data/README.md`](data/README.md) for the license, required citations, and the rule against any
attempt to identify a child.
