# FirstWords: the pitch

> **Updated 2026-12-22 for the self-setup tool.** Practice material written by Claude (AI). Say it in your own words and
> log it with your other AI use. Every number is in `results/story_screen_setup.csv`, `results/story_screen_followup.csv`, `results/story_screen_followup2.csv` or `results/story_screen_russian.csv`.
> The tool now asks for **three stories**, so the Canada numbers are 0.84, 75% and 21%. The older 0.86, 80% and 23% came from
> children who told six stories. Do not mix the two sets.

Shape: **problem, what broke, our question, the tool (demo), what held, what failed, who it is unfair to, next.**

## 20 seconds (hallway)
- About 7 in 100 children have a language disorder, and many are never identified.
- We built a free story screen a school could set up with about 60 typical children, no diagnosed children needed.
- In English it came close to a screen trained on diagnosed children. In Russian it failed, so it gives no flag there.

## About 2 minutes, with the laptop
- **Student A:** Hi, thanks for coming over! I'm A, this is B. About 7 in 100 kids have something called Developmental Language Disorder, so around two in every classroom. You can't see it, and in one big US study only 29% of the parents had ever been told something was wrong. We built a free screen that could point those kids out early. Our first version learned from kids who were already diagnosed. In Canada, where it was built, it caught 9 in 10, but it also flagged about a third of typical kids. In the US it caught only 58%. So every new place would need its own group of diagnosed kids, and that's exactly what a school doesn't have. So our question was: can a school set it up with only typical kids, and where does that stop working?
- **Student B:** It works like a growth chart. About 60 typical kids tell the same three picture stories. The computer finds the usual sentence length and word variety for each age. Then a new child tells those stories, and if they score lower than about 4 in 5 typical kids, they get flagged to see a specialist. It's not a diagnosis. Comparing kids to local kids isn't a new idea. What we tested is whether a school could do it alone, with this few kids, and exactly where it breaks. You can try it here. These are 60 example kids. I'll type in three made-up stories, and here's where the child lands on the chart. It can record too, but we haven't tested this screen on recordings yet, so it says so. Nothing leaves this laptop.
- **Student A:** To test it, we set it up over and over with different groups of 60, and only scored kids who weren't in the group. If you pick one kid with the disorder and one without, it puts them in the right order 84% of the time in Canada, the same as the version trained on diagnosed kids. In the US it's 79%, a little worse than 83%. Any one school's 60 kids will move the flag line, though: we saw anywhere from about 11% to 35% of typical kids flagged. In real life that means: out of 100 American kids, about 7 have the disorder. We'd flag 5 of them and miss 2, and we'd also flag 21 typical kids. So a flag means look closer, nothing more. Then we tried to break it. We locked the plan and the code in public, and ran it one time on Russian. We needed 0.75 and got 0.60, so it failed. Dutch missed too, but that test was too small to settle it. So the page won't give a flag in other languages.
- **Student B:** It's also not fair to everyone yet. It flagged 34% of typical Black kids and 19% of white kids. We tried setting it up with Black kids only. That cut the false flags from 39% to 24%, but it also found fewer kids with the disorder, 51% instead of 67%. So local setup moved the line, but it didn't make the screen better at telling those kids apart. And those are small groups. Our first version sorted real recordings as well as typed stories. Testing the new one that way is next on our list.
- **Student A:** So the takeaway is: in English, a school might only need 60 typical kids to set up a first screen, but you can't assume it works in the next language. We used public data, we wrote the research plan, and an AI, Claude, wrote the analysis code. No school has used it yet. That's next. What would you like to dig into?

