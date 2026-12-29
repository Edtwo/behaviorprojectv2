# Data: CHILDES transcripts used by this project

All transcripts in `data/childes/` come from **CHILDES**, part of the TalkBank system
(https://talkbank.org/childes/), downloaded with a free TalkBank account. They are de-identified
transcripts of children's speech in CHAT format (`.cha`). No audio or video is included.

## License and rules (please read before using or sharing)

- **License: Creative Commons CC BY-NC-SA 4.0** (TalkBank Ground Rules, https://talkbank.org/0share/rules.html).
  - **BY:** cite TalkBank and each corpus you use (see below).
  - **NC:** non-commercial use only. This also excludes using the data to train commercial
    systems such as large language models.
  - **SA:** anything derived from these files must be shared under the same license.
- Follow the **TalkBank Code of Ethics**. In particular: **never try to identify any child or family.**
  These are minors' transcripts. Some headers contain birthdates, test locations, examiner
  names or ethnicity, exactly as TalkBank distributes them; do not combine them with other
  information to identify anyone.
- Only public, non-password-protected CHILDES corpora are included. Password-protected TalkBank
  banks (AphasiaBank, DementiaBank, FluencyBank, RHDBank, TBIBank), controlled-access corpora,
  and all media files are **not** included and must never be added here.
- The canonical, most up-to-date copies live on TalkBank. If you publish anything, cite and
  link TalkBank as the source.

## General citation (required)

MacWhinney, B. (2000). *The CHILDES Project: Tools for Analyzing Talk* (3rd ed.). Lawrence Erlbaum Associates.

Each corpus also has its own required citation, listed on its TalkBank corpus page
(https://talkbank.org/childes/ → browse by language group). Copy the exact citation from
that page into any write-up.

Citations for the corpora added in 2026-12 (from their TalkBank pages):

- **Zwitserlood:** Zwitserlood, R., van Weerdenburg, M., Verhoeven, L., & Wijnen, F. (2015). Development of
  morphosyntactic accuracy and grammatical complexity in Dutch school-age children with SLI. *Journal of
  Speech, Language, and Hearing Research*, 58, 891-905. https://doi.org/10.1044/2015_JSLHR-L-14-0015
  Corpus: doi:10.21415/0Y7F-Q730
- **ENNI (main data, Canada):** Schneider, P., Hayward, D., & Dubé, R. V. (2006). Storytelling from pictures using the Edmonton Narrative Norms
  Instrument. *Journal of Speech-Language Pathology and Audiology*, 30(4), 224-238. Corpus: doi:10.21415/T51G7V *(from web search, confirm on the corpus page)*
- **Gillam (main data, USA):** Gillam, R. B., & Pearson, N. A. (2004). *Test of Narrative Language*. Pro-Ed. Corpus: doi:10.21415/T5QS3N *(from web search, confirm)*
- **Conti-Ramsden 4 (UK):** Wetherell, D., Botting, N., & Conti-Ramsden, G. (2007). *International Journal of Language & Communication Disorders*, 42(5),
  583-605. https://doi.org/10.1080/13682820601056228 *(confirm on the corpus page; corpus doi not found)*
- **BiSLI, main reference on its page:** Tribushinina, E., Mak, M., Andreiushina, E., Dubinkina, E., & Sanders, T. (2017). Connective use by bilinguals and
  monolinguals with SLI. *Bilingualism: Language and Cognition*, 20(1), 98-113 *(from web search, confirm)*
- **BiSLI, also:** Tribushinina, E., Dubinkina, E., & Sanders, T. (2015). Can connective use differentiate between
  children with and without specific language impairment? *First Language*, 35(1), 3-26. Corpus: doi:10.21415/T5NG62
- **EisenbergGuo:** Eisenberg, S. L., & Guo, L. Y. (2013). Differentiating children with and without language
  impairment based on grammaticality. *Language, Speech, and Hearing Services in Schools*, 44, 20-31.
  Corpus: doi:10.21415/M33V-QR74
- **Rescorla:** Rescorla, L., Roberts, J., & Dahlsgaard, K. (1997). Late talkers at 2: Outcome at age 3. *Journal
  of Speech, Language, and Hearing Research*, 40(3), 556-566. Corpus: doi:10.21415/T59D5W
- **Dutch-AarssenBos:** Aarssen, J. (1996). *Relating events in two languages: Acquisition of cohesive devices by
  Turkish-Dutch bilingual children at school age*. Tilburg University Press. Corpus: doi:10.21415/T5KC85
- **Chinese-Chang1:** Chang, C., & McCabe, A. (2013). Evaluation in Mandarin Chinese children's personal
  narratives. In A. McCabe & C. Chang (Eds.), *Chinese language narration: Culture, cognition, and emotion*
  (pp. 33-56). John Benjamins. Corpus: doi:10.21415/4KS3-7263
- **Croatian-TKH:** Trtanj, I., & Kuvač Kraljević, J. (2017). Language and speech characteristics of children's
  narratives: the analysis of microstructure. *Govor*, 34(1), 53-69. doi:10.22210/govor.2017.34.03
  Corpus: doi:10.21415/8ARR-NH60
- **Hebrew-Berman:** Berman, R. A. (1994). Development of Linguistic Forms: Hebrew. In R. A. Berman & D. I. Slobin
  (Eds.), *Relating events in narrative: A crosslinguistic developmental study* (pp. 285-328). Lawrence Erlbaum.
  Corpus: doi:10.21415/T57W3B

## Corpora and how the project uses them

| Folder | CHILDES section | Language | Role in this project |
|---|---|---|---|
| `Brown/` | Eng-NA | English | Typical-development norms (3 children, 214 sessions, 1.5-5 yr) |
| `Bates/` | Eng-NA | English | Typical-development norms (toddlers, 20 and 28 mo) |
| `Gleason/` | Eng-NA | English | Typical-development norms (2-5 yr) |
| `ENNI/` | Clinical-Eng | English | Delay model training and testing (360 children, 4-9 yr, TD + SLI) |
| `Gillam/` | Clinical-Eng | English | Outside test set, never trained on (664 children, 5-11 yr, TD + SLI) |
| `Conti4/` | Clinical-Eng | English (UK) | Outside test set, never trained on (118 teens, 13-16 yr, TD + SLI) |
| `Szagun/` | German | German | Second-language language-age check (TD) and delay check (CI) |
| `HKU/` | Chinese (Cantonese) | Cantonese | Second-language language-age check |
| `Ornat/`, `Marrero/`, `FernAguado/` | Spanish | Spanish | Spanish premise check (data-limited) |
| `Aksu/` | Other (Turkish) | Turkish | Typology test (hypothesis retracted, ISS-16) |
| `ZhouNarratives/` | Chinese (Mandarin) | Mandarin | Typology test (hypothesis retracted, ISS-16) |
| `Zwitserlood/` | Clinical-Other | Dutch | Added 2026-12. **Partly used already (ISS-44):** visit 1 of the 60 DLD children and the 60 TD children in `TD/678` and `TD/8910` was tested on 2026-12-12 (AUC 0.72, missed its 0.75 pass mark), so it is not an unseen test set. Storytelling (TAK), 60 DLD + 94 TD children, 4-10 yr, 3 yearly visits each (462 files) |
| `BiSLI/` | Biling | Russian, Dutch | Added 2026-12. **Used (ISS-45):** Russian children in the one locked test on 2026-12-22 (AUC 0.60, failed), so they are not unseen any more; Dutch children in the code rehearsal. Picture stories: 103 Russian SLI + 163 Russian TD children, 3-9 yr; plus Dutch TD and Russian-Dutch bilingual children (1057 files) |
| `EisenbergGuo/` | Clinical-Eng | English | Added 2026-12. Scored only by the older Canada-trained model (`src/ext_crosscorpus.py` picks it up: AUC 0.88 [0.74, 0.99]); never by the 60-child tool, which needs more children. Picture description, 17 language-impaired + 17 TD children, age 3 |
| `Rescorla/` | Clinical-Eng | English | Added 2026-12, not analysed yet. About 39 late talkers + 35 TD children by file ID, followed from age 3 (237 files) |
| `Dutch-AarssenBos/` | Frogs | Dutch | Added 2026-12, not analysed yet. Frog story, TD only, 48 children followed over ages 4-10 (175 files) |
| `Chinese-Chang1/` | Frogs | Mandarin | Added 2026-12, not analysed yet. Frog story, TD only, 232 files, 3-10 yr |
| `Croatian-TKH/` | Frogs | Croatian | Added 2026-12, not analysed yet. Frog story, TD only, 157 children, 3-11 yr |
| `Hebrew-Berman/` | Frogs | Hebrew | Added 2026-12, not analysed yet. Frog story, TD only, 77 children, 3-11 yr (adult files left out) |

### Notes on the corpora added in 2026-12

- **Changed from the TalkBank originals:** the `@Birth of ...` and `@Date` header lines were removed
  from these eight folders so this public repo does not repost birthdates. Nothing else was edited.
  Only `.cha` files and `0metadata.cdc` are included.
- **Zwitserlood:** ID numbers restart in each age cohort (`DLD/678`, `DLD/8910`, `TD/456`, `TD/678`,
  `TD/8910`), so a child is cohort folder + ID, not ID alone. The three visits are `T1`-`T3`.
- **BiSLI:** the number in the file name is the child ID. Most Russian monolinguals told two stories, and
  117 IDs appear in both bilingual folders. The Dutch children are all TD.
- **Rescorla:** 2 file IDs appear in both `LT/` and `TD/`; check these before any group split.
- **Dutch-AarssenBos:** these are the older hand-made transcripts from `0orig.zip` in the TalkBank
  download. The main files there are unchecked speech recognition output and were not used. The ID is the
  file name before the age, and the same children return at several ages.

Scripts read these folders directly (paths are relative to the repo root), so a fresh clone can run most analyses: see the README "Setup" section. Not in the repo, so their scripts will not run from a clone: `EllisWeismer` (toddlers), `Providence` (home recordings) and the ENNI recordings.

`data/childes/not_in_use/` (superseded Spanish corpora) is kept locally only and is not
committed; no script reads it.

## Not in the repo: LDbase, ALPS project (used in ISS-58)

US story samples, grades K to 3. Files `training.csv`, `test.csv`, `tworaters.csv` and `AJSLP-22-00365 Data Analysis File.sav` from [LDbase](https://ldbase.org/projects/9239a83d-c214-4833-bf21-7421ea805fa3) and [the ALPS project page](https://ldbase.org/projects/e99f4c53-c17b-4ca2-b7a6-4eb9e27ae82f). Licence: Open Data Commons Attribution (ODC-By). Credit: Enayati, Yang, Vucetic and Spencer (2024), doi:10.33009/ldbase.1714615997.1925; Spencer, Tolentino and Foster (2023), doi:10.1044/2023_AJSLP-22-00365. **Keep these files on one computer: they hold birthdates.** Put them in `data/ldbase/` (ignored by git; save the .sav file as `ajslp_analysis.sav`).
