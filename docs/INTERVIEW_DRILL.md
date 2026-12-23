# FirstWords: Interview Drill

Practice sheet for the 25-point interview. **No scripted answers on purpose.** Judges test whether
you understand the work, and AI wrote most of the code, so the answers have to come from you.

How to use it:
1. Have someone who hasn't seen the project read questions at random.
2. Answer out loud in under 45 seconds, no notes.
3. If you stall, open the pointer, learn it, and retry the next day.
4. You're ready when you can answer every **Level 1** and **Level 2** question cold.

## New tool first (added 2026-12-22, expect these)

A. **How does the screen set itself up, step by step?** Must include: two measures, the age line, distance from the line, the flag line from children left out. -> `src/story_screen.py`, fig34
B. **Why typical children only?** Must include: what a school has and does not have. -> ISS-45
C. **What did 60 children lose compared with the trained screen?** Must include: both countries, and that the USA gap is clear. -> fig29
D. **What does "locked" mean and how could I check it?** Must include: the public commit before the run, one run, the 0.75 mark. -> `docs/PLAN_STORY_SCREEN.md`
E. **Why did it fail in Russian?** Must include: what you know, what you are only guessing. -> ISS-45
F. **Who gets flagged unfairly, and what would you do about it?** -> fig31
G. **Set it up by hand:** given ages and sentence lengths for 10 children on paper, draw the line and place a new child. Practice until you can. -> `docs/HAND_CHECK.md`
H. **If your tool flags a child, how likely is it that the child has the disorder?** Must include: about 7 in 100, 5 found, 2 missed, 21 typical flagged. -> fig35
I. **Why three stories and not one?** Must include: what each added story found in Canada, and that the USA gained less. -> fig36
J. **Does word variety add anything to sentence length?** Must include: the honest answer. -> `results/story_screen_followup.csv`
K. **What happens when Black children set the screen up?** Must include: both numbers, and how small the groups are. -> fig35
L. **What if some of the 60 have an undiagnosed disorder?** Must include: what you hid in the 60 and what it cost. -> `results/story_screen_followup2.csv`
M. **You tested 40 typical Russian children. Where did the 60 come from?** Must include: a separate group of 96, on a different typist line; one typist overlaps (28 of 96). -> fig33
N. **Did local setup make the screen better for Black children, or only stricter or looser?** Must include: the sorting numbers. -> fig35
O. **Why does every school need its own setup?** Must include: what went wrong with the other country's setup in both directions, and what did not change. -> fig37

Format: question -> what a strong answer must include -> where to check it.

> Questions 1 to 29 are mostly about the **first screen** (trained on diagnosed children, four measures). The current tool uses two measures: start with the lettered questions above.

## Level 1: the basics (every judge asks some of these)

1. **What problem are you solving, in one sentence?**
   Must include: who is affected, how common, why it's missed. -> PITCH.md, 20 seconds and 2 minutes; SOURCE_SHEET.md rows 1-3
2. **What does your tool take in, and what does it give back?**
   Must include: input (transcript / typed / recording), the 3 outputs. -> PITCH.md, "About 2 minutes"
3. **What are the four measures, and why those?**
   Must include: what each one counts, why it changes with age. -> EXPLAINER.md, Stage 2 section
4. **What does an AUC of 0.86 mean?** Explain it to a 10-year-old.
   Must include: what 0.5 and 1.0 mean, what "ranking" means. -> fig2, EXPLAINER.md
5. **How do you know you didn't test on children you trained on?**
   Must include: splitting by child, not by file, and why that matters. -> fig10, ISS-07
6. **What's your data, and where did it come from?**
   Must include: CHILDES / TalkBank, de-identified, about 1,199 English-speaking children, plus Dutch (60 DLD, 94 typical) and Russian (39 with the disorder, 40 typical tested, 96 more for setup); which corpora do what. -> fig8, Handoff section 4
7. **Is this a diagnosis?** -> PITCH.md "Lines for the new tool"

## Level 2: methods (BEHA judges with a stats background)

