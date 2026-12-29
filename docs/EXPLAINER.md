# FirstWords — The Complete Explainer
### Everything behind the project, taught from scratch: first the science, then the computer science of every step.

> Read this to *understand* the project deeply enough to defend any part of it. It assumes no
> prior linguistics or machine-learning background. Where a concept maps to a specific script,
> the file is named so you can connect the idea to the code. Pair this with `READING_LIST.md`.

---
# PART 0: THE CURRENT TOOL (read this first)
---

> Added 2026-12-22 by Claude (AI). Study notes, not board or plan text. **Parts 1 to 3 below are about our first
> screen, which was trained on diagnosed children.** The board and the tool are now about the self-setup screen
> described here. When an old section disagrees with this one, use this one.

**The question:** can a story screen be set up from about 60 typical children only, and where does that stop working?

**How it works (`src/story_screen.py`):**
1. About 60 typical children, spread over the ages, tell the same three picture stories. Nobody in the 60 is diagnosed.
2. Two measures per story: **words per sentence**, and **word variety** (the share of different words in every run of 30
   words, averaged). A story with fewer than 30 words is not scored.
3. For each story and measure, fit a straight line of measure against age. That is the usual value for each age.
4. A new child's score is the distance from the line, divided by the usual spread around it. Average over the stories,
   then over the two measures. Low means concern.
5. **Flag line:** the score that 1 in 5 of the setup children fall below. Each setup child is scored by a setup that left
   that child out, so the line is not too kind.
6. No model learns from diagnosed children. They are used only to check how well the screen sorts.

**What happened:**

| Where | AUC | Caught | Typical flagged | Trained screen AUC |
|---|---|---|---|---|
| Canada, three stories | 0.84 | 75% | 21% | 0.83 |
| USA | 0.79 | 65% | 23% | 0.83 |
| Dutch | 0.71 | too few children to trust | | 0.72 (missed 0.75) |
| Russian, the one locked test | **0.60, failed** (needed 0.75) | | | 0.61 |

