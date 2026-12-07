# Microaneurysm Detection and Segmentation in Colour Fundus Images — Phase 1 Landscape of the Screened Records

Prepared for: Erfun B. Sarmadi (School of Mechanical Engineering, University of Tehran)
Date: 7 Dec 2026 (Asia/Tehran)
Companion files: `screening.csv` (2560 deduplicated records), `references.bib` (262 title/abstract includes plus methodological sources), `fulltext_tracker.csv` (1009 include and maybe records), `prisma_counts.md`

Citation keys in [brackets] match `references.bib`. Every count below is computed from titles and abstracts of the screened records with keyword rules. **These are descriptive counts of the record set, not results**; a number enters the manuscript only after full-text extraction (protocol, rule for numbers).

---

## 0. Method (what was searched)

- **Sources queried on 7 Dec 2026:** PubMed (E-utilities), Europe PMC, OpenAlex, Semantic Scholar, Crossref, and arXiv, with the A (MA-specific) and B (multi-lesion) strings in protocol section 7; plus the 151-record OpenAlex catalog from 28 Nov 2026. Hit counts are in `search_log.csv`.
- **Deduplication:** 5511 records → 2560 unique (DOI, PMID, arXiv ID, OpenAlex ID, normalised title, and preprint–published fuzzy pairs).
- **Screening:** title/abstract, one screener, rule-assisted with an explicit reason per record: 262 include, 747 maybe, 1551 exclude.
- **Limitations:** Scopus, Web of Science, and IEEE Xplore not yet searched (IEEE conference papers are under-covered); no full text read; method-family and dataset tags below come from keyword matching on abstracts and will contain errors. Records without an abstract are counted under "UNCLEAR" when the title gives no family.

## 1. Working definitions (from the protocol)

- **MA detection:** output of MA locations as candidates, points, or boxes, evaluated at lesion level (typically FROC/CPM or sensitivity at stated false positives per image).
- **MA segmentation:** pixel-wise MA mask, evaluated at pixel level (Dice/F1, IoU, AUPRC) or converted to lesion level.
- **Streams:** A MA-specific; B multi-lesion with MA reported separately; C datasets/benchmarks.

## 2. Records by year

| Year | Include | Maybe | Total |
|---|---|---|---|
| 2016 | 4 | 3 | 7 |
| 2017 | 40 | 50 | 90 |
| 2018 | 25 | 43 | 68 |
| 2019 | 25 | 52 | 77 |
| 2020 | 30 | 75 | 105 |
| 2021 | 22 | 58 | 80 |
| 2022 | 21 | 71 | 92 |
| 2023 | 25 | 74 | 99 |
| 2024 | 22 | 81 | 103 |
| 2025 | 25 | 110 | 135 |
| 2026 | 23 | 130 | 153 |
| **All** | **262** | **747** | **1009** |

2016 counts cover 28 Nov–31 Dec 2016 only; 2026 counts run to the search day (7 Dec 2026), and indexing of late-2026 papers is incomplete.

## 3. Method-family profiles (provisional keyword tags)

Tag order: a record gets the first family whose keywords appear (transformer/foundation → detection → encoder–decoder → weak/generative → CNN classifier → hand-crafted+classifier → classical). Final codes are assigned at full text (protocol section 4).

| Family | Include | Maybe | Recent examples among includes |
|---|---|---|---|
| TRANS_FM — Transformer, Mamba, and foundation models | 8 | 63 | [Deepa2026; Ariyanto2026; Alghamdi2026; Sun2026b; Ramasubramanian2025; Szumigraj2025] |
| DET — Object detection | 14 | 40 | [Rahim2026; Song2026; Xu2026; Hezil2025; Sherine2024; Lin2024] |
| CNN_SEG — Encoder–decoder / fully convolutional segmentation | 46 | 114 | [Steffia2026; Peng2026; Singh2026; Wang2026a; Handayani2026; Pahlevi2026b] |
| WEAK — Weak, semi-, self-supervised and generative | 4 | 30 | [Shu2025; Ai2022; Hervella2021; Indumathi2019] |
| CNN_CLS — CNN patch / candidate classifiers | 48 | 194 | [Rostamian2026; Maharana2025; Pendhari2025; Asiri2025; Manikumar2025; Singh2025b] |
| FEAT_ML — Hand-crafted features + classical classifier | 74 | 93 | [Modi2026; Heber2026; Reddy2026b; Dhavale2025a; Zhang2025a; Maldhure2024b] |
| CLASSIC — Classical image processing only | 29 | 56 | [Mandal2026; Monemian2023; Sahoo2023; Chakraborty2022; Sujitha2022a; Siswadi2022] |
| UNCLEAR — No family keyword in title/abstract | 39 | 157 | [Chankhachon2026; Zhang2024a; RomeroAroca2024; Lu2024; LepetitAimon2023; Dey2023] |