8. **Why logistic regression instead of deep learning?**
   Must include: the black-box comparison numbers, interpretability. -> fig5, `src/ext_benchmark.py`
9. **How do you know the model isn't just detecting age or transcript length?**
   Must include: the three AUCs on fig1 and what "at chance" means. -> fig1, ISS-04
10. **Why does age have the biggest SHAP value if age alone can't classify?**
    Must include: age as the norm reference. -> Handoff 0b Stage 4, 9e
11. **What's the difference between your two models (level estimator vs delay flag)?** -> Handoff section 3
12. **Why does the ENNI cutoff not work on Gillam or on toddlers?**
    Must include: ranking vs cutoff, why a probability scale depends on the training group. -> ISS-18, ISS-31
13. **What does "91% sensitivity" cost you? How many false alarms per 100 kids?**
    Must include: the per-100 numbers, why you chose this end of the tradeoff. -> `src/ext_operating_points.py`
14. **How reliable is one sample from a child?**
    Must include: split-half result, what Spearman-Brown corrects for, and whether two *different tasks* agree (good at 30 mo, weak later). -> `src/ext_reliability.py`, ISS-11 follow-up
15. **Why MATTR instead of type-token ratio?**
    Must include: what goes wrong with TTR on longer transcripts. -> ISS-05

## Level 3: hard pushes (the judge who wants to see you think)

16. **What's the biggest weakness of your project?**
    Pick one honestly and give the evidence. -> ISEF_SCORECARD.md "Weaknesses"
17. **Does it work on toddlers?** Careful: ranking yes, flag no. -> ISS-28, ISS-31, fig14
18. **Does the recording version work on real children?**
    Must include: child-only vs raw home audio, why parents' speech breaks it, and what the voice filter fixed and didn't. -> ISS-29, ISS-36
    Also: the 290 ENNI recordings, why you planned the test before hearing them, why you don't claim the machine beats a person, and what Ortiz et al. (2026) already showed. -> ISS-41, fig17
19. **Is it fair across ethnic groups?**
    Must include: the Gillam gap, what you found the cause was (not grammar), what you'd do. -> ISS-17
20. **Name a result you were excited about that turned out to be wrong.** -> ISS-16 (typology), ISS-15 (German 0.99)
21. **Someone used machine learning to detect this in 2009. What's new here?**
    Know Gabani et al.'s reported numbers (2011 journal abstract now in READING_LIST.md; read the paper for their evaluation method). -> READING_LIST.md section D
22. **Why does the AUC fall from 30 to 66 months in the toddler test?** -> ISS-28
23. **If you had a year and a clinic partner, what would you do next?**
    Must include something concrete: speaker separation, a toddler cutoff from local typical kids, a prospective test.

27. **What's original about your project?** Know the five stories and their numbers: artifact control, ASR-robust words-only model, child-voice filter, the bias-check surprise, one marker across ages. -> PITCH.md "What's actually new", fig1, fig13, ISS-17, fig12
28. **Does your both-directions result mean late talkers will develop DLD?** Must include: shared measure vs same children, that "late talker" is vocabulary-defined (so part of 0.92 is expected), what data would answer it. -> ISS-34
29. **Isn't setting a cutoff from typical kids just norm-referencing?** Must include: yes, on purpose; that's how standardized tests work; for the first screen we reset the cutoff with about 30 local children; the self-setup tool asks for 60. -> ISS-35

## Level 4: ownership (expect at least one of these)

24. **How much of this did you do, and how much did AI do?**
    Answer honestly and specifically; it must match your AI-use disclosure and references. -> Handoff section 2, ISS-22
25. **Walk me through how you'd re-run your main result from scratch.**
    Know the commands: venv, data folder, `stage2_level_estimator.py`, `stage3_delay_classifier.py`. -> README.md
26. **Change one thing in the model right now: what would you expect to happen if you removed age?**
    You should predict ~0.78 before checking. -> fig1

Self-check: if any Level 4 answer feels shaky, that's where to spend your practice time first.
