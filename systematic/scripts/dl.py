import json,subprocess,os,re,datetime
from concurrent.futures import ThreadPoolExecutor
o=json.load(open('final.json'))
tgt=[r for r in o if r['decision'] in ('include','maybe') and r['cands']]
tgt.sort(key=lambda r: r['decision']!='include')
def words(s): return set(w for w in re.findall(r'[a-z0-9]{4,}',s.lower()))
def one(r):
    out=f"pdfs/{r['bibkey']}.pdf"; tried=[]
    if os.path.exists(out) and open(out,'rb').read(4)==b'%PDF':
        tried.append('already on disk')
    else:
      for src,u in r['cands'][:5]:
        tmp=out+'.part'
        p=subprocess.run(['curl','-sL','-m','60','--max-filesize','80000000','-A','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36','-H','Accept: application/pdf,*/*','-o',tmp,'-w','%{http_code}|%{content_type}|%{url_effective}',u],capture_output=True,text=True)
        info=p.stdout
        ok=os.path.exists(tmp) and os.path.getsize(tmp)>1000 and open(tmp,'rb').read(5)==b'%PDF-'
        if ok:
            os.replace(tmp,out); r['dl_src']=src; r['dl_url']=u; break
        tried.append(f"{src}: not a PDF or failed (http|ctype={info.split('|')[0]}|{info.split('|')[1] if '|' in info else ''})")
        if os.path.exists(tmp): os.remove(tmp)
    r['dl_tried']=tried
    if os.path.exists(out):
        pages=re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',out],capture_output=True,text=True).stdout)
        txt=subprocess.run(['pdftotext','-l','2',out,'-'],capture_output=True,text=True).stdout
        tw=words(r['title']); ov=len(tw & words(txt))/max(1,len(tw))
        r['dl_ok']=True; r['dl_pages']=int(pages.group(1)) if pages else None; r['dl_bytes']=os.path.getsize(out); r['dl_overlap']=round(ov,2)
    else: r['dl_ok']=False
    return r['bibkey'],r['dl_ok']
with ThreadPoolExecutor(10) as ex:
    res=list(ex.map(one,tgt))
m={r['record_id']:r for r in tgt}
for r in o:
    if r['record_id'] in m: r.update(m[r['record_id']])
json.dump(o,open('final.json','w'),ensure_ascii=False)
print('downloaded',sum(1 for _,ok in res if ok),'of',len(res))
