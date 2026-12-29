# Judge script

> # ⚠️ AI NOTICE
> ## An AI, Claude (Anthropic), wrote this script in December 2026. It also wrote the analysis code, the web page, the graphs and the draft text on the board.
> ISEF lets AI write code and graphs if you say so. It does not let AI write your poster, abstract, plan or conclusions, and what you present must be in your own words. Use this to practice, then say it your own way.
>
> **If a judge asks about AI, tell them straight away.** Question 1 below.

**A** and **B** are the two of you. Swap if you like. It runs about 4 minutes at a normal pace. Words in *(brackets)* are things to do, not say. It follows the **new** board, Canva page 7 (same as `docs/board_draft/board.png`), not page 5 or 6.

---

## The pitch

**A:** *(point to the title)* Hi, I'm ___, and this is ___. Picture a classroom of thirty kids. About two of them have a language disorder called DLD. Learning and using language is hard for them. In one US study, fewer than 1 in 3 kindergartners who had it had parents who'd been told.

**B:** *(panel 1)* A child's stories can show it, but checking them by hand takes a lot of time. So we asked: could a computer do the first check, just from a child telling a story?

**B:** *(panel 2)* Here's our idea. When you hear "then he," you expect "ran." If a child says "runned," that's a surprise. So a language model reads the story and scores how unexpected each word is. "Ran" scores 4. "Runned" scores 10. We call that word surprise. We add it to two older measures, sentence length and word variety, and compare the child with 60 typical kids, allowing for age.

**A:** *(panel 4)* And it helped in all three groups we tried in our practice runs, two American and one Canadian. In one American group it went from catching 55 percent of the kids with a language problem to 70 percent, without flagging more typical kids. Then we checked why. Counting rare words instead barely helped. And when we shuffled each child's words, the gain was gone. Same words, wrong order. So the order matters.

**B:** *(panel 5)* But typing stories is slow, so we gave it 290 real recordings, and nobody typed a word. It scored 0.92. So if you pick one child with DLD and one without, it puts them in the right order 92 percent of the time. But mishearing alone scores 0.90, so we don't fully trust that number. When people typed those same stories, it still got 0.89. We set two pass marks before we looked, and it passed both. But we'd used these children before, and across the whole project we've passed 7 of our 26 rules. It also stops listening once it's sure. In practice runs it needed about 4 minutes instead of 9, and gave the same answer 99 percent of the time.

**A:** *(panel 6)* And a school wouldn't need any diagnosed kids to set it up, just about 60 typical ones. That matters, because a flag line doesn't travel. With our earlier version, a line set in Canada caught only 30 percent of the American kids with a problem. A line set on 60 local kids caught 57. It's like a growth chart. You need one that fits the children in front of you.

**B:** *(panel 7)* So what does a flag mean? It means "look closer." It's never a diagnosis. Out of 100 American kids, about 7 have a problem, and in our practice numbers it catches 5 of them. *(Point to the dark gray figures.)* It also flags 26 others, so a specialist always checks. We asked a speech therapist here in Allen which mistake worries them more, and they said missing a child. A school could pick a more careful line. In this group that only takes it from 70 percent caught to 73. In our other American group it goes from 72 to 84. But it also flags more typical Black children.

**A:** *(panel 8)* Here's what we're working on next. We want to test it on brand new children, and our pass mark is already set. We also need to fix two things. It mishears kids with DLD more often. And it flags too many typical Black children, and adding word surprise made that gap wider.

**B:** *(panel 9)* It's free and it runs on one laptop, so a child's words never have to leave the school. The goal is simple: a child tells a short story, and a school knows sooner who needs help.

**B:** Would you like to see it run, or is there something you want to dig into?

---

## The demo (about 45 seconds, if they say yes)

**Before the judges come:** open Terminal in the project folder, type `.venv/bin/python src/demo_v2.py`, wait for "Ready", and open http://localhost:5052. It only works on Mihir's laptop, and it needs no internet. ISEF doesn't allow internet at your booth without asking first, so use this one and not the web link. Ask the Dallas fair about its own rule.

1. **B:** This is running live, right on this laptop. *(Press "He ran", then "He runned".)* I only changed one word. See it jump?
2. *(Press "Shuffle the words".)* Same words, random order, and the average goes up. So it isn't just counting words. It's using the order.
3. *(Press "Very short sentences", then "Check this story".)* It says "worth a closer look," and it was sure after 54 words, so it stopped there. *(Point to "To bring to a speech therapist".)* These questions came from a real speech therapist. We asked what they'd want to know.
4. *(Press "A close call", then check.)* This one's near the line, so it kept listening until word 155. Want to type your own?

