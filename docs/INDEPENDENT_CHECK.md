# Independent check of the code (2026-12-23)

**What this is:** two AI agents (Claude) each rebuilt the self-setup screen from a written description, without opening our code.
They saved their scores, and only then compared. It checks the **code**. It is not a new test of the tool, because the children
are the same, and it does not replace your own hand check (`docs/HAND_CHECK.md`, Part 5). List it with your AI use.

Rerun one of the rebuilds (8 seconds): `.venv/bin/python src/independent_check.py`

| | Our code | Rebuild A | Rebuild B |
|---|---|---|---|
| Canada: AUC / caught / typical flagged | 0.84 / 75% / 21% | 0.84 / 75% / 20% | 0.84 / 74% / 20% |
| USA, ages 5 to 9 | 0.79 / 65% / 23% | 0.79 / 62% / 20% | 0.80 / 63% / 20% |
| Same word count, 4,157 stories | | 99.5% (Canada), 99.9% (USA) | same |
| Same sentence count | | 100% | 100% |

(Canada is the average of the two story sets. Rebuild B's USA AUC is 0.795.)

**Looked for and not found:** judged children in the setup group, children with DLD in the setup group, wrong diagnosis labels,
wrong ages.

## What they did find (all small, none changes the headline)

1. **Our flag line runs a little high.** It aims at 20% of typical children but flags 21% to 23%, because children with a very
   short story are compared on their other stories. That also lifts "caught" by about 2 to 5 points. Always say the two
   numbers together: "65% caught, 23% flagged".
2. **One American child with DLD is in the data twice** under two file names. Without the copy: AUC 0.794 instead of 0.795.
3. **Rare counting slips:** 15 of 58,174 lines keep a word the child took back, and 48 stuttered words are spelled oddly.
   No score changes at three decimals.
4. **Four typical American children are left out** because their file gives an age in years only.
5. **Children who say very little are left out in Canada:** 11 of 75 with DLD and 15 of 285 typical have a story under 30 words.
   Scored on what they did tell, the result is about the same (0.84, 77% caught, 23% flagged). If every one of those left out
   counted as missed, caught would be about 64%.

The code was locked before the Russian test, so we list these instead of changing it afterwards.
