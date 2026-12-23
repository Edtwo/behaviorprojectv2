# Two more one-time tests: UK teens, and even flags across ages (rules fixed 2026-12-23)

Written by Claude (AI) as an analysis plan for the code, not as the students' research plan. Committed before either test was run.
Script: `src/ext_teens_and_ages.py`. The tool (`src/story_screen.py`, two measures, own 20% line) is not changed.

## Why these two
Judges' largest complaint is that no English children were kept aside for a locked test of the 60-child tool. Seven agents searched
for a new open English set and none could be confirmed. These are the best tests possible with data already here. Neither replaces
a fresh test on English children aged 4 to 9.

## Test A. UK teenagers (Conti-Ramsden 4)
- **What we already know, so it is not "unseen data":** an earlier model trained in Canada scored these same teens (AUC 0.70 [0.57, 0.82]
  on this story), a cutoff was reset on them, and the 2007 paper reports that the impaired group did worse on most story measures.
  The 60-child tool has never scored them.
- **Children:** all 99 typical and 19 impaired teens, ages 13 to 15, frog story file only, one story.
- **Setup:** 200 random groups of 60 typical teens, 20 from each year of age. The rest are judged (39 typical, 19 impaired).
- **Main result:** average AUC over the 200 groups. Interval: 10 redraws of the judged teens for each group, middle 95%.
- **PASS only if the average AUC is at least 0.75**, the mark used for Dutch and Russian. Not lowered because the older model got 0.70.
- **Chance of passing, worked out beforehand on invented scores:** about 22% if the true AUC is 0.70, 50% if 0.75, 81% if 0.80.
- **Also reported, no pass mark:** share caught and typical teens flagged at the tool's own line; each measure alone.
- **A pass would not show** that the tool works at ages 4 to 9. **A miss would not show** that it fails there.

## Test B. Is the 20% promise kept at every age?
- **Why:** the tool promises to flag about 1 in 5 typical children. With random groups from one place the OVERALL share is close to
  20% almost by arithmetic, even for a useless measure, so the overall share is not a finding here. It could still hide, say, 12% of
  the youngest and 28% of the oldest, because the tool draws one straight line across ages.
- **Children:** typical children telling a frog story in three languages this tool has never scored: Croatian (157), Mandarin
  (Chang corpus, 229), Hebrew (77). Children with under 30 words are left out.
- **Setup:** 200 random groups per language, 60 children each (50 for Hebrew, which has only 77). Children left out are judged.
  Each child's number is how often that child was flagged when left out.
- **B1, main:** split each language into youngest, middle and oldest third by age, and pool the three languages, every child counting
  once. **PASS only if the largest difference between any two thirds is under 10 points.**
  Beforehand on invented scores: truly even rates pass 96% of the time; rates near 16%, 22%, 27% wrongly pass 33% of the time.
- **B2, a check and not a counted test:** the spread of single groups (5th to 95th percentile of the share flagged) is compared with
  arithmetic alone (rank of a 20% line in a random draw from the same number of children). It should agree within 4 points. In the bug
  test on English children it agreed within 1 point, so a match is expected and proves little. It is not added to the count of tests.
- **Known weak spot of B1:** pooling can hide opposite patterns. In the bug test the middle third was high in Canada (24%) and low in
  the USA (16%), and the pooled gap was 1 point. So every language is reported beside the pooled number, and if any single language has
  a gap of 10 points or more, a pass is written as "even when pooled, uneven in [language]", never as "even at every age".
- **Also reported:** every third in every language, with intervals from redrawing children.
- **Neither part shows** that the tool finds language disorder in these languages. No child here has a diagnosis.

- **Decided before the run:** ages are used as written in each file header. Two Hebrew files say 5;9 but sit in the 7-year-old folder, probably
  a typing slip; they stay in as written. In most Mandarin files the adult prompts a lot (median 47% of lines), while Croatian and Hebrew
  stories are nearly all child talk, so an age gap in Mandarin could come from prompting. The headers give no child numbers, so a child
  who appears twice could not be spotted.

## Rules for both
One run each. The script stops if its results file exists. Bug tests first, on shuffled labels (A) and on Canadian and American typical
children who were already analysed (B). Whatever comes back is reported and added to `docs/EVERY_TEST.md`. No second version after a miss.
