# Expert advice received by email (Dec 24 to 29, 2026)

_Summary written by Claude (AI) from the replies. Paraphrased, not quoted. This repo is public, so people are named
only if they gave permission. Johnathan has the full version with names and quotes._

**What we may say:** these people gave advice. Nobody tested, approved or recommended the tool.
Say "we changed X because of it" only if X was really changed.

## What each person said

| Person | Advice | Reply status |
|---|---|---|
| **Sydney Perricone, M.S., CCC-SLP** (Allen; name OK) | More worried about missing a child than flagging one who is fine, since a full evaluation is useful either way and may point to something else. Families should bring the screening result, daily struggles (following directions, schoolwork, vocabulary, remembering information) and how long they have lasted. | Answered Dec 24 |
| **Elizabeth Hull, M.A., CCC/SLP, BCS-CL** (Shelton School; name OK) | A story screen would most likely miss children with strong dialect differences or who are not English dominant. Teachers need recording devices, a reliable scoring rubric, a referral system, and a good understanding of classroom supports. Look at the SALT and SUGAR scoring systems. Offered articles and a Zoom. | Not answered |
| Researcher A | Wants clearer definitions: what "screen" means, how samples were collected, how they were scored, how many children, and the research question. Collecting and scoring are separate steps, and each must be done the same way for every child. A cutoff needs a normative sample or a statistical basis. Offered help working out a cut score. | Draft reply written, not sent |
| Researcher B | Moving the cutoff trades missed children against false flags and will not fix the racial gap. The measures must be suitable and equally sensitive in both groups; local norms alone are not enough. Sentence recall works better than language samples. Try the statistics for each racial group separately, and look at what the flagged children have in common. Schools also over- and under-identify language impairment, which can affect group differences. Willing to run our script. | Mihir answered Dec 28 |
| Researcher C | Grammar is the main difficulty in DLD, so measure it: plurals, past tense, subject-verb agreement. We have mostly measured vocabulary and amount of talk. | Not answered |
| Researcher D | If adding one measure to sentence length, consider the percent of utterances that are complete and have no errors. | Not answered |
| Researcher E | You cannot assess language well without a language sample. A very short story may be a sign of a disorder, or the child may not have wanted to do the task or understood it. It could count as a flag for follow-up. | Not answered |
| Researcher F | Happy to have a call after the holidays. | Not answered |
| Researcher G | Cannot share their data: their ethics approval does not allow it. | Not answered |

## What we did with it (Dec 29)

| From | What we did | Where |
|---|---|---|
| Sydney Perricone | Tested a more careful flag line; the demo lists what to bring to a therapist | `results/flag_line.csv`, `web/surprise.js` |
| Elizabeth Hull | Dialect warning added beside the bilingual one. Recording devices, scoring rubric and referral system are needed before any school trial | `web/index.html` |
| A | Answers on what "screen" means, collecting against scoring, and the 85 | `docs/JUDGE_SCRIPT.md` 41, 42 |
| B | Looked at each racial group separately. Sentence recall is the next measure to test; none of our data has it | `src/ext_expert_checks.py`, script 40 |
| C | Tested tense and agreement | same, script 39 |
| D | Tested the share of sentences with no errors | same, script 39 |
| E | The setup page now says too little talk is a reason to follow up. Counting it as a flag, checked earlier in Canada: caught 75% to 78%, typical flagged 21% to 25% | `web/setup.js`, script 43 |
| F | Nothing yet: book the call | |
| G | That data set is off the list for the new-children test | script 19 |

### The new check (practice, first US group, 470 typical children and 134 with a disorder)

| Measures | Score, all | Black children | White children | Typical Black flagged | Typical white flagged |
|---|---|---|---|---|---|
| Length + variety (now) | 0.77 | 0.77 | 0.78 | 36% | 18% |
| Tense alone | 0.65 | 0.74 | 0.61 | 27% | 20% |
| Error-free sentences alone | 0.64 | 0.72 | 0.61 | 29% | 20% |
| Length + variety + tense | 0.77 | 0.79 | 0.77 | 38% | 18% |
| Length + variety + error-free | 0.78 | 0.80 | 0.78 | 39% | 18% |

- **Neither grammar measure clearly helped:** +0.007 [-0.025, 0.032] for tense, +0.012 [-0.017, 0.039] for error-free sentences.
- **Neither made the racial gap clearly smaller or bigger.**
- **Limits:** already-used children, only 51 typical Black children and 22 with a disorder. Tense comes from automatic tags, which often miss
  errors, and 60 children had too few verbs to score. Error marks were typed by people who may have known the diagnosis. Word surprise is not in this check.

## Papers to read

- Oetting et al. (2016), JSLHR 59(1), 183-194, https://doi.org/10.1044/2015_JSLHR-L-15-0036. Sentence recall in 70 African American English and 36 Southern White English speakers, scored to allow for dialect: sensitivity and specificity .80 to .94 (abstract)
- Robinson and Norton (2019), LSHSS 50(2), 267-282, https://doi.org/10.1044/2018_LSHSS-17-0149. African American students were mostly under-represented in the speech or language category (abstract)
- Choi-Tucci et al. (2026), AJSLP, https://doi.org/10.1044/2026_AJSLP-26-00175
- Almubark et al. (2023), Children 10, 1815, https://doi.org/10.3390/children10111815
- Moland and Oetting (2025), dialect discovery worksheets, Seminars in Speech and Language 46(3), 182-196, https://doi.org/10.1055/a-2624-3821

## To do

- [ ] Send the reply to Researcher A
- [ ] Book the call with Researcher F and the Zoom with Elizabeth Hull (entries lock January 15)
- [ ] Answer C, D, E and G. They stay unnamed (decided Dec 29) unless one of them says yes
- [x] Update the Australia line in the judge script
