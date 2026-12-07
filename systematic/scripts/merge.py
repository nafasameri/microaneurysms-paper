import json,glob,re,unicodedata,collections
recs=[]
for f in sorted(glob.glob('raw/*.jsonl')):
    for l in open(f): recs.append(json.loads(l))
for r in json.load(open('../stage/ma/enriched.json')):
    recs.append(dict(src='prior-catalog',qid='PRIOR',openalex=r.get('openalex'),doi=(r.get('doi') or '').replace('https://doi.org/',''),title=r.get('title') or '',year=r.get('year'),date=r.get('date'),authors=r.get('authors') or [],abstract=r.get('abstract') or '',pdf_url=(r.get('pdf_urls') or '').split(' | ')[0] or None,prior_file=r.get('file') or ''))
def nd(d):
    d=(d or '').lower().strip(); d=re.sub(r'^https?://(dx\.)?doi\.org/','',d); return d
def nt(t):
    t=unicodedata.normalize('NFKD',re.sub('<[^>]+>','',t or '')).lower(); return re.sub(r'[^a-z0-9]','',t)
for i,r in enumerate(recs):
    r['i']=i; r['doi']=nd(r.get('doi')); r['nt']=nt(r.get('title'))
    m=re.match(r'10\.48550/arxiv\.(.+)',r['doi'])
    if m and not r.get('arxiv'): r['arxiv']=m.group(1)
    if r.get('arxiv'): r['arxiv']=re.sub(r'v\d+$','',r['arxiv'].lower())
    # bioRxiv/medRxiv/SSRN/Research Square/preprints.org DOIs mark preprints
    if re.match(r'10\.(1101|21203|2139|20944|48550|36227|22541)/',r['doi']) or r.get('type') in ('preprint','posted-content'): r['is_preprint']=True
par=list(range(len(recs)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
def u(a,b): par[f(a)]=f(b)
keys=collections.defaultdict(list)
for r in recs:
    if r['doi']: keys['d:'+r['doi']].append(r['i'])
    if r.get('pmid'): keys['p:'+str(r['pmid'])].append(r['i'])
    if r.get('arxiv'): keys['a:'+r['arxiv']].append(r['i'])
    if len(r['nt'])>25: keys['t:'+r['nt']].append(r['i'])
    if r.get('openalex'): keys['o:'+r['openalex']].append(r['i'])
for k,v in keys.items():
    for x in v[1:]: u(v[0],x)
# fuzzy title merge for near-identical titles (preprint vs published wording changes)
from rapidfuzz import fuzz, process
groups=collections.defaultdict(list)
for r in recs: groups[f(r['i'])].append(r['i'])
reps=[(g, max((recs[i]['nt'] for i in m),key=len)) for g,m in groups.items()]
reps=[x for x in reps if len(x[1])>30]
titles=[t for _,t in reps]; fuzzy_pairs=[]
NOTICE=re.compile(r'^(correction|corrigendum|erratum|retraction|retracted|comment|commentson|reply|expressionofconcern|withdrawn)')
def fa(g):
    for i in groups[g]:
        a=recs[i].get('authors') or []
        if a: return nt(a[0].split()[-1] if recs[i]['src']!='pubmed' else a[0].split()[0])
    return ''
def pre(g): return any(recs[i].get('is_preprint') for i in groups[g])
for a,(g,t) in enumerate(reps):
    for t2,score,b in process.extract(t,titles,scorer=fuzz.ratio,limit=4,score_cutoff=93):
        g2=reps[b][0]
        if b==a or f(g2)==f(g) or NOTICE.match(t) or NOTICE.match(t2): continue
        if (pre(g) or pre(g2)) and fa(g) and fa(g)==fa(g2):
            fuzzy_pairs.append((t,t2,score)); u(g,g2)
groups=collections.defaultdict(list)
for r in recs: groups[f(r['i'])].append(recs[r['i']])
print('raw',len(recs),'unique',len(groups),'fuzzy merges',len(fuzzy_pairs))
json.dump(fuzzy_pairs,open('fuzzy_pairs.json','w'),indent=0)
out=[]
srcpri={'pubmed':0,'europepmc':1,'openalex':2,'s2':3,'crossref':4,'prior-catalog':5,'arxiv':6}
for g,m in groups.items():
    pub=[r for r in m if not r.get('is_preprint')]; pre=[r for r in m if r.get('is_preprint')]
    base=sorted(pub or pre,key=lambda r:(srcpri[r['src']],-len(r.get('abstract') or '')))[0]
    absb=max((r.get('abstract') or '' for r in (pub or m)),key=len) or max((r.get('abstract') or '' for r in m),key=len)
    dois=sorted({r['doi'] for r in m if r['doi']})
    pubdois=sorted({r['doi'] for r in pub if r['doi'] and not re.match(r'10\.(48550|1101|21203|2139|20944|36227|22541)/',r['doi'])})
    yrs=[r.get('year') for r in pub if r.get('year')] or [r.get('year') for r in m if r.get('year')]
    rec=dict(title=re.sub('<[^>]+>','',base['title']).strip(),doi=pubdois[0] if pubdois else (dois[0] if dois else ''),all_dois=dois,
        year=min(yrs) if yrs else None, date=min([r['date'] for r in m if r.get('date')] or ['']),
        authors=next((r['authors'] for r in sorted(m,key=lambda r:srcpri[r['src']]) if r.get('authors')),[]),
        venue=next((r.get('venue') for r in sorted(pub or m,key=lambda r:srcpri[r['src']]) if r.get('venue')),''),
        abstract=absb, pmid=next((str(r['pmid']) for r in m if r.get('pmid')),''), pmcid=next((r['pmcid'] for r in m if r.get('pmcid')),''),
        arxiv=next((r['arxiv'] for r in m if r.get('arxiv')),''), openalex=next((r['openalex'] for r in m if r.get('openalex')),''),
        sources=sorted({r['src'] for r in m}), queries=sorted({r['qid'] for r in m}),
        has_published=bool(pub), has_preprint=bool(pre), preprint_published_pair=bool(pub and pre),
        pubtypes=sorted({str(p) for r in m for p in (r.get('pubtypes') or [])}), types=sorted({str(r.get('type')) for r in m if r.get('type')}),
        lang=next((r.get('lang') for r in m if r.get('lang')),''),
        oa_status=next((r.get('oa_status') for r in m if r.get('oa_status')),''),
        pdf_urls=list(dict.fromkeys([u for r in m for u in ([r.get('pdf_url')]+(r.get('ft_urls') or [])) if u])),
        oa_url=next((r.get('oa_url') for r in m if r.get('oa_url')),''),prior_file=next((r.get('prior_file') for r in m if r.get('prior_file')),''),n_raw=len(m))
    out.append(rec)
json.dump(out,open('merged.json','w'),ensure_ascii=False)
c=collections.Counter(q for r in out for q in r['queries']); print(c)
print('pairs',sum(r['preprint_published_pair'] for r in out))
