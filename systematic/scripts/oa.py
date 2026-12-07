import json,re,urllib.request,urllib.parse,time,collections
from concurrent.futures import ThreadPoolExecutor
o=json.load(open('screened.json'))
OV={ # manual reviewer overrides after reading title+abstract
 'deep supervision with additional labels for retinal vessel segmentation':('exclude','E2 retinal vessel segmentation; no MA target (manual check)',''),
 'diabetic retinopathy classification using vision transformer: a strategy for small dataset':('exclude','E6 image-level DR classification; no MA detection/segmentation task (manual check)',''),
 'multimodal retinal disorder diagnosis dataset':('maybe','M8 fundus dataset; check whether MA-level labels are provided (manual check)','C'),
 'does the microaneurysm have to be distinguished from a similar-sized dot hemorrhage':('maybe','M7 grading-convention question; computational MA method unclear (manual check)',''),
 'code and results for "effect of htj2k':('maybe','M1 code/results record on compression and lesion segmentation; check MA-specific results (manual check)','B'),
 'deteksi microaneurysm':('exclude','E8 no English title (manual check)',''),
}
for r in o:
    tl=r['title'].lower()
    for k,v in OV.items():
        if tl.startswith(k): r['decision'],r['reason'],r['stream']=v; r['override']=True
    if r['decision']=='include' and re.search(r'progression of capillary hypoperfusion',tl): r['decision'],r['reason'],r['stream']='exclude','E4 clinical study (manual check)',''
o.sort(key=lambda r:(r.get('year') or 0, r['title'].lower()))
def surname(r):
    a=(r.get('authors') or [''])[0] or ''
    a=re.sub(r'[^\w\s\-]','',a,flags=re.U).strip()
    if not a: return 'Anon'
    toks=a.split()
    # pubmed/europepmc: "Last Fore"/"Last AB" -> first token; others "First Last" -> last token
    s = toks[0] if r.get('auth_src') in ('pubmed','europepmc') else toks[-1]
    import unicodedata
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
    s=re.sub(r'[^A-Za-z]','',s)
    return (s[:1].upper()+s[1:]) if s else 'Anon'
for r in o: r['auth_src']='pubmed' if 'pubmed' in r['sources'] else ('europepmc' if 'europepmc' in r['sources'] else 'other')
used=collections.Counter()
for i,r in enumerate(o,1):
    r['record_id']=f'MA{i:04d}'
for r in o:
    if r['decision'] in ('include','maybe'):
        k=f"{surname(r)}{r.get('year') or 'nd'}"; used[k]+=1
for r in o: r['bibkey']=''
seen=collections.Counter()
for r in o:
    if r['decision'] in ('include','maybe'):
        k=f"{surname(r)}{r.get('year') or 'nd'}"
        if used[k]>1: seen[k]+=1; k=k+'abcdefghijklmnopqrstuvwxyz'[seen[k]-1] if seen[k]<=26 else k+str(seen[k])
        r['bibkey']=k
# OpenAlex locations by DOI for include+maybe
UA={'User-Agent':'ma-review/1.0'}
def get(u):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read())
        except Exception as e: time.sleep(3*(i+1)); err=e
    print('fail',u[:100],err); return None
tgt=[r for r in o if r['decision'] in ('include','maybe')]
dois=[r['doi'] for r in tgt if r['doi'] and '|' not in r['doi'] and ',' not in r['doi']]
loc={}
for i in range(0,len(dois),50):
    d=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'doi:'+'|'.join(dois[i:i+50]),'per-page':50,'select':'doi,open_access,locations,best_oa_location,ids'}))
    if not d: continue
    for w in d['results']:
        k=(w.get('doi') or '').replace('https://doi.org/','').lower()
        urls=[l.get('pdf_url') for l in ([w.get('best_oa_location') or {}]+(w.get('locations') or [])) if l and l.get('pdf_url')]
        land=[l.get('landing_page_url') for l in (w.get('locations') or []) if l and l.get('is_oa') and l.get('landing_page_url')]
        loc[k]=dict(oa_status=(w.get('open_access') or {}).get('oa_status'),pdfs=list(dict.fromkeys(urls)),land=land,pmcid=((w.get('ids') or {}).get('pmcid') or '').rsplit('/',1)[-1].replace('PMC','') )
print('openalex locs',len(loc))
# PMCID via NCBI idconv for pmids
pm=[r['pmid'] for r in tgt if r.get('pmid') and not r.get('pmcid')]
for i in range(0,len(pm),150):
    d=get('https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/?'+urllib.parse.urlencode({'ids':','.join(pm[i:i+150]),'format':'json','tool':'ma-review'}))
    if not d: continue
    m={x.get('pmid'):x.get('pmcid') for x in d.get('records',[]) if x.get('pmcid')}
    for r in tgt:
        if r.get('pmid') in m: r['pmcid']=m[r['pmid']]
for r in tgt:
    L=loc.get(r['doi'],{})
    if L.get('pmcid') and not r.get('pmcid'): r['pmcid']='PMC'+L['pmcid']
    c=[]
    if r.get('pmcid'): c.append(('pmc_oa_s3',f"https://pmc-oa-opendata.s3.amazonaws.com/{r['pmcid']}.1/{r['pmcid']}.1.pdf"))
    for u in L.get('pdfs',[]): c.append(('openalex_location',u))
    for u in r.get('pdf_urls',[]): c.append(('openalex_primary' if 'openalex' in r['sources'] else 'search_record',u))
    if r.get('oa_url'): c.append(('openalex_oa_url',r['oa_url']))
    if r.get('arxiv'): c.append(('arxiv',f"https://arxiv.org/pdf/{r['arxiv']}"))
    seenu=set(); r['cands']=[(s,u) for s,u in c if u and not (u in seenu or seenu.add(u))]
    r['oa_status2']=L.get('oa_status') or r.get('oa_status') or ''
json.dump(o,open('final.json','w'),ensure_ascii=False)
print(collections.Counter(r['decision'] for r in o)); print('with candidates',sum(1 for r in tgt if r['cands']),'of',len(tgt))