**Three things to be ready for:**
- Canada, the USA and Dutch helped design the tool, so they are **development results, not tests**. Only Russian was a test.
- **Is it how much a child talks?** Total words alone: 0.59 in Canada, 0.74 in the USA, 0.66 in Russian (above the tool's own 0.60).
- **Fairness:** typical Black children were flagged 34% of the time, white children 19%.

More: `docs/PITCH.md` (questions), `docs/SOURCE_SHEET.md` (who to cite), ISS-45 and ISS-46 in `PROJECT_HANDOFF.md`.

---
# PART 1 — THE SCIENCE
---

## 1.1 The problem: language development, and when it goes wrong

Children learn to talk on a remarkably predictable schedule. A typical 18-month-old says single words;
a 3-year-old strings together short sentences; a 6-year-old tells a story with connected clauses. This
progression is one of the most reliable phenomena in all of developmental psychology — reliable enough
that we can treat "how a child talks" as a *measurable developmental signal*, the same way a pediatrician
treats height-for-age.

But not every child follows the schedule. **Developmental Language Disorder (DLD)** — historically called
**Specific Language Impairment (SLI)** — is a condition where a child's language is significantly behind
age expectations *without* an obvious cause like hearing loss, autism, or intellectual disability. It
affects roughly **7% of children** (Tomblin et al., 1997, who measured SLI in kindergartners), and in that study only 29% of the parents of affected children had been told of a speech or language problem. Affected kindergartners had a high risk of reading disabilities in grades 2 and 4 (Catts et al., 2002).

The catch: a full evaluation takes a specialist and time, and many affected children are not noticed by kindergarten. That gap is the problem FirstWords addresses. Do not say "early treatment is proven to work" without a source: the 2024 US task force review found too little evidence to recommend for or against screening children 5 and under.

**The core idea (say it in one sentence):** *language complexity rises with age so reliably that we can
plot a child's talking against age norms — a "growth chart for language" — and flag children who look far
behind, so families can seek help sooner.*

## 1.2 What "language level" actually means — the four measurements

We never measure "language" directly; we measure specific, well-established properties of a transcript of
the child speaking. Four families of measures, each capturing a different dimension of development:

**(a) Sentence length — MLU (Mean Length of Utterance).** The average number of words (MLU-words) or
*morphemes* (MLU-morphemes) per utterance. A **morpheme** is the smallest meaningful unit of language:
"cats" = 2 morphemes (*cat* + plural *-s*); "walked" = 2 (*walk* + past *-ed*). MLU is *the* classic
developmental index — Roger Brown (1973) built his famous "stages" on it, and Miller & Chapman (1981)
showed it rises tightly with age. Longer utterances = more advanced. Crucially, MLU is a **per-utterance
average**, which (as we'll see) makes it robust to how long the transcript is.

**(b) Vocabulary diversity — how many *different* words the child uses.** The naive measure is **TTR
(type–token ratio)** = (number of distinct words) ÷ (total words). But TTR has a fatal flaw: it *shrinks*
as a transcript gets longer, purely for statistical reasons (you keep reusing common words like "the").
Richards (1987) documented this. The fix we use is **MATTR-50 (Moving-Average Type–Token Ratio)** — TTR
computed in a sliding 50-word window and averaged, which does **not** depend on transcript length
(Covington & McFall, 2010). Higher diversity = a richer vocabulary.

**(c) Grammatical/syntactic complexity.** Are the child's sentences grammatically sophisticated — do they
use subordinate clauses ("the boy *who was crying*"), tense marking, complex structures? The classic index
is **IPSyn** (Index of Productive Syntax; Scarborough, 1990). *(Important caveat, see §2.1: the software
index we compute is not on the published IPSyn scale, so we call it `syntax_index` and lean on it lightly.)*
For our deeper grammar analysis we compute **specific markers** (past-tense marking, plural, subordinate-
clause rate) directly from the parsed grammar.

**(d) The narrative/task itself.** *How* the sample is collected matters enormously. A child telling a
story (narrative) produces longer, more complex language than casual conversation. This is why we care so
much about comparing children **on the same task** — otherwise a difference in language could just be a
difference in what they were asked to do.

## 1.3 The developmental trajectory — the "growth curve" (and its plateau)

Plot any of these measures against age and you get a rising curve: steep in early childhood (roughly ages
1–5, when language explodes) and **flattening** in later childhood (by school age, sentence length has
largely plateaued — a 9-year-old and an 11-year-old have similar MLU). This has two consequences you must
understand, because they explain several of your results:

1. **The signal is strongest where the curve is steep (young children).** That's why your estimator is
   most accurate on toddlers (Bates corpus: ~5.3-month error for the ridge model the board uses, ~2.7 for
   gradient boosting; the old "2.6" was the boosting number, see ISS-33) and why adding young children
   hardened the whole model.
2. **On the plateau, age is hard to predict from language** — which is exactly why the Cantonese *Shiro*
   corpus (all 6–11-year-olds) failed and *Szagun* (German toddlers) succeeded. It's the same reason a
   height growth chart is informative for a toddler but flat for an adult.

## 1.4 DLD/SLI — the condition, and how it reveals itself in language

At a matched age, children with DLD produce **shorter, simpler, less grammatically marked** utterances
than typically-developing peers. The most famous specific marker is **tense/agreement**: Rice & Wexler's
(1996) *Extended Optional Infinitive* hypothesis says young DLD children frequently *omit* tense markers
(saying "he walk" for "he walks/walked"). This is an **early-childhood** marker, though — by school age,
most DLD children have acquired basic tense marking, and their deficit **shifts to higher-order syntax**
(fewer subordinate clauses, less complex sentences). Your item-level analysis reproduced *exactly* this:
in the school-age ENNI data, tense-finiteness was equal between groups, but **subordinate-clause rate was
the strongest discriminator** (Cohen's *d* = 0.85). That age-shift is a genuine, textbook-consistent
finding — not a bug.

**Terminology note:** the field renamed "SLI" → "DLD" via the CATALISE consensus (Bishop et al., 2017).
Your corpora are labeled "SLI" (older term); say "DLD (historically SLI)" to sound current.

## 1.5 A retracted idea: does the best marker follow language type?

Languages differ in *how* they package meaning:
- **Analytic** languages (like English) use word order and separate words.
- **Inflected/synthetic** languages (like German, Spanish) pack grammar into word endings.
- **Isolating** languages (like Cantonese) have very little word-ending morphology; meaning rides on
  word choice, particles, and classifiers.

> **RETRACTED (ISS-16).** We once claimed the best marker follows language type. Mandarin contradicted it. The text below is the old idea, kept so you understand what was tested. Do not present it as a finding.

This predicted that **sentence-length measures (MLU) are a weaker developmental index in isolating languages**, because length isn't where the complexity lives. In Cantonese, *vocabulary
diversity* (MATTR) tracked age far better than MLU (0.71 vs. 0.38). Klee et al. (2004) found that Cantonese children with SLI were lower on **both** sentence length and word variety. What still holds: no single measure was best everywhere, so each language has to be checked by itself.

## 1.6 The data — CHILDES, CHAT, and each corpus

**CHILDES** (Child Language Data Exchange System), part of **TalkBank** (MacWhinney, 2000), is the world's
largest open database of child-language transcripts. Transcripts are in the **CHAT** format: each line is
an utterance (`*CHI:` = child, `*MOT:` = mother), and specialized software (CLAN, or in our case the
Python library `pylangacq`) computes measures from them. Many transcripts include automatically-generated
**`%mor` (morphology)** and **`%gra` (grammatical-relations/dependency)** tiers (Sagae et al., 2010) — the
machinery that lets us count morphemes and detect subordinate clauses.

The corpora you use, and their role:

| Corpus | Language | Role | Why it matters |
|---|---|---|---|
| **Brown** | English | Core TD | Roger Brown's classic longitudinal data (3 children, 18–62 mo) |
| **ENNI** | English | Delay layer + core TD | TD vs. SLI on the **same narrative task at matched age** — the clean delay comparison |
| **Bates, Gleason** | English | Core TD | Many young children — fixed the toddler-range gap |
| **Gillam** | English | External delay validation | Independent US clinical corpus, **age-matched** to ENNI → clean external test |
| **Conti-Ramsden 4** | English (UK) | External delay validation | Adolescents, different task → **out-of-range stress test** |
| **Szagun (TD / CI)** | German | Multilingual level + cross-lingual delay | Toddlers, wide age; CI = cochlear-implant (language-delayed) group |
| **HKU-70** | Cantonese | Multilingual level | Isolating language → part of the retracted typology idea |
| **Ornat, Marrero, FernAguado** | Spanish | Multilingual (premise) | Confirm the premise within-child; too few wide-age children for a full estimator |

*(Archived in `not_in_use/`: Shiro, BecaCESNo, DiezItza — Spanish corpora that were superseded.)*

**Ethics:** these are de-identified transcripts of minors, used under TalkBank terms. Never attempt
re-identification; the ISEF path is "human participants, pre-existing public dataset" and needs SRC
review + an adult sponsor.

---
# PART 2 — THE COMPUTER SCIENCE (every step, in order)
---

## 2.0 The governing philosophy (why the project is built the way it is)

Three principles, learned the hard way (see the project's `PROJECT_HANDOFF.md` "hard lessons"), drive
every technical decision:

1. **Signal first.** Before building anything, prove on *real, held-out* data that the target has
   predictable signal. Most failed projects skip this and build elaborate models on noise.
2. **Child-independent validation, always.** Never test a model on a child it trained on (that's
   *leakage*; it inflates results and collapses under judge questioning).
3. **Honesty over hype.** Report baselines, confidence intervals, and confounds; name your own limitations.

And one architectural choice: **simple, interpretable models done rigorously** beat complex black boxes.
A judge can understand ridge regression; they can't interrogate a neural net. Simplicity is a *strength*.

## 2.0.5 — A plain-English crash course (READ THIS FIRST if you're new to computer science)
*Everything technical below is built from the ideas in this section. Read it once and the rest is easy.*

**A "model" is just a formula that turns inputs into a guess.** Think of a vending machine: you put in a
selection (inputs), it gives you a snack (output). Our model takes in numbers describing a child's speech
and outputs a guess — the child's language age, or how likely they are to have a delay.

**A "feature" is one measured number describing the child.** Sentence length, vocabulary diversity, etc.
Each child becomes a *row* of features — literally a row in a spreadsheet, with one column per feature.

**"Training" is tuning the formula to fit examples.** Picture a formula with adjustable knobs:
`guess = knob₁ × (sentence length) + knob₂ × (vocabulary) + … + knob₀`. Training turns the knobs until the
guesses match the *known* answers for a set of example children as closely as possible. The knobs are
called **weights**; a bigger weight means that feature matters more to the guess. A positive weight means
"more of this feature → bigger output"; negative means the opposite.

**Two kinds of guesses (this is the difference between Stage 2 and Stage 3):**
- **Regression** = guess a NUMBER — here, the child's age in months. (Stage 2, the level estimator.)
- **Classification** = guess a CATEGORY — here, typically-developing vs. delayed. (Stage 3, the delay flag.)

**A "probability" is a number from 0 to 1 expressing confidence.** 0.90 means "90% sure this child is
delayed." Classification models output a probability, and we pick a cutoff to turn it into a yes/no flag.

**⚠ The central danger — cheating by memorizing (we call it "leakage").** Suppose we train the model on
some children, then test it on the *same* children. Of course it looks brilliant — it already saw the
answers. That's like grading a student on the exact questions they studied the night before. The score is
a lie. So we **always test on children the model has never seen.** Almost every ML project that "looks
amazing but doesn't work" failed here.

**"Cross-validation" is how we test fairly without wasting data.** Split the children into 5 groups. Train
on 4 groups, test on the 1 held-out group; then rotate so every child gets a turn being the held-out test —
always judged by a model that never saw them. Then pool all the held-out predictions and compute one score. It's like taking 5 practice exams, each
on material you deliberately didn't study, and averaging your grades. The pooled predictions are called
**"out-of-fold" (OOF)** — every prediction was made for a child the model hadn't seen.

**"GroupKFold" makes cross-validation airtight for OUR data.** Some children have several recordings. If
one recording lands in the training set and another in the test set, the model can memorize that specific
child (leakage again). **GroupKFold** forces ALL of a child's recordings into the *same* group, so a child
is either entirely "seen" or entirely "unseen" — never split across both. This one choice is the backbone
of the project's credibility.

**"Baseline" — the dumb model you must beat.** Before celebrating any score, compare it to a trivial
model: for regression, "always guess the average age"; for classification, "always guess the common class."
If your model can't clearly beat the dumb one, it learned nothing. (Ours cuts the error roughly in half.)

**"AUC" measures how well the model RANKS.** Pick one delayed child and one typical child at random. AUC is
the probability the model gives the delayed one a *higher* risk score. 0.5 = coin flip (useless); 1.0 =
perfect; ours = 0.86. It's popular because it doesn't depend on where you set the flag cutoff — it measures
the ranking itself.

**"Sensitivity vs. specificity" — the screening trade-off.** *Sensitivity* (a.k.a. recall) = of the truly
delayed kids, what fraction did we catch? *Specificity* = of the typical kids, what fraction did we
correctly clear? These trade off: lower the flag cutoff and you catch more delayed kids (higher
sensitivity) but also raise more false alarms (lower specificity). A *screening* tool deliberately favors
sensitivity — missing an affected child is worse than a false alarm that a professional later clears.

**"Confidence interval," via the "bootstrap."** Any single number is partly luck of *which* children we
happened to have. The **bootstrap** re-rolls the dataset many times — each time randomly resampling
children with replacement — and re-computes the score, giving the range it stays within 95% of the time.
"AUC 0.86 [0.81–0.91]" means: across re-rolls, it almost always lands in 0.81–0.91. A *tight* interval = a
*trustworthy* number. (We resample **children**, not recordings, because a child's recordings aren't
independent — the "cluster" bootstrap.)

**"Standardizing" features.** We rescale every feature to the same units (subtract its average, divide by
its spread) so the model treats them fairly and so their weights are directly comparable in size.

**"The artifact check" — are we measuring the real thing, or a coincidence?** The single most important
idea in the project; fully explained at Stage 3 (§2.4). In one line: we deliberately try to predict the
answer using *only* a suspected shortcut (like the child's age, or how long the transcript is) — and show
that shortcut *fails*, proving the model relies on genuine language signal instead.

*With that vocabulary, everything below reads plainly.*

## 2.1 Parsing transcripts → features (`stage2_level_estimator.py::extract`)

Every stage starts by turning a CHAT transcript into a row of numbers. For each file we:
1. Parse it with `pylangacq.read_chat(path, strict=False)` (real transcripts break strict parsing).
2. Pull the child's age from the header (`Y;MM.DD` → months, via regex).
3. Ask the library for `mluw()`, `mlum()`, `ttr()`, `ipsyn()` (one value per file, computed on the
   child's utterances).
4. Compute `mattr50` ourselves from the child's word tokens (the length-robust vocabulary measure).

**A real bug we caught (a teaching moment):** the library's `ipsyn()` returns values of 13–36, but
published IPSyn maxes at ~112 and a typical 7-year-old scores ~90. So it is **not** the standard scale.
We didn't hide this — we **relabeled** it `syntax_index`, kept it as a weak feature, and documented it in
the issue log. *Lesson: always sanity-check that a library computes what you think it does against known
norms.* (This is issue **ISS-01** in the handoff.)

## 2.2 Stage 1 — the signal gate (`stage1_check.py`)

Before modeling, we simply checked: does language complexity correlate with age in the TD data, and do
SLI children differ from TD? We measured **Pearson correlation** *r* (a number from −1 to +1 measuring how
tightly two variables move together): corr(age, MLU) ≈ 0.68 pooled (214 recordings, but only **3 children**), and up to 0.90 *within* a single
child. And SLI children had ~1 standard deviation lower MLU at matched age. **Only because this passed did
we build anything.** This is the step that prevents building on noise.

## 2.3 Stage 2 — the level estimator (`stage2_level_estimator.py`)

**Goal:** predict a child's age (in months) from their language features. This is a **regression** problem
(predicting a continuous number).

**The model: Ridge regression.** Ordinary linear regression fits `age ≈ w₁·mluw + w₂·mlum + … + b`, choosing
the weights `w` that minimize squared error. **Ridge** adds a penalty on large weights (an "L2" penalty,
controlled by `alpha`) — this **regularization** discourages the model from over-relying on any one noisy
feature, which improves generalization to new children. We **standardize** features first (subtract mean,
divide by SD) so the penalty treats them fairly and so coefficients are comparable. We chose ridge because
it's **linear = interpretable** (each feature has one weight with a clear sign) and it was **about as good**: gradient boosting was off by 9.4 months and ridge by 10.0, less than the 1-month gap our rule needed to switch. When a simple model is about as good, you keep it. (For the delay flag, the simple model did win.)

**Validation: GroupKFold by child.** To estimate honestly how the model does on *new* children, we use
**k-fold cross-validation**: split the data into 5 "folds," train on 4, test on the held-out 1, rotate,
and pool the predictions ("out-of-fold"). But a plain split could put a child's session A in training and
session B in testing → the model "memorizes" that child → **leakage** → fake-good numbers (Kaufman et al.,
2012). **GroupKFold** guarantees all of a child's files stay in the same fold, so we only ever test on
*genuinely unseen children*. This is the single most important rigor choice in the project.

**Baseline.** We always compare against "predict the mean age" (a model that ignores the features). Our
MAE (mean absolute error) is ~10 months vs. the baseline's ~25 — so the language features roughly halve the
error. Without a baseline, a number like "10 months" is meaningless.

**Uncertainty: cluster bootstrap.** A single MAE could be luck. The **bootstrap** re-computes the metric on
many resamples of the data to get a 95% confidence interval. Because a child's multiple files aren't
independent, we resample **children, not files** (a *cluster* bootstrap) — otherwise the interval would be
falsely narrow. Result: MAE 9.99 mo **[95% CI 9.11–11.26]**, R² 0.81.

- **R²** = fraction of the variance in age the model explains (1 = perfect, 0 = no better than the mean).
- **MAE** = average absolute error in months — the interpretable "how far off" number.

**The age-gap score.** We define `gap = predicted_language_age − actual_age`. For TD children it centers
near 0; for a delayed child it's strongly negative ("talks like a younger child"). This is the literal
"growth-chart position."

## 2.4 Stage 3 — the delay classifier (`stage3_delay_classifier.py`)

**Goal:** given a transcript, output typically-developing vs. language-impaired. This is **binary
classification**.

**The model: Logistic regression.** Like linear regression, but it squashes the output through a logistic
(sigmoid) function to produce a **probability** between 0 and 1. Interpretable (one weight per feature),
and gradient boosting was only slightly better here (9.4 against 10.0 months), so we kept the readable one.

**ENNI only, on purpose.** We train and evaluate on ENNI alone because ENNI has TD and SLI on the *same
task at matched age*. Mixing in other corpora would let the model cheat by detecting *task* or *age*
instead of impairment.

**Class imbalance.** Only ~21% of ENNI children are SLI. A naive model could get 79% "accuracy" by always
saying "TD" — useless. Two responses: (1) `class_weight='balanced'` makes the model pay proportionally more
attention to the rare class; (2) we **never report raw accuracy** — we use balanced metrics.

**Validation: StratifiedGroupKFold.** Child-independent (Group, as before) *and* Stratified — each fold
preserves the 79/21 class ratio so no fold accidentally has too few SLI children.

**Metrics (know each one):**
- **ROC-AUC** = the probability the model ranks a random SLI child above a random TD child. 0.5 = coin
  flip, 1.0 = perfect. Ours = **0.861**. AUC is *threshold-independent*, so it summarizes ranking quality.
- **PR-AUC** (precision–recall AUC) = better for imbalanced data (Saito & Rehmsmeier, 2015); baseline =
  prevalence (0.21), ours = 0.64.
- **Sensitivity** (recall) = fraction of truly-impaired children caught. **Specificity** = fraction of TD
  correctly cleared. A *screen* favors **high sensitivity** (don't miss affected kids), accepting more
  false alarms. At our first screen's threshold: 91% caught, but 36% of typical children were flagged too.
- **Threshold / operating point.** The model outputs a probability; we pick a cutoff. Lower cutoff = catch
  more (higher sensitivity, lower specificity). The **Youden point** maximizes sensitivity+specificity−1.

**★ The artifact check — the most important idea in the whole project.** The classic attack on automatic
language screening is: *"you're not detecting impairment, you're detecting shorter transcripts or younger
kids."* We tested this head-on by training the classifier on **only age** (AUC 0.42) and **only transcript
length** (AUC 0.49, counting **utterances**) — both no better than chance. Total **words** alone scores higher (0.59 Canada, 0.74 USA, see Part 0), so never say "it has nothing to do with how much the child talks". Meanwhile language features alone score 0.78. **So the
signal is genuinely linguistic, not a confound.** This is *confound control*, a graduate-level move, and
it's your best slide. (A subtlety: age has the highest *SHAP* importance in the full model, yet age *alone*
can't classify — because age is the **reference frame** that tells the model what MLU to *expect*; the flag
fires when language falls short of the age expectation. Age frames the norm; language triggers the flag.)

## 2.5 Stage 4 — interpretability (`stage4_interpretability.py`)

A screen that says "flagged" with no reason is a black box. Two complementary explanations:

- **SHAP (SHapley Additive exPlanations; Lundberg & Lee, 2017).** Borrowed from game theory: it fairly
  attributes a prediction to each feature (how much each pushed the output up or down). For our *linear*
  models these attributions are exact. This yields the global "which markers matter most" ranking.
- **Age-normed z-scores.** SHAP says what the *model* used; a *human* needs "is this high or low **for this
  age**?" So we fit, on TD children, each feature's expected value as a function of age, and express a
  child's score as a **z-score** (standard deviations from the age-expected mean). That turns a prediction
  into a clinician-style readout: *"morpheme-MLU is 2.2 SD below age norm."*

## 2.6 Stage 5 — the demo (`stage5_demo.py`)

The judge-facing tool. Paste (or point to) a transcript → it extracts features and prints: estimated
language age, age-gap, **growth-chart percentile**, delay risk score, the specific markers below age norm,
and a **non-diagnostic** recommendation. It reuses the exact validated pieces (`readout()`,
`percentile_for()`). This is the single biggest score-mover at a fair — judges remember a working tool.

## 2.7 The extensions — each one is a distinct CS/stats concept

- **Growth-chart percentiles (`ext_percentiles.py`).** **Quantile regression** fits not the mean but the
  10th/25th/…/90th percentile curves of a marker vs. age. A child then lands on a percentile, exactly like
  a pediatric height chart. Validation: ~10% of TD children fall below the P10 curve (as they should if the
  bands are honest).
- **Cross-corpus / external validation (`ext_crosscorpus.py`).** The gold standard for "does it
  generalize": train on one dataset, test on a *different lab's* dataset with **no retraining**. This
  measures robustness to **distribution shift**. Gillam (age-matched) → AUC 0.80–0.82; Conti4 (out-of-range)
  → 0.70. They were untouched at the time, but Gillam has since been reused many times and helped design the new tool, so do not call it untouched now. The sorting carried over; **the cutoff did not**: it caught 58% in the USA and 16% in the UK.
- **Short-sample robustness (`ext_shortsample.py`).** Truncate each transcript to the first N utterances,
  recompute features, re-measure AUC. It drops from 0.86 to 0.82 at ~10 utterances: enough to sort a group, **not** enough for one child (two 10-sentence samples agree only 0.56).
- **Fairness / subgroup audit (`ext_fairness.py`).** Break performance down by sex and age band to check
  the screen isn't biased. Honest reporting of a modest sex gap (small subgroups → noisy).
- **Calibration (`ext_calibration.py`).** A probability is *calibrated* if "0.7" really means ~70% are
  affected. The **Brier score** measures this; a **reliability diagram** plots it. The recall-tuned model
  overstates probabilities; **isotonic regression** recalibrates them (Niculescu-Mizil & Caruana, 2005).
- **Item-level grammar profile (`ext_morphprofile.py`).** Instead of one syntax score, count *specific*
  grammatical markers (past tense, plural, subordinate clauses) from the `%mor`/`%gra` tiers, and compare
  TD vs. SLI with **Cohen's *d*** (a standardized effect size: difference in means ÷ pooled SD). Finding:
  subordinate-clause rate *d* = 0.85. *(We dropped one length-confounded marker — ISS-10 — the same TTR-
  length lesson.)*
- **Cross-task reliability (`ext_taskreliability.py`).** Using the same children on two tasks, we asked
  whether the flag *agrees* across samples. Out of range it didn't (r = 0.11) — an **honest negative** we
  reported as a limitation (scores compress out of the trained age range).
- **Multilingual level estimator (`ext_multilingual.py`).** The same pipeline in German and Cantonese,
  with the **gate on the strongest marker** per language. Reports within-child
  correlation (the premise test) and a child-independent estimator with a bootstrap CI.
- **★ Cross-lingual delay + a confound we caught (`ext_crosslingual_delay.py`).** German TD vs. cochlear-
  implant (language-delayed). The naive AUC was 0.99 — but the **artifact check flagged that age alone
  scored 0.92** (the impaired cohort was older). So we discarded the confounded number and reported the
  **age-matched, language-only AUC 0.90**. The matching is imperfect: age alone still scores 0.71 in that subset, so say so. This is the artifact-control discipline from Stage 3, applied
  again — and a showcase of catching your own confound (ISS-15).
- **Decision-curve analysis (`ext_clinical_utility.py`; Vickers & Elkin, 2006).** Turns AUC into
  *usefulness*: across the range of "how sure before you refer" thresholds, does using the screen give more
  **net benefit** than "refer everyone" or "refer no one"? Ours wins across the whole plausible range.

## 2.8 Software practice & reproducibility (quietly important)

- **Fixed random seeds** everywhere → every number reproduces exactly on re-run.
- **Git** with small, message-clear commits; the CHILDES transcripts are committed so results can be rerun; recordings and restricted data are not.
- **The Issue & Decision Log** (handoff §0c): every confound/bug we found and fixed, dated, with evidence
  (ISS-01 … ISS-53). This *is* your experimental-design paper trail — the thing that proves rigor.
- Each stage is **run and verified** before the next; we report the *real* numbers, never hoped-for ones.

---
# PART 3 — Judge-question crosswalk (concept → where it lives → the source)
---

| If a judge asks… | The answer is… | Lives in | Reading |
|---|---|---|---|
| "How do you know it didn't just memorize kids?" | Child-independent GroupKFold — no child in both train & test | Stage 2/3 | Kaufman 2012 |
| "Isn't this just transcript length?" | Number of utterances alone = 0.49. Total words alone = 0.59 Canada, 0.74 USA, so in the USA talkativeness is part of it | Stage 3 artifact check | Richards 1987 |
| "Isn't it just age?" | Age-alone AUC = 0.42; age is the *norm reference*, not the signal | Stage 3 artifact check | — |
| "Does it work on new data?" | First screen: sorting held in the USA (0.80), but its cutoff caught only 58%. New tool: failed in Russian (0.60) | ext_crosscorpus | Steyerberg 2019 |
| "IPSyn of 22 at age 7 is wrong." | Correct — library index ≠ published scale; we relabeled it | ISS-01 | Scarborough 1990 |
| "What's novel?" | Not the ML and not local norms. Checking how well 60 typical children sort, against a trained screen, with one locked test in a new language | whole project | Gabani 2009 |
| "Is it actually useful, not just accurate?" | Decision curve beats refer-all / refer-none | ext_clinical_utility | Vickers 2006 |
| "Why subordinate clauses, not tense?" | Tense deficit resolves by school age; deficit shifts to syntax | ext_morphprofile | Rice & Wexler 1996 |
| "Why a different feature in Cantonese?" | We retracted that idea: Mandarin contradicted it (ISS-16) | ext_multilingual | Klee 2004 |
| "Your German delay AUC 0.99 seems high." | It was an age confound; age-matched 0.90, but age alone still scores 0.71 there | ext_crosslingual_delay | ISS-15 |
| "What are the limitations?" | (name them yourself: few young distinct children per language, CI≠SLI, screen not diagnosis, new tool tested on recordings from one lab only, failed in Russian, unfair flags) | Part 0 | USPSTF 2024 |

## Part 3b — Deeper answers to the questions judges actually ask
*Longer, out-loud answers to the hard ones. Practice saying these in your own words.*

**"Why should anyone trust a screening tool over a speech-language pathologist (SLP)?"**
They shouldn't — and we never claim that. FirstWords is not a diagnosis and not a replacement for an SLP;
it's an *accessible first look* that points families toward a professional sooner. The problem it solves is
*access*: a full evaluation takes a specialist and time, and many children are not noticed by kindergarten. A free, interpretable screen that flags "this child looks
behind — consider an evaluation" democratizes that first step. The SLP remains the diagnostician; we just
help more of the right children reach one.

**"Your model is simple (linear). Wouldn't a deep neural network do better?"**
We tested a nonlinear model (gradient boosting). For the delay flag it did worse (0.80 vs 0.86). For language age it was slightly better, but by less than the 1-month margin we needed to switch. With a few hundred children and only 4–5 features, complex models tend to
*overfit* (memorize noise) rather than generalize, and they're black boxes. The right amount of complexity
belongs in the *problem and the validation*, not the architecture. A simple model that we can fully explain
and that a judge can understand is a strength for a clinical tool, not a weakness. If the fancy model had won meaningfully, we'd have used it. The current tool is simpler still: two age lines and no trained model.

**"How is this different from existing automatic SLI-detection research?"**
Honestly: the machine-learning idea is not novel — automatic detection of language impairment from
transcripts exists (e.g., Gabani et al., 2009). Our contribution is everything *around* the algorithm:
(1) rigorous child-independent, **artifact-controlled** validation that answers the field's biggest
critique (that such models detect transcript length, not impairment); (2) **interpretability** plus an
actionable, age-normed readout; (3) a **working demo**; (4) tests in **other labs and languages**, including the ones that failed; and (5) a documented **self-audit** of our own
confounds. It's the trustworthy, usable, accessible version of a known idea — which is exactly what turns
research into a tool for real families.

**"So what is genuinely novel here?"**
Not local norms (standard tests use them, and Miller and Chapman suggested them for sentence length in 1981), and not
machine detection (Gabani et al., 2009). What we add: how well a small group of typical children alone can sort new
children, compared with a trained screen, plus one test in a new language under a plan locked first. It failed there.
The old "typology finding" was retracted (ISS-16). Do not use it.

**"You have only 75 impaired children in ENNI. Isn't that too small to trust?"**
It's modest, which is *why* we do two things. We report **confidence intervals** on every number so we
never overstate a noisy estimate. And we validate **externally** on independent clinical corpora we never
trained on — Gillam (171 impaired children, a different US lab) gave AUC 0.80–0.82 with no retraining. A
result that holds on a different lab's larger sample is far stronger evidence than any single dataset.

**"How do you handle the class imbalance, and why not just report accuracy?"**
About 79% of ENNI children are typically-developing, so a lazy model that *always* says "typical" scores
79% accuracy while catching *zero* affected kids — worthless. That's why we (a) weight the rare class so the
model attends to it, and (b) never report raw accuracy. We report AUC, PR-AUC, and sensitivity/specificity —
metrics that expose a model that ignores the minority.

**"Explain the age confound and why age-matching matters."**
If the impaired children were, on average, older or younger than the controls, a model could separate the
groups purely by *age* and look like it detects impairment. We guard against this three ways: we compare
groups at *matched ages*, we include age as a covariate so the model accounts for it, and — critically — we
*prove* age can't do the job by training on **age alone** and showing it scores near chance (0.42). We
caught this exact confound in the German cross-lingual test (age-only scored 0.92 there because that
impaired cohort was older), discarded the inflated 0.99, and reported the honest age-matched 0.90. Catching
our own confound is the point.

**"The transcripts are made by researchers. Would this work on real-world recordings?"**
Our **first** screen was tested on 290 real recordings of school-age children: AUC 0.88 with nobody helping, against 0.82
from typed transcripts of the same children. The **new self-setup** screen passed
its planned recordings test (0.84, against 0.82 typed; 75% caught, 23% of typical children flagged), but the first screen did
a little better on the same recordings. Home recordings of toddlers are much harder, because parents get counted as the child.

**"Could this be biased against certain dialects or backgrounds?"**
Yes, and we measured it. In the USA the new tool flagged 34% of typical Black children and 19% of typical white children
(first screen: 31% and 14%). In the Russian data, 53% of typical bilingual children were flagged; that was planned as a
description only (29 children), not a verdict. Setting up with Black children only cut false flags but also found fewer
children with the disorder. We have no data on income, so we cannot say anything about poverty.

**"How does the growth-chart percentile actually work, technically?"**
With **quantile regression**. Ordinary regression predicts the *average* value; quantile regression predicts
a chosen *percentile*. We fit, on typically-developing children, the curves for the 10th, 25th, 50th, 75th,
and 90th percentiles of a marker (e.g., sentence length) as a function of age. A new child's value is then
placed against those curves to read off their percentile — mathematically the same thing a pediatric
height chart does. We validated it: about 10% of typical children fall below the 10th-percentile curve,
exactly as they should if the bands are honest.

**"When does your tool fail? What would falsify it?"**
Our locked test did: we said Russian had to reach 0.75 and it got 0.60. Other failures: the first screen missed the same
mark in Dutch (0.72); its cutoff caught 91% in Canada but 58% in the USA and 16% in the UK; a setup borrowed from another
country flags the wrong share of children; one short story is not enough for one child; the self-setup tool is untested outside ages 4 to 9.

**"Does this help literacy / long-term outcomes?"**
Indirectly, and the link is well-established. Oral language is the foundation of reading — the "Simple View
of Reading" holds that reading comprehension = decoding × *language comprehension*, and early language delay
is one of the strongest predictors of later reading difficulty (Catts, Fey, Tomblin & Zhang, 2002).
Flagging language delay early enables the support that improves literacy trajectories. We screen *spoken*
language, not reading directly, so we state the connection as a downstream benefit, not a direct claim.

**"You mentioned the best marker differs by language — is that a real finding?"**
Be careful and honest here: we *explored* this and it did **not** hold up, and saying so is a strength.
With three languages it looked like a typology effect (Cantonese, an isolating language, relied on
vocabulary diversity; English/German on sentence length). We *tested* it by adding Mandarin (also
isolating) and Turkish — and **Mandarin contradicted Cantonese** (Mandarin was length-dominant). Two
isolating languages disagreeing means it is **not** a clean typology law; the difference is confounded with
the *task* (free-play vs. narrative) and corpus, which we can't disentangle with this data. So we
**retracted** the typology claim. What *does* hold is narrower: no single language feature is universally
the best developmental marker across languages and tasks — which is exactly why per-language, per-task
calibration is necessary (the unified-model test showed the same thing). Testing your own hypothesis and
reporting that it failed is real science; a judge will respect the retraction far more than an overclaim.

---

**The through-line to remember:** the project's strength is not a fancy algorithm. It is a *real, verified
signal* + *child-independent validation* + *confound control* + *interpretability* + *a working tool* +
*honest self-audit*, applied to a common, consequential, under-served problem. Sorting carried over to other
English labs, but the flag line did not, and both tests in another language (Dutch, Russian) missed the mark. You found your own mistakes before a
judge could. That is what good science looks like.
