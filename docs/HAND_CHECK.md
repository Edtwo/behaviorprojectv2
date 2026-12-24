# Check the tool by hand (about 45 minutes, both of you)

**Why:** an AI wrote the code. If you can score a child on paper and get the tool's answer, you understand the method
and you have checked the code yourselves. Judges ask about exactly this.

**Rules:** do it by hand (a calculator is fine) before you run anything. Keep the page in your notebook, dated, with your
mistakes left in. Only say "we checked it by hand" after you have done it. The stories are made up. Worksheet and answer
script by Claude (AI): list that with your other AI use.

## Part 1: score two children

What the tool learned from its 60 example children, for story A1:

| Measure | Usual value at an age | Typical spread |
|---|---|---|
| Words per sentence | 0.0400 x age in months + 3.8768 | 1.1173 |
| Word variety | 0.0011137 x age in months + 0.5895 | 0.0708 |

Flag line: an average distance below about **-0.7**. (The script and the page differ slightly here, -0.70 and -0.74,
because they split the 60 children into different groups when they set the line.)

**Child 1, 6 years 0 months (72 months)**
```
the elephant saw the ball in the water
she wanted to get it back for her friend
so the giraffe jumped in and he swam to the ball
then he gave it to the elephant
```

**Child 2, 8 years 0 months (96 months)**
```
the elephant play ball
the ball go in
the ball go in the water
he get the ball
he give the ball
she get the ball
he is wet
she like the ball
```

For each child:
1. Count the words and the sentences. Words per sentence = words / sentences.
2. Word variety: take words 1 to 30 and count the **different** words. Do it again for words 2 to 31, and so on to the end.
   Divide each count by 30, then average them.
3. Work out the usual value at that age, for both measures.
4. Distance = (child - usual) / typical spread, for both measures.
5. Average the two distances. Is it below the flag line?

| | Words per sentence | Distance | Variety | Distance | Average | Flag? |
|---|---|---|---|---|---|---|
| Child 1 | | | | | | |
| Child 2 | | | | | | |

## Part 2: set one up yourselves

Ten made-up typical children:

| Age (months) | 50 | 56 | 62 | 68 | 74 | 80 | 86 | 92 | 98 | 104 |
|---|---|---|---|---|---|---|---|---|---|---|
| Words per sentence | 5.0 | 5.8 | 5.6 | 6.9 | 6.5 | 7.6 | 7.4 | 8.6 | 8.1 | 9.3 |

1. Plot them on graph paper. Draw the straight line that fits best by eye.
2. Read off your line at 72 months and at 96 months.
3. Put Child 1 and Child 2 on your graph. Who is far below the line?

## Part 3: compare

```bash
.venv/bin/python src/hand_check.py
```

Distances within about 0.05 match. If yours differ more, find out who is wrong before you change anything, and write down
which it was.

## Part 4: answer out loud, no notes

- Why divide by the typical spread instead of just subtracting?
- Why 30-word windows, instead of different words / all words?
- Why is the line drawn from typical children only?
- What would happen to Child 2 if the 60 children were all from a place where short sentences are normal?


## Part 5: check the code on 30 real stories (about 2 to 3 hours each, split it over a few days)

Every judge in the last two rounds asked for this. It is worth more than anything else you can still add, because it is
the one part of the project an AI cannot do for you. The program picks 30 random stories from the Canadian data and does
not tell you who has a diagnosis. **You both count all 30, alone.** The code's answers stay hidden until both of you are done.

```bash
.venv/bin/python src/hand_check_real.py
```

Count from `data/hand_check/worksheet.txt` (the rules are at the top). Mihir fills in `data/hand_check/answers_mihir.csv`,
Johnathan fills in `data/hand_check/answers_johnathan.csv`. Then:

```bash
.venv/bin/python src/hand_check_real.py --mark
```

It compares the two of you, then each of you with the code: how often the counts were the same, the average difference,
and an agreement score (ICC, 1 = the same every time).

- Report the first result, whatever it is. A mismatch you can explain is a good answer to a judge.
- If the code turns out to be wrong somewhere, that is a real finding: write it down and tell the AI.
- Do not post the worksheet or paste it into a chat. It holds children's words.
- The stories come from TalkBank, so if you work on two computers, move the files by USB stick, not by a public link.
