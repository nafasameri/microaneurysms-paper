import json,re,collections,csv,glob
OUT='/workspace/ma-review/out/systematic'
o=json.load(open('final.json'))
logs={json.load(open(f))['query_id']:json.load(open(f)) for f in glob.glob('logs/*.json')}
raw=collections.Counter()
for f in glob.glob('raw/*.jsonl'): raw[f.split('/')[-1][:-6]]=sum(1 for _ in open(f))
raw['PRIOR']=151
total=sum(raw.values()); uniq=len(o); dup=total-uniq
dec=collections.Counter(r['decision'] for r in o)
exc=collections.Counter(r['reason'].split()[0] for r in o if r['decision']=='exclude')
mb=collections.Counter(r['reason'].split()[0] for r in o if r['decision']=='maybe')
inc=collections.Counter(r['reason'].split()[0] for r in o if r['decision']=='include')
tr=list(csv.DictReader(open(f'{OUT}/fulltext_tracker.csv')))
st=collections.Counter(x['status'] for x in tr)
st_inc=collections.Counter(x['status'] for x in tr if 'screening: include' in x['notes'])
st_mb=collections.Counter(x['status'] for x in tr if 'screening: maybe' in x['notes'])
EXC={'E2':'no MA/red-lesion or lesion-level target','E3':'imaging modality/subject not colour fundus','E4':'clinical/biological study, no image-analysis method','E5':'review/survey (kept for backward chasing)','E6':'MA only as clinical sign or grading feature','E7':'other lesion target, or lesion maps only for grading','E8':'no English title/abstract','E9':'correction/retraction/comment notice','E1':'outside time window','E0':'no title'}
names={'PM1':'PubMed A','PM2':'PubMed B','EP1':'Europe PMC A','EP2':'Europe PMC B','OA1':'OpenAlex A','OA2':'OpenAlex B','SS1':'Semantic Scholar A','CR1':'Crossref "microaneurysm"','CR2':'Crossref "microaneurysms"','AX1':'arXiv A','AX2':'arXiv B','PRIOR':'Prior catalog (OpenAlex, 28 Nov 2026)'}
L=['# PRISMA 2020 flow counts','','Generated 7 December 2026 (Asia/Tehran) from `search_log.csv`, `raw/`, `screening.csv`, and `fulltext_tracker.csv`. Status: **identification and title/abstract screening only, first screener, provisional.** Scopus, Web of Science, and IEEE Xplore are not yet searched, and no full text has been assessed, so the lower boxes of the diagram are pending.','','## Identification','','| Source / query | Hits reported by source | Records retrieved |','|---|---|---|']
for q in ['PM1','PM2','EP1','EP2','OA1','OA2','SS1','CR1','CR2','AX1','AX2','PRIOR']:
    h=logs[q]['hits_reported'] if q in logs else ''
    L.append(f"| {names[q]} ({q}) | {h} | {raw[q]} |")
