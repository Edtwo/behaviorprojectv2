# FirstWords: the pitch

> **Updated 2026-12-22 for the self-setup tool.** Practice material written by Claude (AI). Say it in your own words and
> log it with your other AI use. Numbers for the new tool are in `results/story_screen_*.csv` (setup, followup, followup2, borrowed, checks, russian). First-screen numbers are in `results/reset_60.csv` and `results/enni_audio.csv`; the older lines at the bottom are recorded in `PROJECT_HANDOFF.md`. Outside sources to name are in `docs/SOURCE_SHEET.md`.
> The tool now asks for **three stories**, so the Canada numbers are 0.84, 75% and 21%. The older 0.86, 80% and 23% came from
> children who told six stories. Do not mix the two sets.

Shape: **problem, what broke, our question, the tool (demo), what held, what failed, who it is unfair to, next.**

## 20 seconds (hallway)
- About 7 in 100 children have a language disorder, and many have not been noticed when they start school.
- We built a free story screen a school could set up with about 60 typical children, no diagnosed children needed.
- In English it came close to a screen trained on diagnosed children. In Russian it failed, so it gives no flag there.

## About 2 minutes, with the laptop
- **Student A:** Hi, thanks for coming over! About 7 in 100 kids have Developmental Language Disorder. That's around two in every classroom, and in one big US study only 29% of their parents had ever been told something was wrong. We built a free screen that could point those kids out early. Our first version learned from diagnosed kids. It caught 9 in 10 in Canada, where it was built, but only 58% in the US. A school doesn't have a group of diagnosed kids to fix that. So we asked: how few typical kids does it take to set one up, and does it hold in a new language?
- **Student B:** It works like a growth chart. About 60 typical kids tell the same three picture stories, and the computer finds the usual sentence length and word variety for each age. A new child who scores lower than about 4 in 5 typical kids gets flagged to see a specialist. It's not a diagnosis. Here, I'll type in three made-up stories, and that's where the child lands. Nothing leaves this laptop.
- **Student A:** In English, about 20 kids sort as well as 75. We use 60 because it keeps the flag line steadier. Pick one kid with the disorder and one without, and it orders them right 84% of the time in Canada and 79% in the US. Out of 100 American kids, about 7 have it. We'd flag 5, miss 2, and also flag 21 typical kids. So a flag just means look closer.
- **Student B:** Those English kids helped us design it, so we locked the plan and the code, then ran it once on Russian. We needed 0.75 and got 0.60. It failed, so the page gives no flag outside English. It's not fair to everyone yet either: it flagged 34% of typical Black kids and 19% of white kids. Setting it up with Black kids only cut false flags, but it also found fewer kids with the disorder.
- **Student A:** So in English, a small group of typical kids may be enough for a first screen, but that needs a fresh test, and you can't assume the next language works. We used public data, and an AI, Claude, wrote the analysis code. No school has used it yet. What would you like to dig into?

## If they ask for more (cut from the 2 minutes)
- **Any one school's 60 kids move the flag line:** we saw about 11% to 35% of typical kids flagged.
- **Trained version in the US:** 83%, a little better than our 79%. In Canada they tied.
- **Dutch:** our first screen got 0.72, under the same 0.75 mark, but that test was too small to be sure.
- **Setting up with Black kids only:** false flags went from 39% to 24%, and kids found went from 67% to 51%. Those are small groups, and the sorting didn't improve.
- **Recordings:** our first version sorted real recordings as well as typed stories. The new one hasn't been tested on recordings yet, and the page says so.
- **Is comparing to local kids new?** No (Miller and Chapman, 1981). We tested whether a school could do it with this few kids, and where it breaks.

