import json, time, csv, re, urllib.parse, urllib.request, datetime, xml.etree.ElementTree as ET, sys
UA={'User-Agent':'ma-review/1.0 (mailto:esarmadi@ut.ac.ir)'}
def get(url, tries=6, raw=False):
    for i in range(tries):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()
            return r if raw else json.loads(r)
        except Exception as e:
            print('retry',i,e,url[:120],file=sys.stderr); time.sleep(3*(i+1)**2 if '429' in str(e) else 3*(i+1))
    raise SystemExit('failed '+url)
START,END='2016-11-28','2026-12-07'
log=[]
def now(): return datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
def save(qid,recs): 
    with open(f'raw/{qid}.jsonl','w') as f:
        for r in recs: f.write(json.dumps(r,ensure_ascii=False)+'\n')
def L(qid,src,s,filt,hits,n,note=''):
    log.append(dict(query_id=qid,source=src,date_time_tehran=now(),exact_string=s,filters=filt,hits_reported=hits,records_retrieved=n,export_file=f'raw/{qid}.jsonl',notes=note)); print(qid,src,hits,n); json.dump(log[-1],open(f'logs/{qid}.json','w'),ensure_ascii=False)

def inv(ii):
    if not ii: return ''
    pos=[]; [pos.extend((p,w) for p in ps) for w,ps in ii.items()]
    return ' '.join(w for p,w in sorted(pos))
# ---------- OpenAlex
OA={'OA1':'(microaneurysm OR microaneurysms OR "micro-aneurysm" OR "micro-aneurysms" OR "red lesion" OR "red lesions") AND (fundus OR retina OR retinal OR "diabetic retinopathy") AND (segmentation OR segment OR detection OR detect OR localization OR "deep learning" OR "machine learning" OR "neural network" OR convolutional OR automatic OR automated)',
    'OA2':'("lesion segmentation" OR "lesions segmentation" OR "multi-lesion" OR "multi-lesion segmentation" OR "lesion detection") AND ("diabetic retinopathy" OR fundus) AND (deep OR network OR segmentation)'}
for qid,s in OA.items():
    import os
    if os.path.exists(f'logs/{qid}.json'): continue
    recs=[];page=1;hits=None
    while True:
        d=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':f'title_and_abstract.search:{s},from_publication_date:{START},to_publication_date:{END}','per-page':200,'page':page,'select':'id,doi,title,publication_year,publication_date,type,authorships,primary_location,abstract_inverted_index,open_access,best_oa_location,ids,language'}))
        hits=d['meta']['count']; page+=1
        for w in d['results']:
            pl=w.get('primary_location') or {}; src=(pl.get('source') or {})
            recs.append(dict(src='openalex',qid=qid,openalex=w['id'],doi=(w.get('doi') or '').replace('https://doi.org/',''),title=w.get('title') or '',year=w.get('publication_year'),date=w.get('publication_date'),type=w.get('type'),
              authors=[a['author']['display_name'] for a in w.get('authorships',[])],venue=src.get('display_name') or '',abstract=inv(w.get('abstract_inverted_index')),
              pmid=(w.get('ids') or {}).get('pmid','').replace('https://pubmed.ncbi.nlm.nih.gov/',''),oa_status=(w.get('open_access') or {}).get('oa_status'),oa_url=(w.get('open_access') or {}).get('oa_url'),
              pdf_url=((w.get('best_oa_location') or {}).get('pdf_url')),lang=w.get('language')))
        if not d['results'] or len(recs)>=hits: break
    save(qid,recs); L(qid,'OpenAlex',s,f'title_and_abstract.search; from_publication_date {START}; to_publication_date {END}',hits,len(recs))
# ---------- PubMed
PM={'PM1':'(microaneurysm*[tiab] OR "micro-aneurysm*"[tiab] OR "red lesion*"[tiab]) AND (fundus[tiab] OR retina*[tiab] OR "diabetic retinopathy"[tiab]) AND (segment*[tiab] OR detect*[tiab] OR locali*[tiab] OR "deep learning"[tiab] OR "machine learning"[tiab] OR "neural network*"[tiab] OR convolutional[tiab] OR automat*[tiab])',
    'PM2':'("lesion segmentation"[tiab] OR "lesions segmentation"[tiab] OR "multi-lesion"[tiab] OR "lesion detection"[tiab]) AND ("diabetic retinopathy"[tiab] OR fundus[tiab]) AND (deep[tiab] OR network*[tiab] OR segmentation[tiab])'}
