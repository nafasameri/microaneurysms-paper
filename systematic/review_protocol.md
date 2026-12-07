# Review protocol

**Title.** Microaneurysm detection and segmentation in colour fundus photographs, 2016–2026: a systematic review of methods, datasets, evaluation protocols, and risk of bias.

**Type.** Systematic review, reported with the PRISMA 2020 statement (Page et al., 2021, doi:10.1136/bmj.n71; explanation and elaboration doi:10.1136/bmj.n160) and the PRISMA-S search-reporting extension (Rethlefsen et al., 2021, doi:10.1186/s13643-020-01542-z). Items from PRISMA-DTA (McInnes et al., 2018, doi:10.1001/jama.2017.19163) are used where a study reports diagnostic-accuracy style results (sensitivity, specificity, AUC). No pooled meta-analysis is planned (section 11).

**Version.** 1.0, 7 December 2026.

**Status.** Design written. Free-API searches (OpenAlex, PubMed, Europe PMC, Crossref, Semantic Scholar, arXiv) were run on 7 December 2026 and are logged in `search_log.csv`. Scopus, Web of Science, and IEEE Xplore have **not** been searched; they need the University of Tehran institutional login (section 7). Title/abstract screening in `screening.csv` is a first, rule-assisted pass by one screener and is **not** final (section 9). The protocol is not yet registered on OSF. Register this file before the institutional-database searches. Do not start full-text screening until the registration identifier is written into the amendment log at the end of this file.

**Author.** Erfun B. Sarmadi, School of Mechanical Engineering, University of Tehran. Corresponding email to be added. Coauthors to be named.

**Companion files.** `extraction_form.csv` (empty charting sheet), `search_log.csv` (every query, date, time, hit count), `screening.csv` (one row per deduplicated record, with decision and reason), `fulltext_tracker.csv` (full-text retrieval for include and maybe records), `references.bib` (included records plus methodological and dataset sources), `prisma_counts.md` (flow counts), `phase1_landscape.md` (descriptive scan of the screened set, not evidence), `references/` (open-access PDFs named AuthorYear.pdf, with `references/rename_log.csv`), `raw/` (search exports as JSON lines).

**Rule for numbers and citations.** A number enters the manuscript only after it is re-extracted from the full text into `extraction_form.csv`. A citation enters the manuscript only when its DOI or URL is in `references.bib` and the year and venue have been checked on the landing page. Counts in `phase1_landscape.md` describe the screened record set; they are not results. The Persian notes and drafts in `../fundus_ma_review/` and `../literature_notes.md` are prior exploratory material; none of their numbers are copied into the manuscript without re-extraction.

---

## 1. Registration