## Lines for the new tool
- **"Is it as good as the trained one?"** Same in Canada (0.84 and 0.83). A little worse in the USA (0.79 vs 0.83, and that gap is clear). Never say "as good everywhere".
- **"What does a flag mean?"** In 100 American children about 7 have the disorder. The tool flags 5 and misses 2, and also flags about 21 typical children. So just under 1 in 5 flags is a child with the disorder. When it does not flag a child, that is right about 97% of the time, but 93% of children are typical to begin with.
- **"How many does it catch?"** 75% of impaired children in Canada and 65% in the USA, while flagging 21% and 23% of typical children.
- **"Why three stories?"** One story caught 62% in Canada, two caught 68%, three caught 75%. In the USA more stories helped less (59%, 63%, 63%). Each count uses every child who told that many stories, so the groups differ a little. The main USA numbers (65%, 23%) use every American child, whether they told one, two or three. A child's two single stories agree only weakly (0.40 and 0.37).
- **"Do you need both measures?"** Honestly, sentence length does most of the work. On three stories, sentence length alone scored 0.78 in Canada and 0.81 in the USA, against 0.84 and 0.79 for both together. The gain in Canada (+0.05) just misses being certain, and in the USA there is none.
- **"How long does it take?"** Nobody has timed it yet. A child's three stories run about 300 words. At 20 to 40 words a minute (our assumption) that is about 7 to 16 minutes of typing per child, and 7 to 16 hours for the 60 setup children, once. Listening again adds more. That is why testing recordings matters.
- **"Would dropping word variety be fairer?"** Maybe a little. With sentence length alone, the gap between typical Black and white children fell from 16 points to 11, but that change is not certain (from 26 points smaller to 13 bigger).
- **"Is it accurate enough?"** Not by the usual goal, which is to catch 80% and clear 80% (Plante & Vance, 1994). We tried eight flag lines and none gets there. To catch 80%, it would flag about 30% of typical children in Canada and 37% in the USA. We kept our line at 20% and did not move it afterwards. We looked at this after the main tests.
- **"Why did recordings beat typing?"** That was our first screen (0.88 vs 0.82). We are not sure. The computer's sentence breaks keep pauses that typing throws away, and children with DLD paused more inside sentences (3.9 per 100 words vs 1.8). The recordings also sounded a bit different between groups, so do not say the computer beats a person.
- **"How few children do you really need?"** To sort children, about 20: sorting was 0.83 with 24 and 0.84 with 90 in Canada, and 0.79 with 20 and with 75 in the USA. At 10 it got worse in the USA (0.75). More children steady the flag line: in Canada, 9 in 10 groups flagged 9% to 38% of typical children with 24, and 11% to 31% with 60. So 60 is our choice for steadiness, not a proven minimum. We looked at this after the main tests and set no rule beforehand.
- **"Can you fix the race gap by setting it up locally?"** Partly, with a cost. Set up with 30 Black children instead of 30 white children, it flagged 24% of typical Black children instead of 39%, but found 51% of those with the disorder instead of 67%. Sorting did not improve (0.70, then 0.67) and is below our own 0.75 mark either way, so it mostly moved the line. Small groups (40 and 26), so not settled.
- **"What if some of your 60 have the disorder and nobody knows?"** We tried it: 4 hidden children in the 60 (about what 7 in 100 would give). It then found about 4 fewer in 100 impaired children in Canada and 2 fewer in the USA, but both ranges include no change. The sorting did not change.
- **"Compare them at the same false flags."** Both set to flag 20% of typical children: Canada 75% and 76% caught. USA 63% against 70%, a gap we cannot call certain (from 15 points worse to 3 better).
- **"Where did 60 typical children come from in Russian, when you tested 40?"** From 96 other typical children, typed by other people. In Dutch, from 94, and nobody in the 60 is ever scored.
- **"Is that what your 60 children guarantee?"** No. The line moves with who is in the 60: with three stories, 9 in 10 groups flagged between 11% and 32% in Canada and between 14% and 35% in the USA. Going up to 90 children narrowed that a little.
- **"Why not just use one setup for everyone?"** We checked. With the American setup, 57% of typical Canadian children were flagged instead of 22%. With the Canadian setup, only 39% of American children with DLD were found instead of 66%. The sorting barely changed (0.81 vs 0.82, and 0.80 vs 0.79), so local setup fixes the cutoff, not the ranking. The stories and labs also differ, so it is not only the country: American transcripts also have longer sentences on average, which could be how that lab split them. We checked this after the main tests, on children we had already used (ages 5 to 9).
- **"Why did Russian fail?"** We do not know for sure. Sentence length, which does most of the work in English (0.78 and 0.81 alone), was close to a coin flip in Russian (0.55). The screen trained on English diagnosed children failed just as badly (0.61), so it is probably what is measured, not how it was set up. (The two screens use nearly the same measures, so a tie was expected.) Word variety alone (0.66) and total words alone (0.66) both did better than the full tool (0.60), but none reached 0.75. It was not the age range: ages 7 to 8 alone still work in English (0.85 and 0.81).
- **"Did you follow your locked plan?"** For the Russian test, yes: one run, no changes to the code or the mark. Two things to admit. The plan also required a recordings test, and that has not been run. And it said the new tool replaces the trained one in English only if that recordings test also holds, so in English the switch is not settled.
- **"The plan was locked seconds before the run?"** Yes. The lock, the version choice and the Russian run were about two minutes apart in total, on the same night, done automatically. The order is in the public record, but nobody stopped to review between steps.
- **"Will you fix Russian and run it again?"** No. We said one run. A new version would need new children.
- **"What is new?"** Local norms are how standard tests work (suggested for sentence length by Miller and Chapman in 1981), Tucci and others (2022) already showed 20 to 30 children give a steady story comparison group, and detecting this disorder by computer is not new. What we add is checking how well a small typical group sorts children, comparing that with a trained screen, and testing it once in another language under a locked plan.
- **"Is it fair?"** Not yet. It wrongly flagged 34% of typical Black children and 19% of white children in the USA, and 53% of typical bilingual children in the Russian data. That second one is only a description of 29 children, as our plan said, and the 21% for Russian-only children is close to 20% by design. The page says so.
- **"Is it just picking up how much a child talks?"** Not in Canada: total words alone scored 0.59. In the USA it is part of it: total words alone scored 0.74, against 0.79 for the tool. When every story was cut to its first 30 words, the tool still scored 0.78 in both. Quiet typical children are flagged much more: about 4 in 10 of the shortest third, 1 in 10 of the longest third.
- **"Boys and girls?"** It sorts both about equally well (Canada 0.84 and 0.82, USA 0.78 and 0.81), but flags typical boys more often: 25% and 16% in Canada, 26% and 20% in the USA.
- **"Did anyone check your code?"** A separate AI checker rebuilt the English results from the raw transcripts before reading our code, and matched every AUC within 0.002. That checks the arithmetic, not whether the idea is right. Better answer: your own hand check (`docs/HAND_CHECK.md`).
- **"Who did you leave out?"** The Canada numbers use children with at least 30 words in all three stories. That leaves out about 1 in 10 impaired and 1 in 20 typical children, mostly 4-year-olds. Scoring them on the stories they did tell gives about the same result (0.84, 77% caught, 23% flagged).
- **"Has it helped anyone?"** Not yet. Nobody has used it. That needs approval first.
- **"Does it work on recordings?"** Our first screen did (0.88 vs 0.82 typed). The new one has not been tested on recordings unless you have run `src/ext_story_screen_audio.py`.