E='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
for qid,s in PM.items():
    import os
    if os.path.exists(f'logs/{qid}.json'): continue
    term=s+f' AND ("{START.replace("-","/")}"[dp] : "{END.replace("-","/")}"[dp])'
    d=get(E+'esearch.fcgi?'+urllib.parse.urlencode({'db':'pubmed','term':term,'retmax':10000,'retmode':'json'}))
    ids=d['esearchresult']['idlist']; hits=d['esearchresult']['count']; recs=[]
    for i in range(0,len(ids),200):
        x=get(E+'efetch.fcgi?'+urllib.parse.urlencode({'db':'pubmed','id':','.join(ids[i:i+200]),'retmode':'xml'}),raw=True); time.sleep(0.4)
        for a in ET.fromstring(x).findall('.//PubmedArticle'):
            m=a.find('MedlineCitation'); art=m.find('Article')
            t=''.join(art.find('ArticleTitle').itertext()) if art.find('ArticleTitle') is not None else ''
            ab=' '.join(''.join(p.itertext()) for p in art.findall('Abstract/AbstractText'))
            doi=''
            for aid in a.findall('PubmedData/ArticleIdList/ArticleId'):
                if aid.get('IdType')=='doi': doi=aid.text or ''
            if not doi:
                for el in art.findall('ELocationID'):
                    if el.get('EIdType')=='doi': doi=el.text or ''
            yr=a.findtext('.//PubDate/Year') or (a.findtext('.//PubDate/MedlineDate') or '')[:4]
            au=[(x.findtext('LastName') or '')+' '+(x.findtext('ForeName') or '') for x in art.findall('AuthorList/Author')]
            pts=[p.text for p in art.findall('PublicationTypeList/PublicationType')]
            recs.append(dict(src='pubmed',qid=qid,pmid=m.findtext('PMID'),doi=doi,title=t,year=int(yr) if yr.isdigit() else None,authors=[x.strip() for x in au],venue=art.findtext('Journal/Title') or '',abstract=ab,pubtypes=pts))
    save(qid,recs); L(qid,'PubMed (E-utilities)',term,'[dp] date range in string',hits,len(recs))
# ---------- Europe PMC
EP={'EP1':'(microaneurysm* OR "micro-aneurysm*" OR "red lesion*") AND (fundus OR retina* OR "diabetic retinopathy") AND (segment* OR detect* OR locali* OR "deep learning" OR "machine learning" OR "neural network*" OR convolutional OR automat*)',
    'EP2':'("lesion segmentation" OR "lesions segmentation" OR "multi-lesion" OR "lesion detection") AND ("diabetic retinopathy" OR fundus) AND (deep OR network* OR segmentation)'}
for qid,s in EP.items():
    import os
    if os.path.exists(f'logs/{qid}.json'): continue
    q=f'(TITLE_ABS:({s})) AND (FIRST_PDATE:[{START} TO {END}])'
    q=f'({s.replace("(","(").strip()}) AND FIRST_PDATE:[{START} TO {END}]'
    # restrict to title/abstract via ABSTRACT/TITLE fields
    q='(TITLE:('+s+') OR ABSTRACT:('+s+')) AND FIRST_PDATE:['+START+' TO '+END+']'
    cur='*';recs=[];hits=None
    while True:
        d=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode({'query':q,'format':'json','pageSize':250,'cursorMark':cur,'resultType':'core'}))
        hits=d['hitCount']
        for r in d['resultList']['result']:
            recs.append(dict(src='europepmc',qid=qid,epmc_id=r.get('source','')+':'+str(r.get('id')),pmid=r.get('pmid',''),pmcid=r.get('pmcid',''),doi=r.get('doi',''),title=r.get('title',''),year=int(r['pubYear']) if r.get('pubYear','').isdigit() else None,
              authors=[a.get('fullName','') for a in (r.get('authorList') or {}).get('author',[])],venue=((r.get('journalInfo') or {}).get('journal') or {}).get('title','') or r.get('bookOrReportDetails',{}).get('publisher',''),abstract=re.sub('<[^>]+>','',r.get('abstractText','') or ''),
              pubtypes=(r.get('pubTypeList') or {}).get('pubType',[]),is_preprint=r.get('source')=='PPR',oa=r.get('isOpenAccess'),
              ft_urls=[u.get('url') for u in (r.get('fullTextUrlList') or {}).get('fullTextUrl',[]) if u.get('documentStyle')=='pdf']))
        nc=d.get('nextCursorMark')
        if not d['resultList']['result'] or not nc or nc==cur or len(recs)>=hits: break
        cur=nc
    save(qid,recs); L(qid,'Europe PMC (REST)',q,'TITLE/ABSTRACT fields; FIRST_PDATE range',hits,len(recs))
# ---------- arXiv
AX={'AX1':'(abs:microaneurysm OR abs:microaneurysms OR abs:"micro-aneurysm" OR ti:microaneurysm OR ti:microaneurysms OR abs:"red lesion" OR abs:"red lesions")',
    'AX2':'(abs:"lesion segmentation" AND (abs:fundus OR abs:"diabetic retinopathy"))'}