L+=[f"| **Total records identified** | | **{total}** |",'| Scopus, Web of Science, IEEE Xplore | pending manual export | 0 |','','arXiv hit counts are for all years; the date filter was applied after retrieval. Crossref has no Boolean search, so CR1/CR2 are broad relevance queries.','',
'## Records removed before screening','',f'- Duplicates removed (DOI, PMID, arXiv ID, OpenAlex ID, normalised title, and preprint–published fuzzy pairs): **{dup}**',f'- Of the remaining records, preprint–published pairs merged into one record: {sum(r["preprint_published_pair"] for r in o)}','- Records marked ineligible by automation tools: 0 (rules were used to propose decisions, every record is listed with its reason)','- Records removed for other reasons: 0','',
'## Screening (title/abstract)','',f'- Records screened: **{uniq}**',f'- Records excluded: **{dec["exclude"]}**']
for k,v in sorted(exc.items(),key=lambda x:-x[1]): L.append(f'  - {k} {EXC.get(k,k)}: {v}')
L+=[f'- Included at title/abstract (go to full text): **{dec["include"]}** (I1 MA-specific methods {inc["I1"]}; I2 multi-lesion/red-lesion naming MA {inc["I2"]}; I3 datasets/benchmarks {inc["I3"]})',f'- Maybe (go to full text): **{dec["maybe"]}** ('+'; '.join(f'{k} {v}' for k,v in sorted(mb.items()))+')','',
'## Retrieval (include + maybe)','',f'- Reports sought for retrieval: **{dec["include"]+dec["maybe"]}**',f'- Open-access PDF obtained (real %PDF header checked): **{st["downloaded"]}** (include {st_inc["downloaded"]}, maybe {st_mb["downloaded"]})',f'- OA link found but download failed or returned HTML: {st["oa_link_only"]} (include {st_inc["oa_link_only"]}, maybe {st_mb["oa_link_only"]})',f'- No free full text found: {st["paywalled_no_free"]} (include {st_inc["paywalled_no_free"]}, maybe {st_mb["paywalled_no_free"]})','- Reports not retrieved after library requests: pending','',
'## Eligibility (full text)','','- Reports assessed for eligibility: pending (0)','- Reports excluded with reasons (E10–E12): pending','- Studies included in the review: pending','','## Second screener','','Not yet done. Under protocol section 9, a record leaves the review at title/abstract stage only when both screeners exclude it, so the exclusion count above is an upper bound.']
open(f'{OUT}/prisma_counts.md','w').write('\n'.join(L)+'\n')
# ---------- landscape
S=[r for r in o if r['decision'] in ('include','maybe')]
I=[r for r in o if r['decision']=='include']
def tx(r): return (r['title']+' '+(r['abstract'] or ''))
FAM=[('TRANS_FM','Transformer, Mamba, and foundation models',r'transformer|\bvit\b|swin|mamba|segment anything|\bsam\b|medsam|foundation model|vision-language|clip\b'),
('DET','Object detection',r'yolo|faster r-?cnn|mask r-?cnn|retinanet|\bssd\b|detr|object detection|region proposal|\brpn\b'),
('CNN_SEG','Encoder–decoder / fully convolutional segmentation',r'u-?net|encoder-decoder|encoder–decoder|fully convolutional|\bfcn\b|deeplab|segnet|semantic segmentation'),
('WEAK','Weak, semi-, self-supervised and generative',r'weakly|semi-supervised|self-supervised|unsupervised domain|contrastive|\bgan\b|generative adversarial|diffusion model|synthetic lesion|pseudo-label'),
('CNN_CLS','CNN patch / candidate classifiers',r'convolutional neural network|\bcnn\b|deep learning|resnet|vgg|densenet|inception|efficientnet|alexnet|capsule'),
('FEAT_ML','Hand-crafted features + classical classifier',r'\bsvm\b|support vector|random forest|k-?nn|nearest neighbo|naive bayes|adaboost|boosting|decision tree|feature extraction|glcm|texture feature|ensemble classifier|extreme learning|neural network'),
('CLASSIC','Classical image processing only',r'morpholog|top-hat|thresholding|region growing|template matching|hough|gabor|wavelet|filter|circular hough|local convergence|contrast enhancement|clahe')]
def fam(r):
    t=tx(r).lower()
    for c,_,p in FAM:
        if re.search(p,t): return c
    return 'UNCLEAR'
for r in S: r['fam']=fam(r)
DS=[('e-ophtha','e-?ophtha'),('ROC','retinopathy online challenge|\\broc\\b (dataset|database|training)'),('IDRiD','idrid'),('DDR','\\bddr\\b'),('DIARETDB1','diaretdb'),('MESSIDOR','messidor'),('Kaggle/EyePACS','kaggle|eyepacs'),('APTOS','aptos'),('FGADR','fgadr'),('MAPLES-DR','maples'),('TJDR','tjdr'),('DRIVE/STARE/CHASE (vessel sets)','\\bdrive\\b|\\bstare\\b|chase'),('private/hospital','private|hospital|clinic\\w* dataset|local dataset|collected from')]
MET=[('FROC','froc|free-response'),('CPM','\\bcpm\\b|competition performance'),('Dice/F1','dice|f1|f-score|f-measure'),('IoU/Jaccard','\\biou\\b|jaccard|intersection over union'),('AUPRC/AP','aupr|auc-pr|pr-auc|precision-recall|average precision|\\bmap\\b'),('AUC-ROC','\\bauc\\b|roc curve|area under'),('Sensitivity','sensitivity|recall'),('Accuracy','accuracy')]
def cnt(rs,pats): 
    c=collections.Counter()
    for r in rs:
        t=tx(r).lower()
        for n,p in pats:
            if re.search(p,t): c[n]+=1
    return c