**If a judge types a story full of mistakes and gets "No flag":** "It scores how unexpected a word is, not whether it's wrong. New story words can be red too. Then it averages three things, and the long sentences outweighed the mistakes. That's a real limit, and it's one reason a specialist still has to check."

**If a judge asks why the page says it flags 30 in 100 typical kids and the board says 21 to 22:** "The laptop uses one group of 60 kids, and that group turned out strict. The board's number is the average over 2,000 random groups of 60. One group can land anywhere from about 10 to 35."

**Try it yourselves before the fair:** turn the Wi-Fi off, start it the way it says above, and type a few of your own stories. Write down the date and what happened.

**The web link** (https://web-pearl-sigma-14.vercel.app) shows the same examples with saved answers, because the language model is too big for a web page. Good for sharing before the fair. It isn't live, so don't say it is. Our earlier version is linked at the bottom, and you can type into that one.

## If you only get 20 seconds

About 2 kids in every classroom have a language disorder, and many families haven't been told. We built a first check that needs only a story and a laptop. Our idea is to score how unexpected each word is. That helped in all three groups we tried, and it scored 0.92 on 290 real recordings. Mishearing may explain part of that, but it still got 0.89 when people typed those stories. A new school would need about 60 typical kids to set it up, and no diagnosed ones. Next we're testing it on brand new children.

---

## If they ask

The pitch leads with what works and says the main catches once. The rest of the details wait here. **If a judge asks about one, give the real number straight away.** They can see panel 8, so dodging it looks worse than the number does. Answer first, then stop talking. One or two sentences is enough.

**1. Did you use AI? Who wrote the code?**
Yes. An AI called Claude wrote the analysis code, the web page and the graphs. It's cited on the board and we have a log. What we did ourselves was ___.
*(This may be the most important answer in the whole script, and a weak one could cost you the award. Only fill in things you really did. See "Before the fair" at the bottom.)*

**2. Is word surprise proven?**
Not on new children yet. The typed runs were practice, and we picked that version after seeing the scores. It then passed two rules on real recordings, but those children had been used before too. The one-time test on new children comes next.

**3. How did it do on brand new children?**
Our earlier version scored 0.74 on 403 new US children, and our mark was 0.75. That's our second US group. So it missed by 0.01. The range is 0.66 to 0.81. If you also count the in-between children, it's 0.70.

**4. How many of your tests passed?**
7 of 26. We wrote each rule first, and the binder has all of them. Four of the 7 use the same recordings, so they aren't four separate proofs: our earlier version, a copy set up on 60 typical kids, and two for the version with word surprise. Two more show the story itself changes who gets flagged, and one shows flags stay even across ages. The failures told us what to fix, like setting the line locally.

**5. Is it fair to every child?**
Not yet. With word surprise it wrongly flagged 42 percent of typical Black children in one US group and 28 percent in the other, against 17 and 19 percent of white children. It also got a bit worse than before. Dialect could be a small part of it. We rewrote typical kids' stories using four forms of dialect grammar every time they could fit, which is more than anyone really does. In the first US lab, false flags went up 5 points. The gap there is 25 points, so those four forms don't explain most of it. We also tried several fixes and none worked. Most of the gap in that lab was there before we added word surprise. Nobody should use it until that's fixed. We've asked a lab in Louisiana that studies African American English for help.

**6. Does it work in other languages?**
We haven't shown that. Dutch scored 0.72 and Russian 0.60, and both missed 0.75. So it gives no flag outside English. Word surprise only works in English right now.

**7. What happens if you screen 100 kids?**
In our US practice numbers, about 7 have it. It would catch 5 and miss 2, and it would also flag about 26 others. So most flags aren't DLD, and a specialist checks each one. *(If they ask why 26 is more than 2 in 10: the "others" include kids in the middle, who had a low score or a school plan or a worried parent, but not both parts of our rule.)*

**8. Is that good enough?**
The usual goal is to catch 80 percent. In practice runs we caught 85 in Canada, 72 in one US group and 70 in the other. So we're not there yet everywhere.

**9. Were the recordings from new children?**
No. They're 276 of the same 360 Canadian children, from the lab our earlier version learned from. No version ever judged a child it had learned from: we split the kids into five groups, and each group was judged by a copy that learned from the other four. But we picked word surprise after seeing scores on that group, so the 0.92 isn't a fully fresh test. A copy of our earlier version that learned only from American kids had never seen any child from that lab, and it got 0.88. We planned that check before the run, but it didn't have its own pass mark.

**10. Why did recordings beat typed stories, 0.92 to 0.90?**
They aren't exactly the same kids. From those same stories typed by people it's 0.89, so the difference is small. Some of it may be the computer mishearing kids with DLD more. It also ends sentences at pauses, and kids with DLD paused more. So we don't say it beats a person.

**11. What's new here?**
Comparing kids to local kids is old. Using a computer's idea of which words are likely is old too: Gabani's team did it, but they trained on children who had a problem. Ours needs only 60 typical local children, and it stops listening once it's sure. We also tested it across places, with rules set first. Other studies look for one story length that works for every child. We let it depend on the child, and we didn't find an earlier story check that does that.

**12. Why 60?**
It was the smallest size we tried where 9 in 10 groups landed within 10 points of our 20 percent aim, in Canada and both US groups. We picked it from these children, so it needs a new test.

**13. Panel 6 says 57 percent and panel 4 says 55. Which is it?**
Both. 57 is our earlier version, which learned in Canada, with a local line. 55 is a tool set up only on the 60 local children, without word surprise. Adding word surprise takes that one to 70.

**14. What does 0.92 mean?**
Pick one child with DLD and one without. 92 percent of the time, the one with DLD gets the worse score. A coin flip would be 0.50.

**15. Where did the children come from?**
Shared research archives called TalkBank and LDbase. We never met or recorded any of them.

**16. Were the children in the second US group diagnosed?**
Not by a clinic. They had a low language test score plus a school plan or a parent's concern. That's why we say "language problem" for them, not DLD.

**17. Has a school used it?**
No. We'd need approval first.

**18. What's the biggest weakness?**
Two things. Word surprise hasn't been tested on new children, and it isn't fair to Black children yet. Those are our next two jobs.

**19. What language will the next test be in, and with whose children?**
English, because word surprise only works in English. We asked a lab in Australia that has stories from 129 typical children and 91 with DLD, but their ethics approval doesn't let them share. We also asked a US team whose study had 538 children tell stories, and we're waiting to hear back. *(Updated Dec 29. Change this if they reply.)*

**20. Does sentence length do most of the work?**
A lot of it. On its own it scored 0.69, 0.80 and 0.82. With word surprise it's 0.80, 0.84 and 0.90. That's 0.07 better on average, but only 0.04 better in our first US group. On the recordings, length alone got 0.88 and ours got 0.92. The board shows all of these. *(If a judge says the chart's numbers don't average to 0.07 or 0.05: we averaged before rounding. The exact averages are 0.073 over length alone and 0.053 from adding word surprise.)*

**21. Could the language model have read these stories before?**
It's possible, because some of these transcripts are public. It wouldn't have known which kids had a disorder. The test on new, private stories would settle that.

**22. Is word surprise just counting rare words, or mistakes in typing?**
We checked. When we counted rare words instead, the score was 0.04 to 0.06 lower. When we shuffled each child's words, the whole gain disappeared. So the order of the words matters. (The shuffled test used a smaller language model. With the words in order it scores 0.80, 0.83 and 0.90, about the same as the main one.) We also looked at words that experts had marked as mistakes. They were more surprising than the same kid's other words 96 percent of the time in Canada and 71 percent in a US lab. But leaving those words out didn't change the score, so it's picking up more than mistakes.

**23. So is the 0.92 about language, or about unclear speech?**
We can't fully tell yet. It could be some of both. The computer got 33 percent of words wrong for kids with DLD and 14 percent for typical kids. Just knowing how many words it got wrong scores 0.90. From the same stories typed by people, where nothing is misheard, ours still gets 0.89, so it doesn't need the mishearing to work. But if we only compare kids who were misheard about equally often for their age, it gets 0.80, and the range is wide, 0.65 to 0.93, because only half of the kids with DLD had a match. There its lead over sentence length and word variety could be luck. We also tried it the other way: we added hiss to the typical kids' recordings, so the computer misheard them a lot too. It ended up mishearing them even more than the kids with DLD, 48 percent of words against 39. The score was 0.78, and word surprise didn't add anything there. So on recordings, its extra boost may come from mishearing. The typed stories are where we can show it helps: 0.89 with it, 0.82 without it.

**24. Would a child get the same answer twice?**
Usually. We split each child's stories in half. Both halves gave the same answer for 86 percent of kids in Canada, 77 percent in one US group and 73 percent in the other. That's a reason to use whole stories, not short bits. The close calls are the shaky ones. When the first half was clearly far from the line, the second half agreed 93, 87 and 82 percent of the time. We wanted 90 in both US groups and didn't get it, so we don't claim it.

**25. How does it know when to stop?**
It learns that from the 60 typical local children. At 50 words, 100 words and so on, we see how much their scores still change by the end of the story. If a new child is further from the line than twice that amount, more story almost never changes the answer. So it stops.

**26. Was stopping early really tested?**
It's a practice result, because we'd used these children before. Our first try stopped too soon and missed too many kids. So we picked how sure it has to be using only the Canadian typed stories, wrote the rule down, and ran it once on both US groups. It used 49 and 34 percent fewer words, with the same answer 99 percent of the time. On the Canadian recordings it caught 88 percent instead of 90.

**27. Why not just use a shorter story for everyone?**
We compared them. With the same number of words, one fixed length matched the whole story about 90 percent of the time. Stopping when sure matched 99 percent. The close calls get more time, and the clear ones get less.

**28. You picked word surprise after seeing the scores. Isn't that cheating?**
It's why we call it practice. We also checked it another way: we let two groups pick the best of 63 mixes of measures and scored that pick on the third group. It picked the same mix all three times, and that mix beat ours by 0.025. But it flagged about 5 more in every 100 typical Black children, so we didn't use it.

**29. If it says it's sure, does that mean it's right?**
No. Sure only means the rest of this story is unlikely to change the answer. The answer can still be wrong, and a different story could come out differently. That's why a specialist checks every flag.

**30. Does stopping early make it less fair?**
We checked. The gap between Black and white children moved by only 1 or 2 points: a little smaller in one US group, a little bigger in the other. So stopping early doesn't fix the problem, and it doesn't clearly make it worse.

**31. If a lab sends you new children, will it pass?**
We can't promise that. We set the pass mark at 0.78 before we got any new children, and it won't move. With a group the size of the Australian one, we worked out our chance. If those kids are as hard to sort as our second US group, it's about 7 in 10. If they're more like our first US group, it's about 19 in 20. New kids could be harder than both, which is why we need the test.

**32. Can it really run on one laptop?**
Yes. All 290 recordings were turned into words on our laptop, and both versions ran on it too. The web link only shows saved answers for made-up examples. Our earlier version there can listen to a recording, but with a smaller speech recognizer we've only tried on five toddlers, so we don't make claims about it.

**33. Why didn't it flag my story? It was full of mistakes.**
It scores how unexpected a word is, not whether it's wrong, so some mistakes don't stand out. Then it averages that with sentence length and how many different words you used, and long, varied sentences pulled it back. A real child who talks like that could be missed.

**34. What about children who speak two languages?**
Don't use it for them. In a small test on Russian stories, with an earlier setup, it flagged about half of the 29 typical bilingual children. They need their own comparison group.

**35. What are the 0.84 and 0.88 next to the 0.92?**
The 0.84 is the same tool with word surprise taken out: just sentence length and word variety. The 0.88 is sentence length on its own. So the gain over the best simple check is about 0.05, not 0.08. We checked that one afterwards, and the range was 0.02 to 0.08. Our earlier version also got 0.88 on these recordings, but it learned from kids who had DLD as well as typical kids.

**36. Hasn't someone already done this with AI?**
Yes, flagging DLD from transcripts isn't new. A 2025 ISEF project from Plano did it, and so have research teams. An older team, Gabani's, even scored how likely each word was. Here's what we add. Ours needs only 60 typical kids to set up, not kids with a diagnosis. We tested it in three groups and showed it depends on word order. And it stops listening once it's sure. *(Their 92% is accuracy, and our 0.92 is a sorting score. They aren't the same thing, so never compare them. Read [their abstract](https://abstracts.societyforscience.org/Home/FullAbstract?ProjectId=26551) before the fair.)*

**37. Did you talk to a professional?**
Yes. Nine answered our emails: two speech-language pathologists we can name, and seven language researchers. Sydney Perricone, who works at a clinic in Allen, said they'd be much more concerned about missing a child than flagging one who's fine. Elizabeth Hull, at the Shelton School, said a story check would most likely miss kids with strong dialect differences or who don't mainly speak English. The researchers told us to look at grammar and at each racial group separately, so we ran both checks. *(Don't say they tested, approved or recommended our tool. Don't name the seven: they haven't said yes. It's advice, not data.)*

**38. Why not flag more kids, so you miss fewer?**
You could. If the line lets 3 in 10 typical kids cross instead of 2 in 10, it catches 84 percent instead of 72 in our first US group, 89 instead of 85 in Canada, but only 73 instead of 70 in our second US group. The cost is more false flags, and more typical Black children flagged: 54 percent instead of 42 in the first group. These are practice numbers. Our next test keeps 2 in 10, because we locked that first.

**39. Grammar is the main sign of DLD. Why don't you measure it?**
Two researchers told us the same thing, so we tried it on our first US group. Marking verbs correctly, like "he runs" and not "he run", scored 0.65 alone. Added to sentence length and word variety, the score stayed at 0.77. The share of sentences with no errors took it from 0.77 to 0.78. Both changes could be luck, and neither made the racial gap smaller. "He run" is also normal in some dialects, so counting it as a mistake could be unfair. *(Practice, one group. The grammar was read from tags or marks in the typed stories.)*

**40. Couldn't you just move the cutoff to make it fair?**
No. A researcher who studies this told us that wouldn't fix it, because the measures may not work equally well in both groups. So we checked each group separately, using sentence length and word variety. It sorts Black children about as well as white children, 0.77 and 0.78, but it still wrongly flags 36 percent of typical Black children against 18 percent of white children. The next thing to test is sentence recall, where a child repeats sentences. None of our data has it. *(Only 51 typical Black children and 22 with a disorder, so the ranges are wide.)*

**41. Where does the 85 come from?**
It isn't our tool's cutoff. In our second US group, nobody had a clinic diagnosis, so we needed a way to group the children. We used a score of 85 or lower on a standard oral language test, plus a school plan or a parent's concern. On that test 100 is average, and 85 is one standard deviation below it. Our tool's own line is set by the 60 typical local children.

**42. How were the stories collected and scored?**
Those are two separate steps. We didn't collect them: research teams did, with picture stories, and shared the typed versions. The scoring is a program that treats every child the same way. "Screen" here means a first check that says who should get a full evaluation, not a diagnosis.

**43. What if a child barely talks?**
The tool can't score that. A researcher told us it could be a sign of a disorder, or the child may just not have wanted to do it or not understood. So we'd treat it as a reason to follow up, not as a flag.

---

## Keep these words in

Judges will read the board while you talk, so the script has to match it.

- **0.92 never goes alone.** Say that mishearing alone scores 0.90, then that it's 0.89 when people typed the same stories. If a judge asks for more, kids matched on mishearing get 0.80 (question 23).
- **"Passed both" goes with two more facts:** we'd used those children before, and 7 of 26 rules have passed overall.
- **The more careful line:** say both groups, 70 to 73 and 72 to 84. Never only the bigger one.
- **Red words** are unexpected words, not mistakes.
- **Word surprise's boost is a typed-stories result.** On recordings, don't say it helps because of how kids talk. Some or all of that boost may be mishearing (question on mishearing above).
- **55 to 70 is the fair comparison** for word surprise. Don't say 57 to 70. Those are two different setups.
- Say **"our earlier version"** for the one without word surprise. That's what the board calls it.
- Say **"practice runs"** for word surprise on typed stories. On recordings it passed two rules we wrote first, on children used before. Don't call that a test on new children.
- Say **"practice"** for stopping early too. It's 4.2 minutes instead of 8.6 on the recordings, and a third to a half fewer words in the US stories. It gives the same answer as the whole story, which isn't the same as the right answer.
- Say **"first"** and **"second US group"**, like the board. Say **"language problem"** for the second one, and **"DLD"** for Canada.
- Don't say it works in any language, passed on new children, diagnoses anyone, beats a specialist, or is the first ever.

## Before the fair: things that give you a real answer to question 1

Pick some, do them, and keep dated notes. Only say the ones you did.

- Score two children by hand and check the tool gets the same answer (`docs/HAND_CHECK.md`, about 45 minutes).
- Rebuild the first version yourselves without AI. It's three numbers per child and a simple formula.
- Read Lammert 2025, Ortiz 2026 and Gabani 2011, and write half a page on each.
- Write the title, question, abstract, plan and board text from a blank page. ISEF requires this one.
- Export the AI log and read it (`scripts/export_ai_log.py`).

---

Numbers come from `results/simple_version.csv`, `results/surprise_audio.csv`, `results/surprise_audio_check.csv`, `results/loop_language_model.csv`, `results/loop_halves.csv`, `results/enni_audio.csv`, `results/fresh_us.csv`, `results/round4.csv`, `results/round5.csv`, `results/round6.csv`, `results/round7.csv`, `results/round8.csv` and `docs/EVERY_TEST.md`. The 2025 review on new places is Lammert et al., [doi 10.1044/2024_JSLHR-24-00515](https://doi.org/10.1044/2024_JSLHR-24-00515). The survey about time is Wilder & Redmond 2024, [doi 10.1044/2024_LSHSS-24-00035](https://doi.org/10.1044/2024_LSHSS-24-00035). For "one length for every child", see Heilmann et al. 2010 and Wilder et al. 2022. Read them before you quote them.
