# PRISMA 2020 flow counts

Generated 7 December 2026 (Asia/Tehran) from `search_log.csv`, `raw/`, `screening.csv`, and `fulltext_tracker.csv`. Status: **identification and title/abstract screening only, first screener, provisional.** Scopus, Web of Science, and IEEE Xplore are not yet searched, and no full text has been assessed, so the lower boxes of the diagram are pending.

## Identification

| Source / query | Hits reported by source | Records retrieved |
|---|---|---|
| PubMed A (PM1) | 390 | 387 |
| PubMed B (PM2) | 136 | 136 |
| Europe PMC A (EP1) | 369 | 369 |
| Europe PMC B (EP2) | 117 | 117 |
| OpenAlex A (OA1) | 1843 | 1843 |
| OpenAlex B (OA2) | 603 | 603 |
| Semantic Scholar A (SS1) | 1388 | 1388 |
| Crossref "microaneurysm" (CR1) | 178 | 178 |
| Crossref "microaneurysms" (CR2) | 240 | 240 |
| arXiv A (AX1) | 67 | 60 |
| arXiv B (AX2) | 39 | 39 |
| Prior catalog (OpenAlex, 28 Nov 2026) (PRIOR) |  | 151 |
| **Total records identified** | | **5511** |
| Scopus, Web of Science, IEEE Xplore | pending manual export | 0 |

arXiv hit counts are for all years; the date filter was applied after retrieval. Crossref has no Boolean search, so CR1/CR2 are broad relevance queries.

## Records removed before screening

- Duplicates removed (DOI, PMID, arXiv ID, OpenAlex ID, normalised title, and preprint–published fuzzy pairs): **2951**
- Of the remaining records, preprint–published pairs merged into one record: 82
- Records marked ineligible by automation tools: 0 (rules were used to propose decisions, every record is listed with its reason)
- Records removed for other reasons: 0

## Screening (title/abstract)

- Records screened: **2560**
- Records excluded: **1551**
  - E6 MA only as clinical sign or grading feature: 446
  - E2 no MA/red-lesion or lesion-level target: 315
  - E3 imaging modality/subject not colour fundus: 308
  - E4 clinical/biological study, no image-analysis method: 176
  - E7 other lesion target, or lesion maps only for grading: 139
  - E5 review/survey (kept for backward chasing): 118
  - E8 no English title/abstract: 38
  - E9 correction/retraction/comment notice: 11
- Included at title/abstract (go to full text): **262** (I1 MA-specific methods 197; I2 multi-lesion/red-lesion naming MA 62; I3 datasets/benchmarks 3)
- Maybe (go to full text): **747** (M1 252; M2 106; M4 96; M5 133; M6 143; M7 6; M8 11)

## Retrieval (include + maybe)

- Reports sought for retrieval: **1009**
- Open-access PDF obtained (real %PDF header checked): **313** (include 91, maybe 222)
- OA link found but download failed or returned HTML: 188 (include 56, maybe 132)
- No free full text found: 508 (include 115, maybe 393)
- Reports not retrieved after library requests: pending

## Eligibility (full text)

- Reports assessed for eligibility: pending (0)
- Reports excluded with reasons (E10–E12): pending
- Studies included in the review: pending

## Second screener

Not yet done. Under protocol section 9, a record leaves the review at title/abstract stage only when both screeners exclude it, so the exclusion count above is an upper bound.
