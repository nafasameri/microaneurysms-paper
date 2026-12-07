import json,re,collections,csv
m=json.load(open('merged.json'))
R=lambda p: re.compile(p,re.I)
MA=R(r'micro-?\s?aneurysm|\bMAs?\b(?=[^a-z]*(detect|segment|locali|lesion|candidate))|red[- ]lesion|red small dots|\bMAs\b')
MAstrict=R(r'micro-?\s?aneurysm|red[- ]lesion')
TASK_MA=R(r'(micro-?\s?aneurysm\w*|red[- ]lesions?|\bMAs?\b)[^.]{0,60}?(detect|segment|locali[sz]|extract|identif|recogni|candidate|count)|(detect|segment|locali[sz]|extract|identif|recogni|count)\w*[^.]{0,50}?(micro-?\s?aneurysm|red[- ]lesion|\bMAs?\b)')
COMP=R(r'algorithm|deep learning|machine learning|neural network|convolutional|\bcnn|u-?net|transformer|image processing|computer[- ]aided|automat|segmentation|classifier|svm|random forest|morpholog|feature extraction|yolo|r-cnn|network|attention|dataset|annotat|artificial intelligence|\bAI\b|model')
FUNDUS=R(r'fundus|retinal (image|photograph)|colou?r (retinal|fundus)|retinograph|retinal scan|messidor|e-?ophtha|idrid|\bddr\b|diaretdb|kaggle|eyepacs|aptos|retinopathy online challenge|\broc\b dataset|fgadr|maples|tjdr')
NONFUNDUS=R(r'optical coherence tomography|\boct\b|octa\b|oct-a|angiograph|\bffa\b|fluorescein|indocyanine|adaptive optics|histolog|post-?mortem|trypsin digest|animal|\bmice\b|\bmouse\b|\brats?\b|zebrafish|cerebral|intracranial|brain|coronary|aortic|kidney|renal')
REVIEW=R(r'^(a |an )?(comprehensive |systematic |critical |brief |short |narrative )?(review|survey|overview|meta-analysis|scoping review)\b|\b(systematic review|literature review|a review|a survey|comprehensive review|this review|this survey|meta-analysis|we review|we survey)\b')
NOTICE=R(r'^(correction|corrigendum|erratum|retraction|retracted|comment|comments on|reply|expression of concern|withdrawn|notice of retraction)\b')
DATASET=R(r'\b(dataset|database|benchmark|annotation|annotations|challenge)\b')
DSPAPER=R(r'(we (present|introduce|release|describe|propose) (a |an |the )?(new |novel |large[- ]scale |public |publicly available )*(dataset|database|benchmark)|(dataset|database) (for|of) (diabetic retinopathy|retinal|fundus|lesion)|challenge|data descriptor|pixel[- ]level annotations?)')
MULTI=R(r'segment\w* of (\w+ ){0,3}lesions|lesion segmentation|lesions segmentation|multi-?lesion|segment\w* (of )?(four|multiple|various|different|several) (types of )?(dr |retinal |fundus )?lesions|lesion (detection|localization)|(exudates?|haemorrhages?|hemorrhages?)[^.]{0,80}(and|,)[^.]{0,40}micro|IDRiD|\bDDR\b|FGADR|e-?ophtha')
OTHERLES=R(r'exudate|haemorrhage|hemorrhage|cotton wool|drusen|neovasc|vessel|optic disc|optic cup|glaucoma|fovea')
GRADING=R(r'\b(grading|classification|classify|classif|severity|screening|referable|stage|staging)\b')
NUM_MA=R(r'(micro-?\s?aneurysm\w*|\bMAs?\b)[^.;]{0,80}?\d+(\.\d+)?\s?%|(micro-?\s?aneurysm\w*|\bMAs?\b)[^.;]{0,80}?\b0\.\d{2,}')
CLIN=R(r'\bpatients\b|\bprevalence\b|cohort|retrospective|prospective|incidence|risk factor|odds ratio|clinical trial|\beyes of\b|visual acuity|treatment|intravitreal|anti-vegf|laser photocoagulation')
out=[]
for i,r in enumerate(m):
    t=r['title'] or ''; a=r['abstract'] or ''; x=t+' . '+a; tl=t.lower()
    date=r.get('date') or ''
    dec=None;reason='';stream='';note=[]
    if len([d for d in r['all_dois'] if not re.match(r'10\.(48550|1101|21203|2139|20944|36227|22541|5281|6084|2337/figshare|48448)/',d)])>1: note.append('several non-preprint DOIs merged on identical title; check they are one work')
    yr=r.get('year')
    if (date and date<'2016-11-28') or (yr and yr<2016): dec,reason='exclude','E1 outside time window (before 28 Nov 2016)'
    elif not t.strip(): dec,reason='exclude','E0 no title in metadata'
    elif NOTICE.match(t): dec,reason='exclude','E9 correction/retraction/comment notice (linked to original at full text)'
    elif r.get('lang') and r['lang']!='en': dec,reason='exclude','E8 no English title/abstract (metadata language: '+r['lang']+')'
    elif re.search(r'[\u0400-\u04ff\u4e00-\u9fff]',t): dec,reason='exclude','E8 no English title/abstract'
    TT=R(r'angiograph|fluorescein|\bffa\b|\boct\b|octa\b|optical coherence|adaptive optics|indocyanine')
    if dec is None and TT.search(t) and not re.search(r'colou?r fundus|fundus photo',t,re.I):
        dec,reason='exclude','E3 imaging modality not colour fundus (OCT/OCTA/FFA/ICGA/AO named in title)'
    if dec is None and not a.strip():
        oph=re.search(r'retin|fundus|diabet|\bDR\b|eye|ocular',t,re.I)
        oph=oph or (re.search(r'micro-?\s?aneurysm',t,re.I) and re.search(r'segment|detect|locali',t,re.I))
        if re.search(r'intravitreal|injection|faricimab|ranibizumab|aflibercept|vasculitis|\bMRA\b|artery|arterial|capillary dropout|turnover|distribution of|patients|cerebral|renal|histolog|\brats?\b|\bmice\b',t,re.I): dec,reason='exclude','E4 clinical/biological study (title only, no abstract), not an image-analysis method'
        elif REVIEW.search(tl): dec,reason='exclude','E5 review/survey (title only; held for background and backward chasing)'
        elif oph and re.search(r'micro-?\s?aneurysm|red[- ]lesion',t,re.I): dec,reason='maybe','M6 no abstract available; title names MA/red lesions in a retinal context'
        elif oph and re.search(r'lesion',t,re.I) and re.search(r'segment|detect|locali',t,re.I) and not GRADING.search(tl): dec,reason='maybe','M6 no abstract available; title names retinal lesion detection/segmentation'
        else: dec,reason='exclude','E2 no abstract available and title names no MA/red-lesion or lesion-level target'
    if dec is None:
        hasMA=bool(MAstrict.search(x)); hasMAabbr=bool(MA.search(x))
        isrev=bool(REVIEW.search(tl)) or bool(re.search(r'\b(this|the present) (review|survey)\b|\bwe (review|survey|summari[sz]e) (the )?(recent|existing|current|state)',a,re.I))
        nonf=NONFUNDUS.search(x); fund=FUNDUS.search(x)
        comp=COMP.search(x); taskma=TASK_MA.search(x); multi=MULTI.search(x)
        DS_T=re.search(r'\b(dataset|database|benchmark|challenge|labels)\b',t,re.I) and not re.search(r'small dataset|limited dataset|using (the )?\w+ dataset|on (the )?\w+ dataset',t,re.I)
        if DS_T and fund and re.search(r'lesion|segment|annotat|label|pixel',x,re.I) and not isrev:
            if MAstrict.search(x) and re.search(r'annotat|label|pixel|segment',x,re.I):
                dec,reason,stream='include','I3 fundus dataset/benchmark/challenge that provides or evaluates MA-level annotations (MA named in abstract)','C'
            else:
                dec,reason,stream='maybe','M8 fundus dataset/benchmark with lesion annotations; check that MA labels are provided','C'
        elif nonf and not fund:
            dec,reason='exclude',f'E3 imaging modality/subject not colour fundus ({nonf.group(0)})'
        elif not comp or (CLIN.search(x) and not re.search(r'segment|detect\w* (algorithm|method|model|system)|deep learning|neural network|machine learning|automat|algorithm|image processing',x,re.I)):
            dec,reason='exclude','E4 clinical/biological study, not an image-analysis method'
        elif not hasMA and not hasMAabbr and not multi:
            dec,reason='exclude','E2 no microaneurysm/red-lesion or lesion-level target in title/abstract (e.g., image-level DR grading, vessels, optic disc)'
        elif isrev:
            dec,reason='exclude','E5 review/survey (held for background and backward citation chasing)'
        elif nonf and fund and re.search(r'angiograph|fluorescein|\bffa\b|\boct\b|optical coherence',t,re.I) and not re.search(r'fundus photo|colou?r fundus|fundus image',t,re.I):
            dec,reason='maybe','M3 title points to OCT/FFA but abstract also mentions fundus; check whether MA is analysed on colour fundus'
        elif hasMA or hasMAabbr:
            STRICT=re.search(r'algorithm|deep learning|machine learning|neural network|convolutional|\bcnn|u-?net|transformer|image processing|computer|automat|classifier|\bsvm\b|morpholog|yolo|r-cnn|filter|threshold|feature|segmentation (method|model|network|framework)|dataset|annotat',x,re.I)
            if taskma and MAstrict.search(x) and not STRICT:
                dec,reason,stream='maybe','M7 MA detection mentioned but no computational method evident in the abstract (may be a clinical/grader study)',''
            elif taskma and MAstrict.search(x):
                ma_main=bool(re.search(r'micro-?\s?aneurysm|red[- ]lesion',t,re.I))
                if (re.search(r'(a|an|new|novel|public|large-scale|refined)\s+(\S+\s+){0,4}(dataset|database|benchmark)|(dataset|database|benchmark)\s+(for|of)\b|challenge\b',t,re.I) or re.search(r'we (present|introduce|release|describe) (a |an |the )?(new |novel |large[- ]scale |public |publicly available )*(dataset|database|benchmark)',a,re.I)) and not re.search(r'we propose (a|an|the) (novel )?(method|network|model|framework|approach|algorithm)',x,re.I):
                    dec,reason,stream='include','I3 dataset/benchmark resource with MA-level annotations or evaluation','C'
                elif ma_main and not re.search(r'exudate|haemorrhage|hemorrhage|lesions\b',t,re.I):
                    dec,reason,stream='include','I1 MA-specific detection/segmentation method on fundus images (MA in title, MA task in abstract)','A'
                elif ma_main or NUM_MA.search(a):
                    dec,reason,stream='include','I2 multi-lesion method that names MA as a target and reports MA-specific results or MA in title','B'
                elif GRADING.search(tl) and not re.search(r'segment|locali|detect\w* (of )?(lesion|micro)',tl,re.I):
                    dec,reason,stream='maybe','M2 DR grading/classification paper that also detects MA; check whether MA-level output and metrics are reported','B'
                else:
                    dec,reason,stream='maybe','M1 multi-lesion or pipeline study mentioning an MA detection/segmentation step; check that MA results are reported separately','B'
            elif MAstrict.search(x):
                if re.search(r'(a|an|new|novel|public|large-scale|refined)\s+(\S+\s+){0,4}(dataset|database|benchmark)|(dataset|database|benchmark)\s+(for|of)\b',t,re.I) and re.search(r'segment|lesion|annotat',x,re.I):
                    dec,reason,stream='maybe','M8 fundus dataset/benchmark with lesion annotations; check that MA labels are provided','C'
                elif re.search(r'micro-?\s?aneurysm|red[- ]lesion',t,re.I):
                    dec,reason,stream='maybe','M4 MA named in title but the MA detection/segmentation task is unclear from the abstract','A'
                elif re.search(r'lesion\w* (detect|segment|locali)|(detect|segment|locali)\w* (of )?(the )?(\w+ )?lesions',x,re.I):
                    dec,reason,stream='maybe','M4 lesion detection/segmentation study that mentions MA; MA-level output unclear from the abstract','B'
                else:
                    dec,reason='exclude','E6 MA mentioned only in passing or as a clinical sign/feature for image-level DR grading; no MA detection/segmentation task'
            else:
                dec,reason='exclude','E2 no microaneurysm/red-lesion target in title/abstract'
        elif multi:
            if not fund and not re.search(r'diabetic retinopathy',x,re.I):
                dec,reason='exclude','E2 lesion segmentation outside fundus/DR context'
            elif re.search(r'segment\w* of (\w+ ){0,3}lesions|lesions? segmentation|IDRiD|\bDDR\b|FGADR|e-?ophtha|four (types of )?(dr |retinal |fundus )?lesions|multi-?lesion|multiple (types of )?lesions|lesion segmentation',x,re.I) and re.search(r'segment|detect|locali',x,re.I) and not GRADING.search(tl):
                dec,reason,stream='maybe','M5 multi-lesion fundus segmentation/detection (e.g., IDRiD/DDR) where MA is not named in the abstract; check full text for per-lesion MA results','B'
            else:
                dec,reason='exclude','E7 lesion target other than MA, or lesion maps used only for image-level grading; MA not named'
        else:
            dec,reason='exclude','E2 no MA target'
    if r.get('preprint_published_pair'): note.append('preprint and published version merged; published record kept')
    elif r.get('has_preprint') and not r.get('has_published'): note.append('preprint only')
    if re.search(r'retract',t,re.I): note.append('retraction flag in title')
    out.append(dict(r,decision=dec,reason=reason,stream=stream,note='; '.join(note)))
json.dump(out,open('screened.json','w'),ensure_ascii=False)
c=collections.Counter((o['decision'],o['reason'][:2]) for o in out)
for k,v in sorted(c.items()): print(k,v)
print(collections.Counter(o['decision'] for o in out))
