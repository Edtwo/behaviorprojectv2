# Judge script

> # ⚠️ AI NOTICE
> ## An AI, Claude (Anthropic), wrote this script in December 2026. It also wrote the analysis code, the web page, the graphs and the draft text on the board.
> ISEF lets AI write code and graphs if you say so. It does not let AI write your poster, abstract, plan or conclusions, and what you present must be in your own words. Use this to practice, then say it your own way.
>
> **If a judge asks about AI, tell them straight away.** Question 1 below.

**A** and **B** are the two of you. Swap if you like. It runs about 3 and a half minutes at a normal pace. In a hurry? Skip the panel 4 and panel 6 parts, which gets you under 3. Words in *(brackets)* are things to do, not say.

---

## The pitch

**A:** *(point to the title)* Hi, I'm ___, and this is ___. Picture a classroom of thirty kids. About two of them have a language disorder called DLD. Learning and using language is hard for them. In one US study, only 29 percent of kindergartners who had it had parents who'd been told. That's fewer than 1 in 3.

**B:** *(panel 1)* Finding it usually takes a specialist, one child at a time. So we asked: could a computer do the first check, just from a child telling a story?

**B:** *(panel 2)* Here's how it works. A child tells a story from pictures. The computer looks at how long the sentences are, how many different words they use, and our newest measure, which we call word surprise. A small language model reads the story and scores how unexpected each word is. "Ran" scores 4. "Runned" scores 10. Kids with DLD had more surprising stories on average.

**A:** Then it compares that child with typical kids of about the same age. If the score crosses this line, it says: take a closer look. It isn't a diagnosis. It's a way to know who to check first. And it can all run on one laptop, so a child's words never have to leave the school.

**A:** *(panel 7)* So does it work? We gave it 290 real recordings of Canadian children, and nobody typed a word. We set our pass mark first, 0.75. It scored 0.88. So if you pick one child with DLD and one without, it puts them in the right order 88 percent of the time. It caught 84 percent of the kids with DLD, and flagged 23 percent of typical kids.

**B:** *(panel 6)* Then we took it to a new place, and that taught us something. The line we set in Canada caught only 30 percent of American kids with a language problem. When we set the line with 60 local kids, that went up to 57. It's like a growth chart. You need one that fits the children in front of you.

**A:** *(panel 5)* Then we made it better by adding word surprise. In practice runs with more than 1,400 children in Canada and the US, the score went up in all three groups. In that same American group, it caught 70 percent, and it flagged about the same number of typical kids.

**B:** And this is the part we like most. This version doesn't need any diagnosed kids to set up. It needs about 60 typical ones. That's something a school could collect.

**B:** *(panel 4)* A 2025 review said that getting these tools to work in new places is one of the field's main challenges. That's what we went after. We set pass marks before we looked, and the board shows the hits and the misses.

**A:** *(panel 10)* Next, we lock this version and test it once on children it has never seen. We've already written to labs in Belgium, Germany and Switzerland. The goal is simple: a child tells a story, and a school knows sooner who needs help.

**A:** Would you like to see it run, or is there something you want to dig into?

---

## The demo (30 seconds, if they say yes)

**B:** This page runs our earlier version, without word surprise. *(Open "Set up for your community", press "Try it with 60 example children", then type three short made-up stories.)* These 60 are examples. I'll type a story a child might tell. Here's where that child lands. When I close the page, the stories are gone.

## If you only get 20 seconds

About 2 kids in every classroom have a language disorder, and many families haven't been told. We built a first check that needs only a story and a laptop. It scored 0.88 on 290 real recordings, and in practice runs our newest measure raised the score in all three English groups we tried.

---

## If they ask

Answer first, then stop talking. One or two sentences is enough.

**1. Did you use AI? Who wrote the code?**
Yes. An AI called Claude wrote the analysis code, the web page and the graphs. It's cited on the board and we have a log. What we did ourselves was ___. *(Fill this in only with things you really did. Each of you needs your own answer. Export the log first: `scripts/export_ai_log.py`.)*

**2. Is word surprise proven?**
Not yet. Those were practice runs on children we'd already used, and we picked that version after seeing the scores. A larger version did meet a rule we wrote first: it had to gain 0.03 and it gained 0.07. We also haven't tried it on recordings yet. The one-time test on new children comes next.

**3. How did it do on brand new children?**
Our first version scored 0.74 on 403 new US children, and our mark was 0.75. So it missed by 0.01. The range is 0.66 to 0.81. If you also count the in-between children, it's 0.70.

**4. How many of your tests passed?**
5 of 24. We wrote each rule first, and the binder has all of them. The 5 are the recordings, for two versions of the tool, two tests showing the story itself changes who gets flagged, and one showing flags stay even across ages. The failures told us what to fix, like setting the line locally.

**5. Is it fair to every child?**
Not yet. With word surprise it wrongly flagged 42 percent of typical Black children in one US group and 28 percent in the other, against 17 and 19 percent of white children. It also got a bit worse than before. It may be partly dialect, but we haven't shown that. Nobody should use it until that's fixed.

**6. Does it work in other languages?**
We haven't shown that. Dutch scored 0.72 and Russian 0.60, and both missed 0.75. So it gives no flag outside English.

**7. What happens if you screen 100 kids?**
In our US practice numbers, about 7 have it. It would catch 5 and miss 2, and it would also flag about 26 others. So most flags aren't DLD, and a specialist checks each one.

**8. Is that good enough?**
The usual goal is to catch 80 percent. In practice runs we caught 85 in Canada, 72 in one US group and 70 in the other. So we're not there yet everywhere.

**9. Were the recordings from new children?**
No. They're from the same Canadian lab the tool learned from, but no version ever judged a child it had learned from. A version that learned only from American kids also got 0.88.

**10. Why did recordings beat typed stories, 0.88 to 0.82?**
We're not sure. The computer ends sentences at pauses, and kids with DLD paused more. The sound also differed a little between groups, so we don't say it beats a person.

**11. What's new here?**
Comparing kids to local kids is old, and computers have been used to spot this before, by Gabani's team for example. What we add is testing it across places, with rules set first, and a version that needs only 60 typical local children.

**12. Why 60?**
It was the smallest size we tried where 9 in 10 groups landed within 10 points of our 20 percent aim in all three places. We picked it from these children, so it needs a new test.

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

---

## Keep these words in

Judges will read the board while you talk, so the script has to match it.

- Say **"practice runs"** for word surprise. The board says it too.
- Say **"language problem"** for the new US children, and **"DLD"** for Canada.
- Don't say it works in any language, passed on new children, diagnoses anyone, beats a specialist, or is the first ever.

Numbers come from `results/simple_version.csv`, `results/enni_audio.csv`, `results/fresh_us.csv` and `docs/EVERY_TEST.md`. The review is Lammert et al., 2025, [doi 10.1044/2024_JSLHR-24-00515](https://doi.org/10.1044/2024_JSLHR-24-00515). Read it before you quote it.
