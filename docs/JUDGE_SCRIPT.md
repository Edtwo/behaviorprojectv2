# Judge script

> # ⚠️ AI NOTICE
> ## An AI, Claude (Anthropic), wrote this script in December 2026. It also wrote the analysis code, the web page, the graphs and the draft text on the board.
> ISEF lets AI write code and graphs if you say so. It does not let AI write your poster, abstract, plan or conclusions, and what you present must be in your own words. Use this to practice, then say it your own way.
>
> **If a judge asks about AI, tell them straight away.** Question 1 below.

**A** and **B** are the two of you. Swap if you like. It runs about 3 and a half minutes at a normal pace. In a hurry? Skip the panel 6 part and the 2025 review. Words in *(brackets)* are things to do, not say.

---

## The pitch

**A:** *(point to the title)* Hi, I'm ___, and this is ___. Picture a classroom of thirty kids. About two of them have a language disorder called DLD. Learning and using language is hard for them. In one US study, only 29 percent of kindergartners who had it had parents who'd been told. That's fewer than 1 in 3.

**B:** *(panel 1)* Finding it usually takes a specialist, one child at a time. So we asked: could a computer do the first check, just from a child telling a story?

**B:** *(panel 2)* Here's how our first version works. A child tells a story from pictures. The computer looks at how long the sentences are and how many different words they use. Then it compares that child with other kids of about the same age. If the score crosses this line, it says: take a closer look. It isn't a diagnosis. It's a way to know who to check first.

**A:** *(panel 4)* So does it work? We gave that first version 290 real recordings of Canadian children, and nobody typed a word. We set our pass mark before we looked, 0.75. It scored 0.88. So if you pick one child with DLD and one without, it puts them in the right order 88 percent of the time. And here's our favorite part. We also tried a copy that had only ever learned from American kids. On those same Canadian recordings, it got 0.88 too.

**B:** *(panel 6)* But going to a new place also taught us something. The line we set in Canada caught only 30 percent of new American kids with a language problem. When we set the line with 60 local kids, that went up to 57. It's like a growth chart. You need one that fits the children in front of you.

**A:** *(panel 5, then the "runned" chart in panel 2)* So we built a second version, with a new measure we call word surprise. A small language model reads the story and scores how unexpected each word is. "Ran" scores 4. "Runned" scores 10. In all three of our English groups, kids with a language problem had more surprising stories on average.

**B:** *(panel 5)* This one is still in practice runs. With more than 1,400 children in Canada and the US, word surprise raised the score in all three groups. For those new American kids, the same setup caught 55 percent without it and 70 percent with it, and it flagged about the same number of typical kids.

**A:** And it doesn't need any diagnosed kids to set up. It needs about 60 typical ones. That's something a school could collect. It can all run on one laptop, so a child's words never have to leave the school.

**B:** A 2025 review said that getting these tools to work in new places is one of the field's main challenges. That's what we went after. We wrote our pass marks down first, and the board shows the hits and the misses.

**A:** *(panel 10)* Next, we lock version two and test it once, in English, on children it has never seen. We've asked a lab in Australia for stories. The goal is simple: a child tells a story, and a school knows sooner who needs help.

**A:** Would you like to see it run, or is there something you want to dig into?

### Two lines worth adding

You said limits can wait for questions, so these aren't in the pitch. The feedback you got says to say them, and I agree. The board shows both in big print, so a judge will likely see them anyway, and it sounds better coming from you. They take about 15 seconds.

- *After the 0.88 part:* "It didn't win everywhere. On new American kids it got 0.74, just under our mark, and Dutch got 0.72. Of the 24 rules we wrote, 5 passed."
- *After the 70 percent part:* "It also has a problem we have to fix. It wrongly flags more typical Black children, so nobody should use it yet."

---

## The demo (30 seconds, if they say yes)

**B:** This page runs our earlier version, without word surprise. *(Open "Set up for your community", press "Try it with 60 example children", then type three short made-up stories.)* These 60 are examples. I'll type a story a child might tell. Here's where that child lands. When I close the page, the stories are gone.

## If you only get 20 seconds

About 2 kids in every classroom have a language disorder, and many families haven't been told. We built a first check that needs only a story and a laptop. Our first version scored 0.88 on 290 real recordings, even when it had only learned from American kids. Our second version adds a new measure, and in practice runs it raised the score in all three English groups we tried.

---

## If they ask

Answer first, then stop talking. One or two sentences is enough.

**1. Did you use AI? Who wrote the code?**
Yes. An AI called Claude wrote the analysis code, the web page and the graphs. It's cited on the board and we have a log. What we did ourselves was ___.
*(This may be the most important answer in the whole script, and a weak one could cost you the award. Only fill in things you really did. See "Before the fair" at the bottom.)*

**2. Is word surprise proven?**
Not yet. Those were practice runs on children we'd already used, and we picked that version after seeing the scores. We also haven't tried it on recordings yet. The one-time test on new children comes next.

**3. How did it do on brand new children?**
Our first version scored 0.74 on 403 new US children, and our mark was 0.75. So it missed by 0.01. The range is 0.66 to 0.81. If you also count the in-between children, it's 0.70.

