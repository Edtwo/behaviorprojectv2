> [!IMPORTANT]
> # AI USE DISCLOSURE
> **This project was built with heavy use of AI (Claude, by Anthropic).** This notice covers the whole
> repository, so individual files do not repeat it.
>
> - **Code:** AI wrote most of the code in `src/`, `web/` and `scripts/`, and contributed to the statistical design.
> - **Documents:** AI wrote or helped write the project documents, including `PROJECT_HANDOFF.md`, the analysis
>   plans (`docs/PLAN_*.md`), the fact sheet, the pitch notes and the interview drill.
> - **Reviews and scores:** the "mock judge" reviews and score estimates came from AI, not from human judges.
> - **Commit history:** 107 of the 109 commits up to `038b3d4` credit Claude. Earlier versions of the files, with
>   their original per-file AI notes and the prompt-log tool (`scripts/export_ai_log.py`), are in that history.
>
> Board, abstract and research plan text must be written by the team, not by AI.

# FirstWords
_ISEF project, Behavioral & Cognitive Sciences (Developmental Psychology)._

**Research question (changed Dec 2026):** what happens to a screen for Developmental Language Disorder
(DLD) when it leaves the lab it was built in? What holds, what breaks, and what fixes it? DLD affects
about 7% of children (about two per classroom) and is mostly missed; a full evaluation needs a
specialist many families cannot reach. We build a screen from a few simple, explainable measures of a
short speech sample, then move it to other labs, other ages and real recordings, using 1,100+ children from the public CHILDES database (included in `data/childes/`).

## Main results (all child-independent: no child is ever in both training and testing)
| Hypothesis | Result |
|---|---|
| The signal is language, not age or how much the child talks | ROC-AUC **0.86** [0.81-0.91] on 345 held-out ENNI children; age alone 0.42, transcript length alone 0.49 |
| It works as a screen | Cutoff chosen inside the training folds only: catches **91%** (68/75) of children with DLD, clears 64% of typical children; at 7% prevalence it clears 6 in 10 children, 98% of them correctly |
| About 10 sentences are enough | To sort children, yes: AUC 0.82 from 10 utterances; 0.85 even with 40% of words transcribed wrong. To be sure about one child, not quite: a 10-sentence score agrees only 0.56 with a second sample from the same child (0.80 with about 35 sentences) |
| No grammar coding is needed | Words-only screen AUC 0.857 vs 0.861 with morpheme coding |
| It transfers to other labs | No retraining: Gillam (USA, 664 children) AUC 0.80; Conti-Ramsden (UK, 118 teens) 0.70. The original cutoff does not transfer (58% caught); reset with about 60 local typical children it catches ~80%, with 36% false alarms |
| It works from a recording | Planned test on 290 ENNI recordings (54 impaired), no person helping: AUC **0.88** [0.83-0.93] vs 0.82 [0.76-0.88] from typed transcripts of the same children; 0.88 with a screen built at Gillam |
| It gives the same answer twice | Split-half reliability 0.90 |
| What else changes the share flagged | The story: inside one lab, a fixed cutoff flags the same 436 typical Gillam children 59-75% of the time depending on the story (5-sentence samples, fixed order); in ENNI the story still matters with the telling order held fixed (planned tests, ISS-42/43). Tester and typist: no clear effect. Why the cutoff moves between labs is still unexplained |
| It works in another language | No: Dutch, AUC 0.72 vs a 0.75 pass mark set first (ISS-44) |

Also: as accurate as a 3,000-feature text model (0.82, overlapping intervals) while explaining every
decision; an age-normed growth chart (9.7% of typical children fall below the 10th percentile, target 10%);
an equity audit (typically developing Black children are over-flagged, 31% vs 14% of white children at
the original cutoff and 51% vs 33% after the reset; dropping vocabulary did not clearly fix it); language measures also track age in German and Cantonese.
Limits we state: a screening aid, not a diagnosis; validated for ages 4-10; recordings were tested
from one lab in quiet rooms, and the laptop demo itself is a prototype with a smaller speech recognizer; an individual "language age" at 4-10 is only good to
about +-13 months, so the readout leads with the growth-chart percentile.

**Demo:** a browser-based prototype (`web/`) screens a transcript, typed sentences, or a recording
transcribed on the device. Full current state: PROJECT_HANDOFF.md **Section 0h**. Facts for
the new question: [`docs/NEW_DIRECTION.md`](docs/NEW_DIRECTION.md). Pitch and judging
plan: [`docs/PITCH.md`](docs/PITCH.md). Team ownership exercise: [`exercises/`](exercises/reimplement_classifier/README.md).

## Learn the project
- [`docs/EXPLAINER.md`](docs/EXPLAINER.md) — teaches the whole project from scratch: the science
  (language development, DLD, the measures, cross-linguistic typology) then the computer science of
  every step (models, validation, metrics, confound control, each extension), plus a judge-question crosswalk.
- [`docs/READING_LIST.md`](docs/READING_LIST.md) — curated background papers by topic, with why-read notes.
- [`docs/METHODS_WALKTHROUGH.md`](docs/METHODS_WALKTHROUGH.md) — granular, code-level walkthrough of each analysis + how to explain it (for the team).

## Repository layout
```
.
├── README.md               # this file
├── PROJECT_HANDOFF.md      # FULL plan, all lessons, data facts, working rules - READ THIS FIRST
├── requirements.txt        # pinned deps (verified on Python 3.14)
├── src/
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
├── web/                    # Browser web demo (index.html, app.js, model.json); web/models/ gitignored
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
# the CHILDES data is already in data/childes/ - no download needed
.venv/bin/python src/stage2_level_estimator.py   # builds results/features.csv (needed by most scripts)
.venv/bin/python src/stage3_delay_classifier.py  # headline delay result (AUC 0.861)
.venv/bin/python src/ext_operating_point.py      # strict cutoff + outside-lab recalibration
```

## Data
CHILDES via TalkBank (https://talkbank.org/childes/), de-identified child-language transcripts, used
under the CC BY-NC-SA license. The corpora the project uses are included in `data/childes/`; read
[`data/README.md`](data/README.md) for the license, required citations, and the rule against any
attempt to identify a child.