ns={'a':'http://www.w3.org/2005/Atom','x':'http://a9.com/-/spec/opensearch/1.1/','arxiv':'http://arxiv.org/schemas/atom'}
for qid,s in AX.items():
    import os
    if os.path.exists(f'logs/{qid}.json'): continue
    recs=[];start=0
    while True:
        x=get('https://export.arxiv.org/api/query?'+urllib.parse.urlencode({'search_query':s,'start':start,'max_results':200}),raw=True); time.sleep(3)
        root=ET.fromstring(x); hits=int(root.findtext('x:totalResults',namespaces=ns)); es=root.findall('a:entry',ns)
        for e in es:
            pub=e.findtext('a:published',namespaces=ns)[:10]
            if pub<START: continue
            aid=e.findtext('a:id',namespaces=ns).split('/abs/')[-1]
            recs.append(dict(src='arxiv',qid=qid,arxiv=re.sub(r'v\d+$','',aid),doi=e.findtext('arxiv:doi',namespaces=ns) or '',title=' '.join(e.findtext('a:title',namespaces=ns).split()),year=int(pub[:4]),date=pub,
               authors=[a.findtext('a:name',namespaces=ns) for a in e.findall('a:author',ns)],venue='arXiv',abstract=' '.join(e.findtext('a:summary',namespaces=ns).split()),is_preprint=True,pdf_url=f'https://arxiv.org/pdf/{aid}'))
        start+=200
        if start>=hits or not es: break
    save(qid,recs); L(qid,'arXiv API',s,f'published >= {START} (applied client-side)',hits,len(recs),'hits_reported is all years; records_retrieved after date filter')
# ---------- Crossref
for qid,s in {'CR1':'microaneurysm','CR2':'microaneurysms'}.items():
    import os
    if os.path.exists(f'logs/{qid}.json'): continue
    recs=[];cur='*'
    while True:
        d=get('https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':s,'filter':f'from-pub-date:{START},until-pub-date:{END}','rows':1000,'cursor':cur,'select':'DOI,title,author,issued,container-title,abstract,type,link'}))
        m=d['message']; hits=m['total-results']
        for w in m['items']:
            yr=((w.get('issued') or {}).get('date-parts') or [[None]])[0][0]
            recs.append(dict(src='crossref',qid=qid,doi=w['DOI'],title=(w.get('title') or [''])[0],year=yr,type=w.get('type'),authors=[(a.get('given','')+' '+a.get('family','')).strip() for a in w.get('author',[])],
              venue=(w.get('container-title') or [''])[0],abstract=re.sub('<[^>]+>','',w.get('abstract','') or '')))
        if not m['items'] or len(recs)>=hits: break
        cur=m['next-cursor']
    save(qid,recs); L(qid,'Crossref REST',s,f'query.bibliographic; from-pub-date {START}; until-pub-date {END}',hits,len(recs),'relevance query, no Boolean; title/abstract relevance applied at screening')
# ---------- Semantic Scholar bulk
SS={'SS1':'(microaneurysm | microaneurysms | "micro-aneurysm" | "red lesion" | "red lesions") + (fundus | retina | retinal | "diabetic retinopathy") + (segmentation | detection | localization | "deep learning" | "neural network" | convolutional | automatic | automated)'}
for qid,s in SS.items():
    import os
    if os.path.exists(f'logs/{qid}.json'): continue
    recs=[];tok=None;hits=None
    try:
        while True:
            p={'query':s,'fields':'title,year,externalIds,abstract,authors,venue,publicationDate,openAccessPdf,publicationTypes','publicationDateOrYear':f'{START}:{END}'}
            if tok: p['token']=tok
            d=get('https://api.semanticscholar.org/graph/v1/paper/search/bulk?'+urllib.parse.urlencode(p),tries=8); time.sleep(4)
            hits=d.get('total')
            for w in d.get('data',[]):
                ex=w.get('externalIds') or {}
                recs.append(dict(src='s2',qid=qid,s2=w.get('paperId'),doi=ex.get('DOI',''),arxiv=ex.get('ArXiv',''),pmid=ex.get('PubMed',''),title=w.get('title') or '',year=w.get('year'),authors=[a.get('name') for a in w.get('authors') or []],
                  venue=w.get('venue') or '',abstract=w.get('abstract') or '',pdf_url=(w.get('openAccessPdf') or {}).get('url'),pubtypes=w.get('publicationTypes')))
            tok=d.get('token')
            if not tok: break
        save(qid,recs); L(qid,'Semantic Scholar (graph bulk search)',s,f'publicationDateOrYear {START}:{END}',hits,len(recs))
    except SystemExit as e:
        save(qid,recs); L(qid,'Semantic Scholar (graph bulk search)',s,f'publicationDateOrYear {START}:{END}','',len(recs),f'FAILED: {e} (HTTP 429 without API key)')