Register this protocol on the Open Science Framework (https://osf.io/) before the Scopus, Web of Science, and IEEE Xplore searches. The registration record contains this file, `extraction_form.csv`, and `search_log.csv` as it stands on the registration day. The manuscript will name the registration identifier and the date.

PROSPERO is not used because the review targets algorithm performance on image datasets, not a patient health outcome. If the target journal requires PROSPERO, log that change as an amendment.

## 2. Objective

Identify every primary study published from 28 November 2016 to the search day that detects or segments microaneurysms (MA) in colour fundus photographs; chart the datasets, annotation types, data-split protocols, method families, losses, and evaluation metrics each study uses; appraise risk of bias and applicability; and state which performance comparisons across studies are valid and which are not.

The methodological cautions in `../literature_notes.md` (pixel-level versus lesion-level metrics, patient-level splits before patch extraction, external validation, annotation differences between datasets) are treated as hypotheses about the literature. A caution is reported in the paper only when the charted evidence supports it.

## 3. Research questions

1. Which method families (classical image processing, hand-crafted features with a classifier, CNN segmentation, object detection, transformers and foundation models, weak or semi-supervised learning) have been used for MA detection and segmentation in colour fundus images since November 2016, and how has their use changed by year?
2. Which public and private datasets, image resolutions, and annotation types (pixel masks, lesion centres or points, bounding boxes, image-level labels) do the studies use, and how often is the same dataset used for both training and testing?
3. How are results evaluated: at pixel level, lesion level, or image level; with which metrics (sensitivity at stated false positives per image, FROC and competition performance metric, Dice/F1, IoU, AUPRC/AP, AUC, accuracy); and with which split protocol (official split, random image split, random patch split, patient-level split, cross-dataset/external test)?
4. What is the risk of bias and the applicability concern of each study under the adapted QUADAS-2 domains and the CLAIM 2024 items in section 5.5, and how often do studies release code, weights, or splits?
5. Within a single dataset, split, and metric definition, what performance range is reported for MA, and which reported comparisons across studies are not valid because the definitions differ?

## 4. Framework

PICO-style framing, adapted to an image-analysis question.

**Population (images).** Colour fundus photographs (mydriatic or non-mydriatic, any field of view, including smartphone and ultra-widefield colour images) from people with or screened for diabetic retinopathy, or from public fundus datasets.

**Index test (method).** Any automated or semi-automated algorithm that outputs MA locations: a pixel mask, lesion candidates or points, bounding boxes, or an MA count derived from localization.

**Reference standard.** Expert annotation of MA (pixel masks, lesion marks, or boxes), as described by the dataset or the study. The number of graders and the adjudication rule are charted.

**Outcomes.** MA-specific detection or segmentation performance at any level (section 5.1). Image-level DR grading accuracy alone is not an MA outcome.

**Method families, locked before full-text screening.** A record that meets inclusion and fits none of these families is coded `OTHER`. Merging or splitting families after the search is an amendment, logged before any chart is drawn.

| Code | Method family |
|---|---|
| CLASSIC | Classical image processing only: morphology, filtering, thresholding, region growing, template matching, transforms; no learned classifier |
| FEAT_ML | Candidate extraction plus hand-crafted features and a classical learned classifier (SVM, random forest, kNN, boosting, shallow ANN) |
| CNN_CLS | CNN patch or candidate classifier (sliding window, two-stage candidate plus CNN) without a dense segmentation output |
| CNN_SEG | Encoder–decoder or fully convolutional segmentation (U-Net and variants, FCN, DeepLab, attention or multi-scale U-Nets) |
| DET | Object detection (Faster R-CNN, Mask R-CNN, YOLO, RetinaNet, DETR-style) |
| TRANS_FM | Transformer, Mamba/state-space, or foundation-model based (ViT/Swin backbones, SAM/MedSAM adaptations, vision–language prompting) |
| WEAK | Weakly, semi-, or self-supervised learning, synthetic lesions, or generative augmentation as the main contribution |
| HYBRID | Explicit combination of two or more families above as the main contribution (for example a classical candidate stage plus a deep false-positive reducer) |
| OTHER | Meets inclusion and fits none of the above |

**Streams.**

- Stream A: MA-specific methods (MA is the only target, or the paper is built around MA).
- Stream B: multi-lesion methods that report MA results separately (per-lesion table or figure).
- Stream C: datasets, benchmarks, or challenges that provide MA annotations or MA-level evaluation.

A record can be coded in one stream only. A dataset paper that also proposes a method is coded C, and its method is charted in the same row.

## 5. Coding schemes and appraisal

Codes describe what the paper reports. An item the paper does not state is coded `not_reported`, never inferred.

A second coder independently re-codes a random sample of included records (section 10). The paper reports percent agreement and Cohen's kappa on each categorical item in that sample. Disagreements inside the sample are adjudicated and the adjudicated code is used in the charts.

### 5.1 Evaluation level and metric definition

`eval_level` is one of `pixel`, `lesion`, `image`, `candidate` (classification of pre-extracted candidates or patches), or a semicolon list when several are reported. For each reported MA number, copy the metric name, the value, the unit, and the paper's own definition. In particular record:

- for lesion-level detection: the matching rule (centre-in-mask, distance threshold, IoU threshold), the FROC operating points (false positives per image) and whether a competition performance metric (CPM, average sensitivity at 1/8, 1/4, 1/2, 1, 2, 4, 8 FPs/image) is reported;
- for pixel-level segmentation: Dice/F1, IoU, AUPRC/AP, AUC-ROC, sensitivity, specificity, and whether the metric is computed per image and averaged or over all pixels of the test set pooled;
- whether accuracy or specificity is computed over all pixels, which is uninformative for a class that covers a tiny fraction of the image; flag `pixel_accuracy_only` when no imbalance-robust metric is given;
- for patch or candidate classification: the patch size and the ratio of positive to negative patches in the test set.

Do not convert one metric into another. A Dice and an IoU from the same paper are both copied; neither is derived from the other.

### 5.2 Split protocol and leakage

`split_protocol`: `official` (dataset's published train/test split), `random_image`, `random_patch`, `patient_level`, `cross_validation_image`, `cross_validation_patient`, `cross_dataset` (train on one dataset, test on another), or `not_reported`.

`leakage_risk`: `high` when patches, crops, or augmented copies are split after extraction, or when both eyes or repeated visits of one person can fall on both sides of the split, or when thresholds or model selection use the test set; `low` when the paper states an image- or patient-level split before patch extraction and a separate validation set; `unclear` otherwise.

`external_validation`: yes only when the test set comes from a dataset, site, or camera not used for training or model selection.

### 5.3 Dataset and annotation

For every dataset used: name, train and test image counts used, image resolution as used (and as acquired if different), camera or source if stated, annotation type (pixel mask, lesion mark/point, bounding box, image label), number of graders, and whether the study re-annotated or refined the labels. Subsets ("100 images selected from DDR") are recorded with the selection rule.

Datasets known before the search are listed in section 8. They are not an inclusion criterion.

### 5.4 Reproducibility and openness

Five booleans and their sum (0–5): code released at a working public URL; trained weights released; split lists released; preprocessing fully specified (resolution, colour channel, normalisation, patch size); random seeds or repeated runs with spread reported. "Available on request" scores 0.

### 5.5 Risk of bias and applicability

Two instruments, used together. Neither is a validated score for this field, and the manuscript will say so.

**Adapted QUADAS-2** (Whiting et al., 2011, doi:10.7326/0003-4819-155-8-201110180-00009). Four domains, each rated `low`, `high`, or `unclear` risk of bias; domains 1–3 also get an applicability concern rating.

1. Image selection: Are the images a consecutive or random sample of a defined screening population or a complete public dataset? Were difficult or poor-quality images excluded without reporting? Was a subset hand-picked?
2. Index test: Was the decision threshold or operating point fixed before testing, or tuned on the test set? Was model selection done on a separate validation set?
3. Reference standard: Was MA annotated by one or more trained graders with a stated protocol? Are the annotations independent of the index test output?
4. Flow and split: Were all test images analysed? Was the split done at patient or image level before patch extraction (section 5.2)? Were images from one person kept on one side of the split?

**CLAIM 2024 items** (Tejani et al., 2024, doi:10.1148/ryai.240300). The following items are recorded yes/no/not applicable: data source stated; inclusion and exclusion of images stated; preprocessing described; annotation method and annotator expertise described; data partitions and their independence described; model architecture described in enough detail to reproduce; training details (loss, optimiser, epochs, augmentation) stated; evaluation metrics defined; statistical uncertainty (confidence intervals or spread over runs) reported; external testing; failure analysis or error examples; code and data availability.

Risk-of-bias ratings and CLAIM items are charted in `extraction_form.csv`. No study is excluded because of its risk-of-bias rating; ratings stratify the synthesis.

## 6. Eligibility

**Time.** Publication (first online or print, whichever is earlier) from 28 November 2016 through the search day. A record whose earliest date falls before 28 November 2016 is excluded. The online and print dates are checked at full text, because databases sometimes index the print year (see `../fundus_ma_review/راهنما.md`).

**Language.** English title, abstract, and full text.

**Include when all of the following hold.**

- Primary study, or a dataset/benchmark/challenge paper (Stream C).
- Images are colour fundus photographs (section 4). Studies on OCT, OCT angiography, fluorescein angiography (FFA), indocyanine green angiography, or adaptive-optics imaging are excluded, unless the same paper also detects or segments MA on colour fundus images and reports those results separately.
- The method outputs MA locations (mask, candidates, points, or boxes) or classifies MA candidates or patches, and MA-specific results are reported.
- Multi-lesion studies (for example exudates, haemorrhages, MA, soft exudates on IDRiD or DDR) are included only when MA results are reported separately from the other lesions. A study that merges MA and haemorrhages into "red lesions" is included in Stream B and coded `red_lesion_merged`, and its numbers are kept out of MA-only comparisons.
- Peer-reviewed journal or conference papers, and preprints. Preprints are coded `preprint` and analysed with and without them.

**Fullest report.** When a preprint and a published version describe the same study, the published version is the included record; the preprint is a duplicate and its identifier is kept in the record. When a conference paper and a journal paper describe the same method and data, the journal paper is included and the conference paper is a duplicate. Otherwise keep the fullest report.

**Exclude when any of the following hold.** The codes are used in `screening.csv` and in the flow diagram.

- E1 Outside the time window.
- E2 No MA (or red-lesion) target: image-level DR grading only, vessel, optic disc, or other lesion segmentation without MA, or no lesion-level output.
- E3 Imaging modality is not colour fundus, or the subject is not the retina (OCT/OCTA/FFA/ICGA/AO; cerebral, renal, or other microaneurysms; animal or histology studies).
- E4 Clinical, epidemiological, or biological study without an image-analysis method.
- E5 Review, survey, or meta-analysis. Reviews are kept for the background and their reference lists are chased (section 7); they are not charted.
- E6 MA named only as a clinical sign or as a hand-crafted feature for image-level grading, with no MA detection or segmentation output or result.
- E7 Multi-lesion study where MA is not a target, or lesion maps are used only for image-level grading.
- E8 No English title and abstract.
- E9 Correction, retraction notice, comment, or reply (the notice is linked to the original record at full text; a retracted original is excluded at full text).
- E10 (full text only) MA results not reported separately.
- E11 (full text only) Full text not retrievable through open access or the University of Tehran library.
- E12 (full text only) Duplicate of a fuller report.

**Maybe.** At title/abstract stage, a record that cannot be decided from the title and abstract is marked `maybe` with a code M1–M8 (section 9) and goes to full text. A maybe is never converted to include or exclude by guessing.

**Seed list.** The 151 records of `../fundus_ma_review/catalog.csv` (four OpenAlex queries run on 28 November 2026, auto-filtered, not screened) enter deduplication and screening with source tag `prior-catalog`. None is included automatically. The 16 PDFs in `../fundus_ma_review/papers` are reused for full text when their record is include or maybe.

## 7. Information sources and search

**Primary databases.** PubMed/MEDLINE, Scopus, Web of Science Core Collection, and IEEE Xplore.

**Supplementary sources run through free APIs.** OpenAlex, Europe PMC (includes PubMed and preprint servers), Crossref, Semantic Scholar, and arXiv. These were run on 7 December 2026 (log in `search_log.csv`, raw exports in `raw/`).

**Pending manual export.** Scopus, Web of Science, and IEEE Xplore require the institutional login. Run the strings in sections 7.3–7.5 on one day, export full records (RIS or CSV with abstracts), save each export under `raw/` with the date in the file name, add a row per query to `search_log.csv`, and re-run deduplication and screening on the new records only. Google Scholar (section 7.6) is optional and is never treated as complete.

**Logic.** Two strands, run separately and unioned:

- Query A, MA-specific: `MA AND IMG AND TASK`.
- Query B, multi-lesion: `LES AND CTX AND METH`, which retrieves multi-lesion segmentation papers whose abstract does not name MA. These are screened as maybe (M5) and checked at full text for separate MA results.

The low-cost-style rule of the actuator protocol has no equivalent here; the only filter after the search is the eligibility in section 6. Do not narrow these strings after seeing the hit counts unless the change is logged as an amendment before screening continues.

**Backward chasing.** One pass over the reference lists of included reviews found by the search (E5 records with an MA focus) and of the Stream C dataset papers. New records join the same screening and are tagged `backward-chase`. No forward "cited by" chase in version 1.0.

**Dates and records.** Save, for every source, the exact string, the export file, the hit count, and the clock time. A second search immediately before submission, with the same strings, is logged as an amendment with its own date and hit counts.

**Filters.** Publication date 28 November 2016 through the search day where the interface supports a day filter; otherwise publication years 2016–2026 and the day rule applied at screening. English where the interface supports it. Document any database-imposed truncation.

### 7.1 Shared blocks

MA block `MA`:

```
microaneurysm* OR "micro-aneurysm*" OR "red lesion*"
```

Imaging block `IMG`:

```
fundus OR retina* OR "diabetic retinopathy"
```

Task block `TASK`:

```
segment* OR detect* OR locali* OR "deep learning" OR "machine learning" OR "neural network*" OR convolutional OR automat*
```

Multi-lesion block `LES`, context block `CTX`, method block `METH`:

```
LES  = "lesion segmentation" OR "lesions segmentation" OR "multi-lesion" OR "lesion detection"
CTX  = "diabetic retinopathy" OR fundus
METH = deep OR network* OR segmentation
```

### 7.2 PubMed (run 7 December 2026)

Query PM1 (A):

```
(microaneurysm*[tiab] OR "micro-aneurysm*"[tiab] OR "red lesion*"[tiab]) AND (fundus[tiab] OR retina*[tiab] OR "diabetic retinopathy"[tiab]) AND (segment*[tiab] OR detect*[tiab] OR locali*[tiab] OR "deep learning"[tiab] OR "machine learning"[tiab] OR "neural network*"[tiab] OR convolutional[tiab] OR automat*[tiab]) AND ("2016/11/28"[dp] : "2026/12/07"[dp])
```

Query PM2 (B):

```
("lesion segmentation"[tiab] OR "lesions segmentation"[tiab] OR "multi-lesion"[tiab] OR "lesion detection"[tiab]) AND ("diabetic retinopathy"[tiab] OR fundus[tiab]) AND (deep[tiab] OR network*[tiab] OR segmentation[tiab]) AND ("2016/11/28"[dp] : "2026/12/07"[dp])
```

Europe PMC uses the same Boolean inside `TITLE:(…) OR ABSTRACT:(…)` with `FIRST_PDATE:[2016-11-28 TO 2026-12-07]` (queries EP1 and EP2 in `search_log.csv`).

### 7.3 Scopus (pending manual export)

Query A:

```
TITLE-ABS-KEY((microaneurysm* OR "micro-aneurysm*" OR "red lesion*") AND (fundus OR retina* OR "diabetic retinopathy") AND (segment* OR detect* OR locali* OR "deep learning" OR "machine learning" OR "neural network*" OR convolutional OR automat*)) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND LANGUAGE(english)
```

Query B:

```
TITLE-ABS-KEY(("lesion segmentation" OR "lesions segmentation" OR "multi-lesion" OR "lesion detection") AND ("diabetic retinopathy" OR fundus) AND (deep OR network* OR segmentation)) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND LANGUAGE(english)
```

Records dated before 28 November 2016 are removed at screening (E1). Scopus treats a hyphen inside a quoted phrase as a space; if `"micro-aneurysm*"` is rejected, use `"micro aneurysm*"` and log it.

### 7.4 Web of Science Core Collection (pending manual export)

Query A:

```
TS=((microaneurysm* OR "micro-aneurysm*" OR "red lesion*") AND (fundus OR retina* OR "diabetic retinopathy") AND (segment* OR detect* OR locali* OR "deep learning" OR "machine learning" OR "neural network*" OR convolutional OR automat*)) AND PY=(2016-2026) AND LA=(English)
```

Query B:

```
TS=(("lesion segmentation" OR "lesions segmentation" OR "multi-lesion" OR "lesion detection") AND ("diabetic retinopathy" OR fundus) AND (deep OR network* OR segmentation)) AND PY=(2016-2026) AND LA=(English)
```

Record which Core Collection indexes the institutional login included that day.

### 7.5 IEEE Xplore (pending manual export)

Command Search, publication years 2016–2026. IEEE Xplore allows at most five wildcards per search, so the wildcards are spelled out where needed.

Query A:

```
("All Metadata":microaneurysm* OR "All Metadata":"micro-aneurysm" OR "All Metadata":"micro-aneurysms" OR "All Metadata":"red lesion" OR "All Metadata":"red lesions") AND ("All Metadata":fundus OR "All Metadata":retina* OR "All Metadata":"diabetic retinopathy") AND ("All Metadata":segment* OR "All Metadata":detect* OR "All Metadata":localization OR "All Metadata":localisation OR "All Metadata":"deep learning" OR "All Metadata":"machine learning" OR "All Metadata":"neural network" OR "All Metadata":"neural networks" OR "All Metadata":convolutional OR "All Metadata":automatic OR "All Metadata":automated)
```

Query B:

```
("All Metadata":"lesion segmentation" OR "All Metadata":"lesions segmentation" OR "All Metadata":"multi-lesion" OR "All Metadata":"lesion detection") AND ("All Metadata":"diabetic retinopathy" OR "All Metadata":fundus) AND ("All Metadata":deep OR "All Metadata":network OR "All Metadata":networks OR "All Metadata":segmentation)
```

Export the full result as CSV (IEEE caps a single export at 2,000 records; record any cap).

### 7.6 Google Scholar (optional, supplementary)

One search per strand, years 2017–2026, first 200 hits in the order Scholar returns, tagged `scholar`:

```
microaneurysm (segmentation OR detection) fundus
"lesion segmentation" "diabetic retinopathy" fundus microaneurysms
```

### 7.7 OpenAlex, Crossref, Semantic Scholar, and arXiv (run 7 December 2026)

- OpenAlex `title_and_abstract.search` with the A and B Booleans (OpenAlex stems words and does not take `*`, so plural forms are written out); filters `from_publication_date:2016-11-28,to_publication_date:2026-12-07`. Queries OA1, OA2.
- Crossref has no Boolean search; `query.bibliographic=microaneurysm` and `=microaneurysms` with the date filter, all results kept. Queries CR1, CR2.
- Semantic Scholar bulk search with `+` (AND) and `|` (OR), `publicationDateOrYear=2016-11-28:2026-12-07`. Query SS1.
- arXiv API on title and abstract fields; the date filter is applied after retrieval. Queries AX1, AX2.

Exact strings are in `search_log.csv`.

## 8. Benchmark datasets known before the search

Listed so that dataset names are charted consistently. Being on this list does not include a record; dataset papers published before 28 November 2016 are cited as background only and are not screened.

| Dataset | MA annotation (to be confirmed from the source) | Source in `references.bib` | Landing-page check before citation |
|---|---|---|---|
| Retinopathy Online Challenge (ROC) | lesion marks | Niemeijer2010 (background, pre-window) | Required |
| e-ophtha MA | pixel masks | Decenciere2013 (background, pre-window) | Required |
| IDRiD | pixel masks | Porwal2018 (background); challenge paper is screening record MA0544 (maybe) | Required |
| DDR | pixel masks and boxes | screening record MA0521 (maybe, manual override) | Required |
| FGADR | pixel masks | screening record MA0627 (maybe) | Required |
| MAPLES-DR (MESSIDOR relabelled) | pixel masks | LepetitAimon2023 (include, I3) | Required |
| TJDR | pixel masks | Mao2023 (include, I3; preprint status to check) | Required |
| Refined IDRiD | refined masks | Chankhachon2026 (include, I3) | Required |
| DIARETDB1, MESSIDOR, Kaggle/EyePACS, APTOS | DIARETDB1 lesion regions; others image-level only | not in .bib | Add only with a verified DOI or stable URL |

Overlap between Refined IDRiD and IDRiD, and between MAPLES-DR and MESSIDOR, must be stated whenever both appear in one comparison.

## 9. Selection

1. Export every search. Add the `prior-catalog` records and, after full-text inclusion of reviews and dataset papers, the backward-chase records.
2. Deduplicate: (a) on DOI, case-insensitive, after removing the `https://doi.org/` prefix; (b) on PubMed ID, arXiv identifier, and OpenAlex ID; (c) on normalised title (lower case, letters and digits only); (d) preprint–published pairs whose normalised titles differ slightly are merged when the fuzzy title similarity is at least 93/100 (rapidfuzz `ratio`) and the first author's surname matches. Merged groups keep every identifier. Corrections and retraction notices are never merged into the original; they are screened as E9 and linked at full text.
3. Two reviewers screen titles and abstracts independently. A record goes to full text if either reviewer marks it include or maybe. It is excluded at this stage only if both reviewers exclude it. **Version 1.0 status:** `screening.csv` holds the first screener's pass, done with explicit keyword rules (listed in the reason codes) plus a manual check of every include; the second screener has not yet screened. Treat every decision as provisional.
4. Both reviewers read the full text independently. Disagreements are resolved by discussion; a third person adjudicates if needed. The exclusion reason is logged.
5. Assign the stream (A/B/C), method family, and preprint flag at full text.

Log columns in `screening.csv`: `record_id`, `bibkey`, `title`, `first_author`, `year`, `doi`, `pmid`, `arxiv`, `venue`, `sources`, `queries`, `stage`, `reviewer`, `decision`, `reason_code`, `reason`, `stream_provisional`, `notes`, `date`.

Maybe codes used at title/abstract stage: M1 multi-lesion or pipeline study with an MA step, separate MA results unclear; M2 grading paper that also detects MA; M3 OCT/FFA in title but fundus in abstract; M4 MA in title or lesion detection with MA mentioned, MA task unclear; M5 multi-lesion fundus segmentation where MA is not named; M6 no abstract available, title names MA or retinal lesions; M7 MA detection mentioned but no computational method evident; M8 fundus dataset or benchmark, MA labels to be confirmed.

Include codes: I1 MA-specific method (Stream A); I2 multi-lesion or red-lesion method naming MA as a target with MA in the title or MA-specific numbers in the abstract (Stream B); I3 dataset/benchmark/challenge with MA annotations (Stream C). An include at title/abstract stage only sends the record to full text.

## 10. Charting

The charting sheet is `extraction_form.csv`. Its header is the data-item list. One row is one included study and one method; a paper that reports two genuinely different methods (for example a proposed model and a re-implemented baseline is **not** two methods) gets two rows with suffixes `-a`, `-b`. One row holds the results for one test dataset; a study tested on three datasets has three rows sharing `record_id` with suffixes `-d1`, `-d2`, `-d3`.

Before charting the full set, both reviewers chart the same 10 included records and edit the sheet only to clarify a column. Eligibility does not change in that pilot. If a column must be added, log an amendment before the remaining rows are filled.

**Performance fields.** Copy the number, the unit, the metric definition, the evaluation level, and the test set exactly as the paper states them. Do not convert one definition into another. Leave the cell blank when the paper does not state that item. Values read from a figure are marked `from_figure`.

**Second coding.** After the included set is frozen, draw a random sample with Python's `random.Random`, seeded with the OSF registration identifier. If the included count is at least 75, the sample is 20 percent, rounded up; otherwise 15 records, or the whole set when fewer than 15 are included. The second coder does not see the first coder's codes.

## 11. Synthesis

- PRISMA 2020 flow diagram from `prisma_counts.md`, updated after the institutional-database searches and full-text screening.
- Counts of included studies by year, stream, method family, dataset, evaluation level, and split protocol.
- Performance tables only inside one combination of dataset, test split, evaluation level, and metric definition (for example e-ophtha MA, lesion level, FROC CPM; IDRiD official test set, pixel level, AUPRC). Numbers from different combinations are never placed in one ranking.
- FROC/CPM results and Dice/IoU/AUPRC results are reported in separate tables. Pixel accuracy and pixel specificity are listed but not used for comparison.
- Studies with `leakage_risk = high`, `pixel_accuracy_only`, hand-picked test subsets, or red-lesion-merged labels are shown in a separate stratum.
- Sensitivity analyses: excluding preprints; excluding high risk-of-bias studies.
- No meta-analytic pooling. Heterogeneity of datasets, annotations, and metric definitions makes a pooled estimate uninterpretable; the manuscript will state this and give the reasons.
- Risk of bias as a traffic-light table per QUADAS-2 domain and a bar chart of CLAIM items; reproducibility as the five booleans and the 0–5 sum.
- Research question 5 as a table of the comparisons commonly made in the literature, each marked valid or not valid with the reason.

## 12. Cautions carried over from the exploratory pass

The Persian notes (`../literature_notes.md`, `../fundus_ma_review/راهنما.md`) list the following; each becomes a charted item rather than an assumption:

- Patch-based studies can report high pixel-level scores on hand-selected subsets (example cited in the notes: a 2026 localized patch-based U-Net study evaluated on a 100-image subset of IDRiD and DDR). Charted through `test_subset_selection` and `split_protocol`.
- Online and print years differ (example: GlanceSeg, online 2024, issue 2025). The earliest date decides eligibility; the citation uses the version of record.
- Some publisher records carry update or correction notices (example in the notes: FISM, 2025). Check the version and any correction at full text.
- Dataset relabelling (Refined IDRiD, MAPLES-DR) changes the reference standard; results on the original and refined labels are not comparable.
- Preprints (example: TJDR, 2023) are flagged until a peer-reviewed version is found.

## 13. Known defects to clear before citation

- Screening in `screening.csv` is one screener's rule-assisted pass. Expect false includes among records without abstracts and false maybes among DR-grading papers. The second screener must screen every record, not only the maybes.
- 28 merged groups carry more than one non-preprint DOI because their titles were identical. Each is flagged in the `notes` column. Most are conference–journal pairs; some may be different works with generic titles. Split them at full text if the authors differ.
- Records whose title contains "retracted" are flagged in `notes`. A retracted article is excluded at full text (E9) and the retraction is reported.
- Bibliographic fields in `references.bib` come from API metadata (OpenAlex, PubMed, Europe PMC, Crossref, Semantic Scholar, arXiv). Year, venue, volume, and pages must be checked on the landing page before a citation enters the manuscript.
- Scopus, Web of Science, and IEEE Xplore have not been searched. Until they are, the record set is incomplete for IEEE conference papers in particular.

## 14. Amendment log

| Date | Change | Reason |
|---|---|---|
| 2026-12-07 | Version 1.0 written. Free-API searches run (OpenAlex, PubMed, Europe PMC, Crossref, Semantic Scholar, arXiv); first-pass title/abstract screening done. Scopus, Web of Science, IEEE Xplore pending. OSF identifier not yet assigned. | Protocol and search set up to mirror the actuator review's structure. |

Write the OSF identifier in the next row when the protocol is registered. Any change to an eligibility rule, a method family, a search string, or a coding scheme after registration is a new row, written before the affected chart is made.