## Lines for the new tool
- **"Is it as good as the trained one?"** Same in Canada (0.84 and 0.83). A little worse in the USA (0.79 vs 0.83, and that gap is clear). Never say "as good everywhere".
- **"What does a flag mean?"** In 100 American children about 7 have the disorder. The tool flags 5 and misses 2, and also flags about 21 typical children. So just under 1 in 5 flags is a child with the disorder. When it does not flag a child, that is right about 97% of the time, but 93% of children are typical to begin with.
- **"How many does it catch?"** 75% of impaired children in Canada and 65% in the USA, while flagging 21% and 23% of typical children.
- **"Why three stories?"** One story caught 62% in Canada, two caught 68%, three caught 75%. In the USA more stories helped less (59%, 63%, 63%). A child's two single stories agree only weakly (0.40 and 0.37).
- **"Do you need both measures?"** Honestly, sentence length does most of the work (0.82 in Canada, 0.81 in the USA by itself). Adding word variety was not clearly better in either country.
- **"Can you fix the race gap by setting it up locally?"** Partly, with a cost. Set up with 30 Black children instead of 30 white children, it flagged 24% of typical Black children instead of 39%, but found 51% of those with the disorder instead of 67%. Sorting did not improve (0.70, then 0.67) and is below our own 0.75 mark either way, so it mostly moved the line. Small groups (40 and 26), so not settled.
- **"What if some of your 60 have the disorder and nobody knows?"** We tried it: 4 hidden children in the 60 (about what 7 in 100 would give). It then found about 4 fewer in 100 impaired children in Canada and 2 fewer in the USA. The sorting did not change.
- **"Compare them at the same false flags."** Both set to flag 20% of typical children: Canada 75% and 76% caught. USA 63% against 70%, a gap we cannot call certain (from 15 points worse to 3 better).
- **"Where did 60 typical children come from in Russian, when you tested 40?"** From 96 other typical children, typed by other people. In Dutch, from 94, and nobody in the 60 is ever scored.
- **"Is that what your 60 children guarantee?"** No. The line moves with who is in the 60: with three stories, 9 in 10 groups flagged between 11% and 32% in Canada and between 14% and 35% in the USA. More than 60 barely helps.
- **"Why not just use one setup for everyone?"** We checked. With the American setup, 57% of typical Canadian children were flagged instead of 22%. With the Canadian setup, only 39% of American children with DLD were found instead of 66%. The sorting barely changed (0.81 vs 0.82, and 0.80 vs 0.79), so local setup fixes the cutoff, not the ranking. The stories and labs also differ, so it is not only the country. We checked this after the main tests, on children we had already used (ages 5 to 9).
- **"Why did Russian fail?"** We do not know for sure. Sentence length, which does most of the work in English (0.82 and 0.81 alone), was close to a coin flip in Russian (0.55). The screen trained on English diagnosed children failed just as badly (0.61), so it is probably what is measured, not how it was set up. It was not the age range: ages 7 to 8 alone still work in English (0.85 and 0.81).
- **"Will you fix Russian and run it again?"** No. We said one run. A new version would need new children.
- **"What is new?"** Local norms are how standard tests work, and detecting this disorder by computer is not new. What we add is setting it up from a small typical group, checking that against a trained screen, and testing it once in another language under a locked plan.
- **"Is it fair?"** Not yet. It wrongly flagged 34% of typical Black children and 19% of white children in the USA, and 53% of typical bilingual children against 21% of Russian-only children. The page says so.
- **"Has it helped anyone?"** Not yet. Nobody has used it. That needs approval first.
- **"Does it work on recordings?"** Our first screen did (0.88 vs 0.82 typed). The new one has not been tested on recordings unless you have run `src/ext_story_screen_audio.py`.

---

## Older lines, about the first screen (trained on diagnosed children)

> Say "our first screen" whenever you use one of these.