**4. How many of your tests passed?**
5 of 24. We wrote each rule first, and the binder has all of them. The 5 are the recordings, for version one and for a copy set up on 60 typical kids, two tests showing the story itself changes who gets flagged, and one showing flags stay even across ages. The failures told us what to fix, like setting the line locally.

**5. Is it fair to every child?**
Not yet. With word surprise it wrongly flagged 42 percent of typical Black children in one US group and 28 percent in the other, against 17 and 19 percent of white children. It also got a bit worse than before. It may be partly dialect, but we haven't shown that. Nobody should use it until that's fixed.

**6. Does it work in other languages?**
We haven't shown that. Dutch scored 0.72 and Russian 0.60, and both missed 0.75. So it gives no flag outside English. Word surprise only works in English right now.

**7. What happens if you screen 100 kids?**
In our US practice numbers, about 7 have it. It would catch 5 and miss 2, and it would also flag about 26 others. So most flags aren't DLD, and a specialist checks each one.

**8. Is that good enough?**
The usual goal is to catch 80 percent. In practice runs we caught 85 in Canada, 72 in one US group and 70 in the other. So we're not there yet everywhere.

**9. Were the recordings from new children?**
Not from a new place. They're from the same Canadian lab the tool learned from, but no version ever judged a child it had learned from. That's why the American copy matters: it had never seen any child from that lab, and it also got 0.88. We planned that check before the run, but it didn't have its own pass mark.

**10. Why did recordings beat typed stories, 0.88 to 0.82?**
We're not sure. The computer ends sentences at pauses, and kids with DLD paused more. The sound also differed a little between groups, so we don't say it beats a person.

**11. What's new here?**
Comparing kids to local kids is old, and computers have been used to spot this before, by Gabani's team for example. What we add is testing it across places, with rules set first, and a version that needs only 60 typical local children.

**12. Why 60?**
It was the smallest size we tried where 9 in 10 groups landed within 10 points of our 20 percent aim, in Canada and both US groups. We picked it from these children, so it needs a new test.

**13. Panel 6 says 57 percent and panel 5 says 55. Which is it?**
Both. 57 is our first version, which learned in Canada, with a local line. 55 is a tool set up only on the 60 local children, without word surprise. Adding word surprise takes that one to 70.

**14. What does 0.88 mean?**
Pick one child with DLD and one without. 88 percent of the time, the one with DLD gets the worse score. A coin flip would be 0.50.

**15. Where did the children come from?**
Shared research archives called TalkBank and LDbase. We never met or recorded any of them.

**16. Were the new US children diagnosed?**
Not by a clinic. They had a low language test score plus a school plan or a parent's concern. That's why we say "language problem" for them, not DLD.

**17. Has a school used it?**
No. We'd need approval first.

**18. What's the biggest weakness?**
Two things. The new version hasn't had its one-time test, and it isn't fair to Black children yet. Those are our next two jobs.

**19. What language will the next test be in, and with whose children?**
English, because version two only works in English. We asked a lab in Australia that has stories from 129 typical children and 91 with DLD, and we're waiting to hear back. We also asked labs in Belgium, Germany and Switzerland, but that's for later versions in Dutch and German. *(Change this if anyone replies.)*

**20. Does sentence length do most of the work?**
A lot of it. On its own it scored 0.69, 0.80 and 0.82. Version two scored 0.80, 0.84 and 0.90. That's 0.07 better on average, but only 0.04 better in our first US lab. The board shows them side by side.

**21. Could the language model have read these stories before?**
It's possible, because some of these transcripts are public. It wouldn't have known which kids had a disorder. The test on new, private stories would settle that.

---

## Keep these words in

Judges will read the board while you talk, so the script has to match it.

- **0.88 is version one.** Never say it next to word surprise. Version two hasn't been tried on recordings.
- **55 to 70 is the fair comparison** for word surprise. Don't say 57 to 70. Those are two different setups.
- Say **"practice runs"** for word surprise. The board says it too.
- Say **"language problem"** for the new US children, and **"DLD"** for Canada.
- Don't say it works in any language, passed on new children, diagnoses anyone, beats a specialist, or is the first ever.

## Before the fair: things that give you a real answer to question 1

Pick some, do them, and keep dated notes. Only say the ones you did.

- Score two children by hand and check the tool gets the same answer (`docs/HAND_CHECK.md`, about 45 minutes).
- Rebuild the first version yourselves without AI. It's three numbers per child and a simple formula.
- Read Lammert 2025, Ortiz 2026 and Gabani 2011, and write half a page on each.
- Write the title, question, abstract, plan and board text from a blank page. ISEF requires this one.
- Export the AI log and read it (`scripts/export_ai_log.py`).

---

Numbers come from `results/simple_version.csv`, `results/enni_audio.csv`, `results/fresh_us.csv` and `docs/EVERY_TEST.md`. The review is Lammert et al., 2025, [doi 10.1044/2024_JSLHR-24-00515](https://doi.org/10.1044/2024_JSLHR-24-00515). Read it before you quote it.