---

## Older lines, about the first screen (trained on diagnosed children)

> Say "our first screen" whenever you use one of these.

- **"Did you pick the cutoff on your test data?"** No. We choose it inside the training folds only, then apply it to children the model never saw: still 91% caught, 64% of typical children cleared.
- **"Your outside lab only caught about 60%."** At the original cutoff, yes; the ranking transfers (0.80) but every population needs its own reference point, like growth charts built for different countries. With 30 typical local kids it catches about 80%.
- **"How accurate is the language age?"** Across childhood the measures track age closely (r = 0.90), but for one 4-to-10-year-old it's only good to about a year, so the screen leads with the growth-chart percentile and treats language age as a rough guide.
- **"Isn't AUC 0.86 just okay?"** It's measured on children the model never saw, with confidence intervals. On another lab's children the sorting held (0.80) but the cutoff did not, so it caught only 58%. A lot of high numbers you'll see at a fair come from testing on training data.
- **"Why not deep learning?"** We tested a 3,000-feature text model. It wasn't more accurate (0.82 vs 0.86), and a clinician can't see why it flags a child. Ours can.
- **"Does the recording version work on real kids?"** For school-age children in a quiet room, yes. (Facts only; say it in your own words.) 290 ENNI recordings, 54 impaired children, test planned before we heard them: 0.88 with nobody helping vs 0.82 from typed transcripts of the same children. Say "as well as", never "better than a person". Credit Ortiz et al. (2026), who did similar work on what looks like the same recordings. The demo uses a smaller recognizer, so this was not a test of the demo. For toddlers at home, only partly: we ran it on real home recordings of five 2½-year-olds that came with human transcripts. The speech recognizer gets most toddler words wrong, but our screen doesn't need the exact words, just how long the sentences are and how varied the vocabulary is. On the child's own speech, the estimated language age landed within about 4 months of the human-transcript answer. On the full raw recording with parents talking, it came out about 12 months too old, because it counted the parents' sentences as the child's. So we built a voice filter from the speech model's own internals that tells a child's voice from an adult's. Tested on families it never trained on, it brought that error from about 12 months down to about 4, close to the child-only result. It doesn't fix short clips yet. It's in our offline backup demo as an experimental switch, not in the web demo. It's still a prototype. (Only 5 typical children at one age, so we call this encouraging, not proven.)
- **"Why not just use a better speech model?"** We tested that. The largest Whisper model got fewer words wrong (84% vs 95% error) and brought the language-age estimate on the child's own speech from about 4 months off to about 3. But on raw home recordings it was still about 10 months too old for every child, because the parents' sentences are still counted. So word accuracy isn't the bottleneck; separating the child's voice from the parent's is. The demo keeps the small model because it runs fast in a browser.
- **"Does it work on toddlers, or just school-age kids?"** We trained on 4-10 year olds, then tested on 130 children from the Ellis Weismer study, with no retraining. At 2½ years it separates late talkers from typical talkers at 0.92. The score drops with age (0.78 at 3½, 0.55 at 5½) probably because many late talkers catch up. (We have no source for that yet: find one or say "probably".)
- **"So why does your demo only flag ages 4-10?"** Because the cutoff is tuned on 4-10 year olds. Used on toddlers it flags every child, since all toddlers have short sentences. The *ranking* still works (0.92), so the fix is a toddler cutoff. We tested setting it from about 35 typical toddlers only, no diagnosed kids needed: it caught 87% of late talkers and cleared 77% of typical ones, on children not used to set it. That's our next step, not a finished feature.
- **"So can it predict which toddlers will have a disorder later?"** No, and we don't claim that. "Late talker" is decided by vocabulary size at age 2, not a disorder diagnosis. By 5½ our screen can't tell which late talkers stayed behind. It catches who is behind *now*.
- **"In a real classroom, aren't most of your flags false alarms?"** Yes, at our cutoff, and that's on purpose. Out of 100 kids, about 7 have DLD. Our screen catches about 6 of the 7, and flags roughly 33 of the other 93 for a closer look (so it clears about 60 kids, matching the class-of-100 figure). A "pass" is right about 99% of the time. We could flip it: a stricter cutoff flags only about 8 typical kids, but then it misses half the kids who need help. For a first-step screen, missing a child is the worse mistake. (Strict cutoff from training folds: `src/ext_operating_point.py`, sens 0.91 / spec 0.64. Full tradeoff table at other cutoffs: `src/ext_operating_points.py`.)
- **"What's actually new here?"** (Coaching outline; say it in your own words.) Machine detection of language disorder from transcripts has been done before (Gabani et al., 2011). What we added:
  - *We proved the signal is language.* Age alone (0.42) and transcript length alone (0.49) score like coin flips. Most ML screening projects never run that check.
  - *We built it to survive a bad speech recognizer.* We dropped grammar coding on purpose (0.857 vs 0.861), so it still works with 40% of words wrong, and on real toddler audio where most words were wrong.
  - *A child-voice filter from the speech model the app already runs.* Pitch failed, because parents raise their pitch for toddlers, so we used the model's own sense of who is talking. Full-recording error went from about 12 months to about 4.
  - *A surprise in the bias check.* We expected dialect grammar endings to cause the over-flagging; we tested it and were wrong. Endings are equal across groups; vocabulary diversity carries the gap.
  - *One tool across ages.* The same marker, sentence length in word parts, separates late talkers at 2½ and DLD at school age, and a model trained on either age ranks the other (fig12).