- **"Did you pick the cutoff on your test data?"** No. We choose it inside the training folds only, then apply it to children the model never saw: still 91% caught, 64% of typical children cleared.
- **"Your outside lab only caught about 60%."** At the original cutoff, yes; the ranking transfers (0.80) but every population needs its own reference point, like growth charts built for different countries. With 30 typical local kids it catches about 80%.
- **"How accurate is the language age?"** Across childhood the measures track age closely (r = 0.90), but for one 4-to-10-year-old it's only good to about a year, so the screen leads with the growth-chart percentile and treats language age as a rough guide.
- **"Isn't AUC 0.86 just okay?"** It's measured on children the model never saw, with confidence intervals. It held up on other labs' kids without retraining. A lot of high numbers you'll see at a fair come from testing on training data.
- **"Why not deep learning?"** We tested a 3,000-feature text model. It wasn't more accurate (0.82 vs 0.86), and a clinician can't see why it flags a child. Ours can.
- **"Does the recording version work on real kids?"** For school-age children in a quiet room, yes. (Facts only; say it in your own words.) 290 ENNI recordings, 54 impaired children, test planned before we heard them: 0.88 with nobody helping vs 0.82 from typed transcripts of the same children. Say "as well as", never "better than a person". Credit Ortiz et al. (2026), who did similar work on what looks like the same recordings. The demo uses a smaller recognizer, so this was not a test of the demo. For toddlers at home, only partly: we ran it on real home recordings of five 2½-year-olds that came with human transcripts. The speech recognizer gets most toddler words wrong, but our screen doesn't need the exact words, just how long the sentences are and how varied the vocabulary is. On the child's own speech, the estimated language age landed within about 4 months of the human-transcript answer. On the full raw recording with parents talking, it came out about 12 months too old, because it counted the parents' sentences as the child's. So we built a voice filter from the speech model's own internals that tells a child's voice from an adult's. Tested on families it never trained on, it brought that error from about 12 months down to about 4, close to the child-only result. It doesn't fix short clips yet. It's in our offline backup demo as an experimental switch, not in the web demo. It's still a prototype. (Only 5 typical children at one age, so we call this encouraging, not proven.)
- **"Why not just use a better speech model?"** We tested that. The largest Whisper model got fewer words wrong (84% vs 95% error) and brought the language-age estimate on the child's own speech from about 4 months off to about 3. But on raw home recordings it was still about 10 months too old for every child, because the parents' sentences are still counted. So word accuracy isn't the bottleneck; separating the child's voice from the parent's is. The demo keeps the small model because it runs fast in a browser.
- **"Does it work on toddlers, or just school-age kids?"** We trained on 4-10 year olds, then tested on 130 children from the Ellis Weismer study, with no retraining. At 2½ years it separates late talkers from typical talkers at 0.92. The score drops with age (0.78 at 3½, 0.55 at 5½) because many late talkers catch up, which is what the research literature says happens.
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

**Use the web demo on the laptop, in this order (about 60 seconds):**
1. **Drag in a typical child's transcript** (demo/transcripts/typical_1_age103mo.cha). The result is not elevated: 78th percentile for sentence length.
2. **Drag in an impaired child's transcript** (impaired_1_age62mo.cha). The result is ELEVATED, sentence length below the 10th percentile, and the dot sits low on the growth chart. Say: "Neither child was ever used to train the model."
3. **Let the judge play.** Open "Type what the child said," hand them the keyboard, and have them type a few short sentences a 5-year-old might say. Judges remember what they touched.
4. **Recording: the judge reads a script.** Set the age to 6 years 0 months, open the Record tab, and open "No child here? Read a demo script aloud." Have the judge read Script A (on track; not flagged), then Script B (short, simple sentences; flagged, about the 10th percentile), pausing briefly after each sentence. Say: "Same voice both times. It measures what is said, not how it sounds." Don't let them just talk normally: adult sentences are about 15 words long and the demo will correctly refuse to screen them. Keep a pre-recorded clip of each script on the laptop in case the hall is too loud.

**Before judges arrive:**
- Open the web demo and run one recording once, so the speech model is already downloaded and cached.
- Bring a phone hotspot; fair Wi-Fi is unreliable. ISEF says you must supply your own internet if you need it.
- Charge the laptop. Many fairs don't give power for laptops.

**Backups, in order:**
1. The local version (no internet needed): `.venv/bin/python src/demo_server.py`, then open http://localhost:5050
2. The pre-made reports in demo/reports/: open any .html file in a browser.

**Display rule:** don't put the web address or a QR code on the board. ISEF bans URLs and QR codes on displays. Show the demo on the laptop instead.