yrs=collections.Counter((r.get('year'),r['decision']) for r in S)
years=sorted({y for y,_ in yrs if y})
fy=collections.defaultdict(collections.Counter)
for r in S: fy[r['fam']][r.get('year')]+=1
fi=collections.Counter(r['fam'] for r in I); fm=collections.Counter(r['fam'] for r in S if r['decision']=='maybe')
dsI,dsS=cnt(I,DS),cnt(S,DS); mI,mS=cnt(I,MET),cnt(S,MET)
gh_I=sum(1 for r in I if re.search(r'github|code (is|are) (publicly )?available|source code',tx(r),re.I))
ab_I=sum(1 for r in I if r['abstract'])
pre_only=sum(1 for r in S if r.get('has_preprint') and not r.get('has_published'))
patch=sum(1 for r in I if re.search(r'patch',tx(r),re.I)); ext=sum(1 for r in I if re.search(r'external|cross-dataset|cross dataset|generali[sz]',tx(r),re.I))
pat=sum(1 for r in I if re.search(r'patient-level|patient level|per patient',tx(r),re.I))
def ex(c,n=6):
    rs=sorted([r for r in I if r['fam']==c],key=lambda r:-(r.get('year') or 0))
    return '; '.join(r['bibkey'] for r in rs[:n]) or 'none among includes'
P=['# Microaneurysm Detection and Segmentation in Colour Fundus Images — Phase 1 Landscape of the Screened Records','','Prepared for: Erfun B. Sarmadi (School of Mechanical Engineering, University of Tehran)','Date: 7 Dec 2026 (Asia/Tehran)',f'Companion files: `screening.csv` ({len(o)} deduplicated records), `references.bib` ({len(I)} title/abstract includes plus methodological sources), `fulltext_tracker.csv` ({len(S)} include and maybe records), `prisma_counts.md`','',
'Citation keys in [brackets] match `references.bib`. Every count below is computed from titles and abstracts of the screened records with keyword rules. **These are descriptive counts of the record set, not results**; a number enters the manuscript only after full-text extraction (protocol, rule for numbers).','','---','',
'## 0. Method (what was searched)','',f'- **Sources queried on 7 Dec 2026:** PubMed (E-utilities), Europe PMC, OpenAlex, Semantic Scholar, Crossref, and arXiv, with the A (MA-specific) and B (multi-lesion) strings in protocol section 7; plus the 151-record OpenAlex catalog from 28 Nov 2026. Hit counts are in `search_log.csv`.',f'- **Deduplication:** {sum(raw.values())} records → {len(o)} unique (DOI, PMID, arXiv ID, OpenAlex ID, normalised title, and preprint–published fuzzy pairs).',f'- **Screening:** title/abstract, one screener, rule-assisted with an explicit reason per record: {dec["include"]} include, {dec["maybe"]} maybe, {dec["exclude"]} exclude.','- **Limitations:** Scopus, Web of Science, and IEEE Xplore not yet searched (IEEE conference papers are under-covered); no full text read; method-family and dataset tags below come from keyword matching on abstracts and will contain errors. Records without an abstract are counted under "UNCLEAR" when the title gives no family.','',
'## 1. Working definitions (from the protocol)','','- **MA detection:** output of MA locations as candidates, points, or boxes, evaluated at lesion level (typically FROC/CPM or sensitivity at stated false positives per image).','- **MA segmentation:** pixel-wise MA mask, evaluated at pixel level (Dice/F1, IoU, AUPRC) or converted to lesion level.','- **Streams:** A MA-specific; B multi-lesion with MA reported separately; C datasets/benchmarks.','',
'## 2. Records by year','','| Year | Include | Maybe | Total |','|---|---|---|---|']
for y in years: P.append(f"| {y} | {yrs[(y,'include')]} | {yrs[(y,'maybe')]} | {yrs[(y,'include')]+yrs[(y,'maybe')]} |")
P+=[f"| **All** | **{dec['include']}** | **{dec['maybe']}** | **{len(S)}** |",'','2016 counts cover 28 Nov–31 Dec 2016 only; 2026 counts run to the search day (7 Dec 2026), and indexing of late-2026 papers is incomplete.','',
'## 3. Method-family profiles (provisional keyword tags)','','Tag order: a record gets the first family whose keywords appear (transformer/foundation → detection → encoder–decoder → weak/generative → CNN classifier → hand-crafted+classifier → classical). Final codes are assigned at full text (protocol section 4).','','| Family | Include | Maybe | Recent examples among includes |','|---|---|---|---|']
for c,n,_ in FAM+[('UNCLEAR','No family keyword in title/abstract','')]:
    P.append(f"| {c} — {n} | {fi[c]} | {fm[c]} | [{ex(c)}] |")