**Family by year (include + maybe).**

| Family | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TRANS_FM | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 6 | 6 | 22 | 34 |
| DET | 0 | 1 | 0 | 1 | 3 | 5 | 6 | 5 | 7 | 9 | 17 |
| CNN_SEG | 0 | 1 | 3 | 9 | 9 | 16 | 20 | 20 | 10 | 32 | 40 |
| WEAK | 0 | 0 | 2 | 3 | 4 | 3 | 6 | 4 | 4 | 5 | 3 |
| CNN_CLS | 0 | 12 | 9 | 14 | 31 | 22 | 17 | 20 | 46 | 39 | 32 |
| FEAT_ML | 4 | 28 | 23 | 20 | 27 | 8 | 13 | 16 | 5 | 14 | 9 |
| CLASSIC | 1 | 12 | 12 | 14 | 17 | 6 | 8 | 5 | 2 | 4 | 4 |
| UNCLEAR | 2 | 36 | 19 | 16 | 14 | 19 | 20 | 23 | 23 | 10 | 14 |

## 4. Datasets named in titles/abstracts

| Dataset | Includes naming it | Include + maybe naming it |
|---|---|---|
| e-ophtha | 49 | 84 |
| ROC | 22 | 22 |
| IDRiD | 37 | 145 |
| DDR | 13 | 59 |
| DIARETDB1 | 60 | 102 |
| MESSIDOR | 24 | 75 |
| Kaggle/EyePACS | 12 | 60 |
| APTOS | 1 | 48 |
| FGADR | 1 | 6 |
| MAPLES-DR | 1 | 3 |
| TJDR | 2 | 4 |
| DRIVE/STARE/CHASE (vessel sets) | 8 | 38 |
| private/hospital | 11 | 43 |

Dataset papers in the include set (Stream C, I3): [LepetitAimon2023; Mao2023; Chankhachon2026]. The IDRiD challenge, DDR, and FGADR papers are maybes (M8) because their abstracts do not confirm MA labels.

## 5. Evaluation metrics named in titles/abstracts

| Metric | Includes naming it | Include + maybe naming it |
|---|---|---|
| FROC | 18 | 18 |
| CPM | 0 | 0 |
| Dice/F1 | 47 | 166 |
| IoU/Jaccard | 17 | 73 |
| AUPRC/AP | 18 | 74 |
| AUC-ROC | 32 | 94 |
| Sensitivity | 108 | 285 |
| Accuracy | 122 | 440 |

- Includes with an abstract: 262 of 262.
- Includes mentioning patches: 34; mentioning external/cross-dataset testing or generalisation: 17; mentioning a patient-level split: 1.
- Includes whose abstract mentions released code (GitHub or "code available"): 3.
- Include/maybe records known only as preprints: 32.

## 6. Preliminary gap hypotheses (to test at full text)

These are hypotheses suggested by the abstract-level counts and by `../literature_notes.md`. Each one is tested against the charted full texts (protocol section 2).

1. **Accuracy-heavy reporting.** Accuracy is named in 122 include abstracts, while FROC/CPM appears in 18 and AUPRC/AP in 18. If full texts confirm this, many reported results are uninformative for a class that occupies a tiny fraction of the image.
2. **Split protocol rarely stated.** Only 1 include abstracts mention a patient-level split, while 34 mention patches. Leakage risk must be coded from full texts.
3. **Little external validation.** 17 include abstracts mention external, cross-dataset, or generalisation testing.
4. **Benchmark fragmentation.** MA results are spread across e-ophtha (84), IDRiD (145), DDR (59), ROC (22), DIARETDB1 (102) and private sets (43), each with different annotation styles; refined label sets (MAPLES-DR, Refined IDRiD, TJDR) are recent and rarely used yet.
5. **Low code availability.** 3 of 262 include abstracts mention released code.
6. **Shift toward transformers and foundation models since 2023** (section 3 table); whether this improves MA results under comparable protocols is an open question for research question 5.

## 7. Suggested next steps

1. Run the Scopus, Web of Science, and IEEE Xplore strings (protocol 7.3–7.5), export, add to `raw/`, and screen the new records.
2. Second screener screens all records in `screening.csv`; resolve disagreements.
3. Retrieve full texts for `oa_link_only` and `paywalled_no_free` rows through the University of Tehran library.
4. Register the protocol on OSF before full-text screening.
5. Pilot `extraction_form.csv` on 10 included records (protocol section 10).

## 8. Caveats

- Keyword tags misclassify; e.g., a U-Net paper that also mentions "transformer" in its related work is tagged TRANS_FM.
- Abstract mentions do not show that a dataset or metric was used for MA specifically.
- Includes at this stage are candidates for full text, not included studies.
- Bibliographic data come from APIs and need a landing-page check before citation.

## References

All keys are in `references.bib`.
