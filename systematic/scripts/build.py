import json,csv,re,os,collections,datetime,urllib.request,glob,shutil
from concurrent.futures import ThreadPoolExecutor
OUT='/workspace/ma-review/out/systematic'; TODAY='2026-12-07'
o=json.load(open('final.json'))
# --- normalise bibkey casing (ALLCAPS surnames) and rename downloaded pdfs
keys={r['bibkey'] for r in o if r['bibkey']}
for r in o:
    k=r['bibkey']
    if not k: continue
    m=re.match(r'([A-Za-z]+)(\d{4}|nd)([a-z]?\d*)$',k)
    if m and m.group(1).isupper() and len(m.group(1))>1:
        nk=m.group(1).capitalize()+m.group(2)+m.group(3)
        if nk not in keys:
            if os.path.exists(f'pdfs/{k}.pdf'): os.rename(f'pdfs/{k}.pdf',f'pdfs/{nk}.pdf')
            keys.discard(k); keys.add(nk); r['bibkey']=nk
json.dump(o,open('final.json','w'),ensure_ascii=False)
def fa(r): return (r.get('authors') or [''])[0]
# --- search_log.csv
log=[json.load(open(f)) for f in sorted(glob.glob('logs/*.json'))]
order=['PM1','PM2','EP1','EP2','OA1','OA2','SS1','CR1','CR2','AX1','AX2']
log.sort(key=lambda x:order.index(x['query_id']))
fields=['query_id','source','date_time_tehran','exact_string','filters','hits_reported','records_retrieved','export_file','notes']
rows=log+[dict(query_id='PRIOR',source='OpenAlex (prior exploratory catalog, ../fundus_ma_review/catalog.csv)',date_time_tehran='2026-11-28',exact_string='microaneurysm segmentation fundus | retinal microaneurysm segmentation | diabetic retinopathy lesion segmentation fundus | microaneurysm detection segmentation retinal',filters='auto-filtered on title/abstract words by the earlier script; not screened',hits_reported='',records_retrieved=151,export_file='../fundus_ma_review/catalog.json; ../fundus_ma_review/enriched.json',notes='seed records, tag prior-catalog')]
for db,q in [('Scopus','A and B, protocol section 7.3'),('Web of Science Core Collection','A and B, protocol section 7.4'),('IEEE Xplore','A and B, protocol section 7.5')]:
    rows.append(dict(query_id=db.split()[0].upper()[:4]+'-A/B',source=db,date_time_tehran='',exact_string=q,filters='',hits_reported='',records_retrieved='',export_file='',notes='PENDING manual export with University of Tehran institutional login'))