P+=['','**Family by year (include + maybe).**','','| Family | '+' | '.join(str(y) for y in years)+' |','|---|'+'---|'*len(years)]
for c,_,_ in FAM+[('UNCLEAR','','')]:
    P.append(f"| {c} | "+' | '.join(str(fy[c][y]) for y in years)+' |')
P+=['','## 4. Datasets named in titles/abstracts','','| Dataset | Includes naming it | Include + maybe naming it |','|---|---|---|']
for n,_ in DS: P.append(f"| {n} | {dsI[n]} | {dsS[n]} |")
P+=['',f'Dataset papers in the include set (Stream C, I3): [{"; ".join(r["bibkey"] for r in I if r["reason"].startswith("I3"))}]. The IDRiD challenge, DDR, and FGADR papers are maybes (M8) because their abstracts do not confirm MA labels.','',
'## 5. Evaluation metrics named in titles/abstracts','','| Metric | Includes naming it | Include + maybe naming it |','|---|---|---|']
for n,_ in MET: P.append(f"| {n} | {mI[n]} | {mS[n]} |")
P+=['',f'- Includes with an abstract: {ab_I} of {len(I)}.',f'- Includes mentioning patches: {patch}; mentioning external/cross-dataset testing or generalisation: {ext}; mentioning a patient-level split: {pat}.',f'- Includes whose abstract mentions released code (GitHub or "code available"): {gh_I}.',f'- Include/maybe records known only as preprints: {pre_only}.','',
'## 6. Preliminary gap hypotheses (to test at full text)','','These are hypotheses suggested by the abstract-level counts and by `../literature_notes.md`. Each one is tested against the charted full texts (protocol section 2).','',
f'1. **Accuracy-heavy reporting.** Accuracy is named in {mI["Accuracy"]} include abstracts, while FROC/CPM appears in {max(mI["FROC"],mI["CPM"])} and AUPRC/AP in {mI["AUPRC/AP"]}. If full texts confirm this, many reported results are uninformative for a class that occupies a tiny fraction of the image.',f'2. **Split protocol rarely stated.** Only {pat} include abstracts mention a patient-level split, while {patch} mention patches. Leakage risk must be coded from full texts.',f'3. **Little external validation.** {ext} include abstracts mention external, cross-dataset, or generalisation testing.',f'4. **Benchmark fragmentation.** MA results are spread across e-ophtha ({dsS["e-ophtha"]}), IDRiD ({dsS["IDRiD"]}), DDR ({dsS["DDR"]}), ROC ({dsS["ROC"]}), DIARETDB1 ({dsS["DIARETDB1"]}) and private sets ({dsS["private/hospital"]}), each with different annotation styles; refined label sets (MAPLES-DR, Refined IDRiD, TJDR) are recent and rarely used yet.',f'5. **Low code availability.** {gh_I} of {len(I)} include abstracts mention released code.','6. **Shift toward transformers and foundation models since 2023** (section 3 table); whether this improves MA results under comparable protocols is an open question for research question 5.','',
'## 7. Suggested next steps','','1. Run the Scopus, Web of Science, and IEEE Xplore strings (protocol 7.3–7.5), export, add to `raw/`, and screen the new records.','2. Second screener screens all records in `screening.csv`; resolve disagreements.','3. Retrieve full texts for `oa_link_only` and `paywalled_no_free` rows through the University of Tehran library.','4. Register the protocol on OSF before full-text screening.','5. Pilot `extraction_form.csv` on 10 included records (protocol section 10).','',
'## 8. Caveats','','- Keyword tags misclassify; e.g., a U-Net paper that also mentions "transformer" in its related work is tagged TRANS_FM.','- Abstract mentions do not show that a dataset or metric was used for MA specifically.','- Includes at this stage are candidates for full text, not included studies.','- Bibliographic data come from APIs and need a landing-page check before citation.','','## References','','All keys are in `references.bib`.']
open(f'{OUT}/phase1_landscape.md','w').write('\n'.join(P)+'\n')
print(total,uniq,dup,dec,st,st_inc,st_mb)
print(fi)
