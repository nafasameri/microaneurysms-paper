from docx import Document
from pathlib import Path
import re
for fn in ('Complete_review_FA.docx','Complete_review_EN.docx'):
 d=Document('fundus_ma_review/'+fn); paras=[p.text for p in d.paragraphs]; headers=[p.text for p in d.paragraphs if p.style.name.startswith('Heading')];refs=[t for t in paras if re.match(r'^\d+\. ',t) and 'http' in t]; inv=sum(1 for p in d.paragraphs if p._p.xpath('.//w:hyperlink'));sup=sum(1 for p in d.paragraphs for r in p.runs if r.font.superscript);print(fn, 'paragraphs',len(paras),'tables',len(d.tables),'headings',len(headers),'refs',len(refs),'superscripts',sup,'inventory links',inv,'placeholders',sum('to verify' in t for t in refs));
 Path('fundus_ma_review/'+fn+'.ref_audit.txt').write_text('\n'.join(refs),encoding='utf8')