with open(f'{OUT}/search_log.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
# --- screening.csv
with open(f'{OUT}/screening.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['record_id','bibkey','title','first_author','year','doi','pmid','arxiv','venue','sources','queries','stage','reviewer','decision','reason_code','reason','stream_provisional','notes','date'])
    for r in o:
        code=r['reason'].split()[0]; txt=r['reason'][len(code)+1:]
        w.writerow([r['record_id'],r['bibkey'],r['title'],fa(r),r.get('year') or '',r['doi'],r.get('pmid',''),r.get('arxiv',''),r.get('venue',''),';'.join(r['sources']),';'.join(r['queries']),'title_abstract','screener1 (rule-assisted, Nafise; includes manually checked)' ,r['decision'],code,txt,r.get('stream',''),r.get('note',''),TODAY])
# --- full text tracker + references
ref=f'{OUT}/references'; os.makedirs(ref,exist_ok=True)
tgt=[r for r in o if r['decision'] in ('include','maybe')]
renames=[]
prior_copy=[]
for r in tgt:
    if r.get('dl_ok'):
        shutil.copy2(f"pdfs/{r['bibkey']}.pdf",f"{ref}/{r['bibkey']}.pdf")
        renames.append((f"{r['bibkey']}.pdf",os.path.basename(r['dl_url'].split('?')[0]) or r['dl_url']))
    elif r.get('prior_file'):
        prior_copy.append((r['bibkey'],r['prior_file']))
TR=['bibkey','title','first_author','year','doi','status','fulltext_url','source','local_pdf','preprint_differs_note','corresponding_author','author_email','email_source_url','notes','last_checked']
with open(f'{OUT}/fulltext_tracker.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(TR)
    for r in tgt:
        notes=[f"screening: {r['decision']} {r['reason'].split()[0]}"]
        pre=''
        if r.get('dl_ok'):
            st='downloaded'; url=r['dl_url']; src=r['dl_src']; loc=f"references/{r['bibkey']}.pdf"
            notes.append(f"{r['dl_pages']} pages; {r['dl_bytes']} bytes; %PDF header checked; title overlap {r['dl_overlap']:.2f}")
            if r['dl_overlap']<0.5: notes.append('LOW title overlap: check that the PDF is the right article')
            if src=='arxiv' or 'arxiv.org' in url or 'biorxiv' in url or 'medrxiv' in url or 'researchsquare' in url: pre='PDF is a preprint version; compare with the version of record'
        elif r.get('prior_file'):
            st='downloaded'; url=''; src='prior_catalog_pdf'; loc=f"references/{r['bibkey']}.pdf"
            notes.append(f"copied from ../fundus_ma_review/papers/{r['prior_file'].split('/')[-1].split(chr(92))[-1]}; %PDF header checked in the earlier pass")
        elif r['cands']:
            st='oa_link_only'; url=r['cands'][0][1]; src=r['cands'][0][0]; loc=''
            notes.append('download: '+' ; '.join(r.get('dl_tried',[]))[:400])
        else:
            st='paywalled_no_free'; url=f"https://doi.org/{r['doi']}" if r['doi'] else (f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}" if r.get('pmid') else ''); src='doi' if r['doi'] else ('pubmed' if r.get('pmid') else 'none'); loc=''
            notes.append('no OA location in OpenAlex/Europe PMC/PMC/arXiv/Semantic Scholar; request through University of Tehran library')
        if r.get('oa_status2'): notes.append(f"OpenAlex oa_status {r['oa_status2']}")
        if r.get('preprint_published_pair'): pre=(pre+'; ' if pre else '')+'preprint and published versions merged in screening'
        w.writerow([r['bibkey'],r['title'],fa(r),r.get('year') or '',r['doi'],st,url,src,loc,pre,'','','','; '.join(notes)+'; corresponding author not collected in this pass',TODAY])
with open(f'{ref}/rename_log.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,quoting=csv.QUOTE_ALL); w.writerows(renames)
json.dump(prior_copy,open('prior_copy.json','w'))
print('downloaded',len(renames),'prior copies needed',len(prior_copy))
# --- crossref metadata for includes (bib)
inc=[r for r in o if r['decision']=='include']
def cr(r):
    if not r['doi'] or r['doi'].startswith('10.48550'): return r['record_id'],None
    try: return r['record_id'],json.loads(urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/'+urllib.request.quote(r['doi']),headers={'User-Agent':'ma-review/1.0'}),timeout=30).read())['message']
    except Exception: return r['record_id'],None
if not os.path.exists('crossref_inc.json'):
    with ThreadPoolExecutor(8) as ex: CR=dict(ex.map(cr,inc))
    json.dump(CR,open('crossref_inc.json','w'))
CR=json.load(open('crossref_inc.json'))
def esc(s): return (s or '').replace('&','\\&').replace('%','\\%').replace('#','\\#').replace('_','\\_')
B=[]
for r in inc:
    m=CR.get(r['record_id']) or {}
    auth=' and '.join((f"{a.get('given','')} {a.get('family','')}".strip() if 'family' in a else a.get('name','')) for a in m.get('author',[])) if m.get('author') else ' and '.join(r.get('authors') or [])
    venue=((m.get('container-title') or [''])[0]) or r.get('venue') or ''
    typ=m.get('type','')
    et='inproceedings' if typ in ('proceedings-article','book-chapter') or re.search(r'conference|proceedings|symposium|workshop',venue,re.I) else ('misc' if (not r['doi'] or r['doi'].startswith('10.48550') or typ=='posted-content' or (r.get('has_preprint') and not r.get('has_published'))) else 'article')
    yr=r.get('year') or ''
    e=[f"@{et}{{{r['bibkey']},",f"  author = {{{esc(auth)}}},",f"  title = {{{{{esc(r['title'])}}}}},"]
    if venue: e.append(f"  {'booktitle' if et=='inproceedings' else ('howpublished' if et=='misc' else 'journal')} = {{{esc(venue)}}},")
    e.append(f"  year = {{{yr}}},")
    for k,ck in [('volume','volume'),('number','issue'),('pages','page')]:
        if m.get(ck): e.append(f"  {k} = {{{m[ck].replace('-','--')}}},")
    if r['doi']: e+= [f"  doi = {{{r['doi']}}},",f"  url = {{https://doi.org/{r['doi']}}},"]
    elif r.get('arxiv'): e+=[f"  eprint = {{{r['arxiv']}}},","  archiveprefix = {arXiv},",f"  url = {{https://arxiv.org/abs/{r['arxiv']}}},"]
    elif r.get('pmid'): e.append(f"  url = {{https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}}},")
    note=[f"{r['record_id']}; screening {r['reason'].split()[0]}"]
    if r.get('pmid'): note.append(f"PMID {r['pmid']}")
    if r.get('arxiv') and r['doi'] and not r['doi'].startswith('10.48550'): note.append(f"preprint arXiv:{r['arxiv']}")
    note.append('metadata from '+('Crossref' if m else '/'.join(r['sources']))+'; landing page not yet checked')
    e.append(f"  note = {{{esc('; '.join(note))}}}"); e.append('}')
    B.append('\n'.join(e))
BG=open('background.bib').read()
open(f'{OUT}/references.bib','w',encoding='utf-8').write('% Included records (title/abstract stage, provisional) from screening.csv, generated 2026-12-07.\n% Fields come from Crossref or the search APIs; check year and venue on the landing page before citing (protocol section 13).\n\n'+'\n\n'.join(B)+'\n\n% ---- Methodological and background dataset sources (not screened records) ----\n\n'+BG)
print('bib entries',len(B))