- **"Isn't setting the cutoff from typical kids just norm-referencing?"** Yes, and that is the point: it is how standardized language tests already work, so a clinic can use it. What we showed is that about 30 typical local children are enough to set it reliably, with no diagnosed children needed.
- **"So late talkers grow up to have DLD?"** We can't say that. We showed the same *measure* separates both groups, not that the same children go on to DLD. That needs following kids over years. Also, "late talker" is defined by small vocabulary at age 2, so some of the 0.92 at 2½ is expected.
- **"Is this a diagnosis?"** No. It's a screen that says who should see a specialist sooner.
- **"Who did what / how did you use AI?"** Answer honestly and specifically, matching what you wrote in your references and notebook.

---

## The demo during judging

> **Ask first.** The Dallas page says no prototypes at the booth, but allows a video on a battery device. Ask the fair in writing whether a live offline demo is allowed, and whether a judge may type or speak into it. Make a short screen recording as the safe version. ISEF does not allow internet at the booth unless it is approved ahead of time.
>
> The steps below show the **first** screen (`index.html`). The self-setup screen is `setup.html`: press the button for example children, then type three made-up stories.

**Use the web demo on the laptop, in this order (about 60 seconds):**
1. **Drag in a typical child's transcript** (demo/transcripts/typical_1_age103mo.cha). The result is not elevated: 78th percentile for sentence length.
2. **Drag in an impaired child's transcript** (impaired_1_age62mo.cha). The result is ELEVATED, sentence length below the 10th percentile, and the dot sits low on the growth chart. Say: "Neither child was ever used to train the model."
3. **Let the judge play.** Open "Type what the child said," hand them the keyboard, and have them type a few short sentences a 5-year-old might say. Judges remember what they touched.
4. **Recording: the judge reads a script.** Set the age to 6 years 0 months, open the Record tab, and open "No child here? Read a demo script aloud." Have the judge read Script A (on track; not flagged), then Script B (short, simple sentences; flagged, about the 10th percentile), pausing briefly after each sentence. Say: "Same voice both times. It measures what is said, not how it sounds." Don't let them just talk normally: adult sentences are about 15 words long and the demo will correctly refuse to screen them. Keep a pre-recorded clip of each script on the laptop in case the hall is too loud.

**Before judges arrive:**
- Open the web demo and run one recording once, so the speech model is already downloaded and cached.
- Do not count on internet. Everything has to work offline.
- Charge the laptop. Many fairs don't give power for laptops.

**Backups, in order:**
1. The local version (no internet needed): `.venv/bin/python src/demo_server.py`, then open http://localhost:5050
2. A screen recording of the demo, saved on the laptop.

**Display rule:** don't put the web address or a QR code on the board. ISEF bans URLs and QR codes on displays. Show the demo on the laptop instead.
