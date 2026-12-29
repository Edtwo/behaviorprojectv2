# Which direction next? Keep-or-drop rules, fixed before running (2026-12-23)

Written by Claude (AI) as an analysis plan for the code, not as the students' research plan. Committed before any script below existed.

**What stays the same:** a free tool that listens to a child's story, compares it with typical local children, and says who
needs a closer look. **What may change:** how it is set up, what it measures, how it is used.

**Honest status:** Canada (ENNI) and USA (Gillam) have been analysed many times. Anything found on them is development, not
proof. Trying several directions raises the chance that one looks good by luck, so every direction tried is reported.

## Dropped now, without another try
| Direction | Why |
|---|---|
| Rescue the Russian or Dutch result | Russian was locked and failed. No second try. |
| Another fix for the Black-white gap in flags | Tried three ways, none clear. 40 typical and 26 impaired Black children are too few to settle it. It stays a stated limit. |
| Moving the flag line | No line reaches 80% caught and 80% cleared. |

## Tested now
Baseline for all: the present tool (T2, 60 typical children, three stories, own 20% line), same 200 random setups for both versions,
scored only on children left out of the setup. Each must hold in BOTH Canada and USA. Intervals resample children.

| Direction | Keep only if | Otherwise |
|---|---|---|
| **D1 Smarter line.** Replace the counted 20th percentile with a line calculated from the setup group's average and spread; second version also borrows the age slope and spread from the other country, so local children set only the level | the smallest setup where 9 in 10 groups flag within 10 points of 20% is 40 or fewer (now: about 72 in Canada, more than 75 in the USA), and at 60 children the share caught is no more than 3 points lower | drop |
| **D2 Second look.** Only children flagged on their first story or stories tell more, and stay flagged only if low again | typical children flagged at the end fall by at least 7 points against the one-time tool, and the share caught falls by no more than 3 points | drop |
| **D3 Better measure.** Add one automatic measure learned from typical children only. At most six candidates, listed in the script before any score | average AUC rises by at least 0.03 in both, with the 95% interval of the gain above 0 in both, after correcting for the number tried | drop |

One run per direction after bug tests. No changing a rule after seeing a score. A direction that misses is dropped, not tuned.

## Then
- A survivor is checked by a second agent who tries to break it.
- D1 needs only typical children to test, so if it survives it gets a fresh test in languages this tool has never scored,
  with its own pass mark committed first.
- Fresh judges score the project only after something real has changed.

---
# Round 2: change the headline? (rule fixed 2026-12-23, after round 1, before the comparison was run)
**Round 1 result:** D1, D2 and D3 all dropped.

**D4. Travelling screen, local line.** The first screen, trained on diagnosed children in ANOTHER country and never retrained, with only its
flag line set by 60 local typical children. An outside reviewer (another AI) suggested leading with it because it beat the 60-child version on recordings.

**Already known, so not a blind test:** on Canadian recordings the American-built screen with a local line caught 84% and flagged 23%, against
75% and 23% for the 60-child version. In the USA a local line on the Canadian-built screen caught about 64% at 20% (ISS-35). What has
not been looked at is both screens with the same 60 children, the same test children and the same stories, in both countries.

**Comparison:** typed stories, three per child, 600 random groups of 60 typical children. Both screens set to a local 20% line.
Canada scored by the American-built screen, USA by the Canadian-built one. Intervals resample children.

**The headline changes to D4 only if, in BOTH countries,** D4 catches no fewer than 3 points below the 60-child version and flags no more than
3 points above it. (Recordings already favour D4.) Otherwise the headline stays and D4 is one line on the board.

**Round 2 result (run once, 2026-12-23): the headline STAYS.** USA met the rule (caught +3.1 points, flagged -2.2). Canada missed it: caught 3.7 points
fewer, limit 3. Details: ISS-51 and `results/direction_travel.csv`.
