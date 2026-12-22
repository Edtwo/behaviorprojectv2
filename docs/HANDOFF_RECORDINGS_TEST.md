# Handoff: run the recordings test on the Mac that holds the ENNI recordings

Written 2026-12-22 by Claude, for Mihir and for the Claude Code session on Mihir's Mac.

## Mihir: start here
1. Open Claude Code in the project folder used for the first recordings test (December 16). The recordings are only there.
2. Paste this:

> Fetch and switch to the branch `claude/cool-johnson-2h4l4k`, then read `docs/HANDOFF_RECORDINGS_TEST.md` and follow it. Stop and ask me if anything doesn't match.

If that branch isn't on your computer yet, this gets it:
```bash
git fetch origin claude/cool-johnson-2h4l4k && git switch claude/cool-johnson-2h4l4k && git pull
```

## Claude: the job
Run one planned test, once, and report the totals. Nothing else needs building.

**Question:** does the self-setup story screen (set up with 60 typical children) still work when a computer types the stories from real recordings, with nobody helping?

**Why it matters:** this screen has only been tested on typed transcripts. The first screen passed on recordings (AUC 0.88), but that is a different screen.

**What was fixed beforehand:** the test is S3 in `docs/PLAN_STORY_SCREEN.md`. The code is `src/ext_story_screen_audio.py`. It uses the 290 test recordings from ISS-41 (54 impaired) and the words already saved then, so nothing is transcribed again. These children were already used in ISS-41, so call it a planned reanalysis, not a fresh test.

| Result | Rule |
|---|---|
| WORKS | AUC at least 0.75, and at most 0.07 below the typed version |
| DOES NOT WORK | anything else |
| Also say "worse than the present screen" | AUC more than 0.03 below 0.881 |

## Rules
- **Privacy:** the audio and `results/enni_audio_cache` hold children's names and voices. Don't open, print, quote, copy, upload or commit them. Run the code and look only at the totals it prints. Don't list the audio file names either.
- **One run:** don't change the script, its settings or the plan, and don't delete the result file to run again. A crash before any score is printed doesn't count as the run.
- **No downloads:** don't download the recordings again, and don't transcribe anything.
- **Report it either way,** pass or fail.

## Steps
**1. Check for unsaved work.** If this shows changed files, ask Mihir before switching branches. Don't discard anything.
```bash
git status --short
```

**2. Check the data (prints counts only).**
```bash
.venv/bin/python -c "import sys,os,glob; sys.path.insert(0,'src'); import ext_enni_audio as ea; d=ea.children(); print('usable recordings:',int(d.ok.sum()),'(expect 351)'); print('settings saved:',os.path.exists(os.path.join(ea.CACHE,'settings.json'))); print('saved word files:',len(glob.glob(os.path.join(ea.CACHE,'small.en','*.npz'))),'(expect 351)'); print('already run:',os.path.exists('results/story_screen_audio.csv'))"
```
- All as expected and "already run: False": go to step 3.
- "already run: True": don't run it again. Report what is in `results/story_screen_audio.csv`.
- Counts are 0: the data is probably in another copy of the project. Ask Mihir where, then put `ENNI_AUDIO=/path/to/data/enni_audio ENNI_CACHE=/path/to/results/enni_audio_cache` in front of the commands in steps 2 and 3. Don't move or copy the data.
- Any other count: stop and tell Mihir.

**3. Run the test** (a minute or two).
```bash
.venv/bin/python src/ext_story_screen_audio.py
```
If it crashes, don't patch it. Give Mihir the error text, with any child's file name taken out.

**4. Share the totals.** Show Mihir everything it printed, so it can be sent to Johnathan. Then ask Mihir whether to push the result file. It holds four totals and the verdict, no child's data:
```bash
git add -f results/story_screen_audio.csv && git commit -m "Recordings test of the self-setup screen: planned run, totals only" && git push origin claude/cool-johnson-2h4l4k
```
Before pushing, check that `git show --stat` lists only that one file.

## Don't do these
- Don't update the board, pitch, plan or web page. Johnathan's session will do that once the numbers are in, so the two don't clash.
- Don't try again on Russian. That test was locked and failed, and it stays failed.
- Don't write the research plan, abstract or conclusions. Those are the students' own work.

Background, if needed: `PROJECT_HANDOFF.md` (ISS-41 for the recordings, ISS-47 for the latest work).
