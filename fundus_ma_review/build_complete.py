from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
import re,json,os
from pathlib import Path
P=Path('fundus_ma_review'); a=json.loads((P/'enriched.json').read_text(encoding='utf-8-sig')); extra=json.loads((P/'extra_references.json').read_text(encoding='utf-8-sig'))
meta={}
for x in a:
 if x.get('doi'):meta[x['doi'].lower()]=x
meta.update({k.lower():v for k,v in extra.items()})
meta['https://proceedings.mlr.press/v121/andersen20a.html']={'title':'Comparing Objective Functions for Segmentation and Detection of Microaneurysms in Retinal Images','authors':['Jakob K H Andersen','Jakob Grauslund','Thiusius R Savarimuthu'],'source':'Proceedings of the Third Conference on Medical Imaging with Deep Learning','year':2020,'volume':'121','pages':'19–32','doi':'https://proceedings.mlr.press/v121/andersen20a.html'}
EN=(P/'article_en_intro.md').read_text(encoding='utf-8-sig')+'\n'+(P/'section_methods.md').read_text(encoding='utf-8-sig').replace('# Methods for microaneurysm segmentation and their critical comparison','## Methods for microaneurysm segmentation and critical comparison',1)+'\n'+(P/'article_en_recent.md').read_text(encoding='utf-8-sig')+'\n'+(P/'section_evaluation.md').read_text(encoding='utf-8-sig').replace('# Datasets annotation and evaluation of microaneurysm segmentation','## Datasets annotation and evaluation of microaneurysm segmentation',1)+'\n'+(P/'article_en_end.md').read_text(encoding='utf-8-sig')
FA=(P/'article_fa_expanded.md').read_text(encoding='utf-8-sig')
# Correct a false implication: target-domain paper included limited quantitative analysis.
EN=EN.replace('evaluated a model developed with diabetic retinopathy images on leukemic retinopathy images as a qualitative inter-disease proof of concept','evaluated a model developed with diabetic retinopathy images on leukemic retinopathy images using qualitative review and limited quantitative analysis')
EN=EN.replace('Their reported domain-transfer illustrations involved two target-domain images, even though many patches were extracted.','Their target-domain analysis involved two target-domain images from which 442 patches were extracted.')
# Include compact direct comparisons within the English manuscript.
table='''\n## Selected reported outcomes and their limits\n\nThe following examples use author-reported estimates; they are not a league table. Different segmentation, detection and validation protocols preclude direct rankings.\n\n| Study | Dataset and endpoint | Reported outcome | Principal qualification |\n|---|---|---|---|\n| Long et al. 2020 | E-ophtha MA and DIARETDB1; detection | FROC 0.374 and 0.210 | Matching rules and FPI operating points matter |\n| Yin et al. 2023 | IDRiD; multi-lesion segmentation | MA AUPR 0.5254 | MA result differs from multiclass average |\n| Raudonis et al. 2023 | Private images; patch ensemble | Dice 0.95 and IoU 0.91 | Random patch split creates potential image-level dependence |\n| Lu et al. 2024 | IDRiD; MA segmentation | IoU 0.3003 and F1 0.4821 in reported setting | Preprocessing and split need matching |\n| Wu and Jiao 2024 | E-ophtha MA and DDR; MA detection | FROC 0.535 and 0.259 | FROC and Dice are different endpoints |\n| Tahir et al. 2025 | IDRiD and E-ophtha; MA | Sensitivity 0.81 and 0.59 | Causes of the difference are not identified by the scores alone |\n| Atada et al. 2026 | Selected 100 images, IDRiD and DDR | Dice 0.769 and IoU 0.632 | Selection and independence of the evaluation sample require scrutiny |\n'''
EN=EN.replace('\n# Datasets annotation and evaluation',table+'\n# Datasets annotation and evaluation') if '\n# Datasets annotation and evaluation' in EN else EN.replace('\n## Datasets annotation and evaluation',table+'\n## Datasets annotation and evaluation')
font_latin='Times New Roman';font_fa='Arial'
def run_font(run,fa=False):
 run.font.name=font_fa if fa else font_latin;run._element.get_or_add_rPr().rFonts.set(qn('w:cs'),font_fa if fa else font_latin)
def setrtl(p,fa):
 if fa:
  p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
  el=p._p.get_or_add_pPr();b=OxmlElement('w:bidi');el.append(b)
def superscript(p,n):
 r=p.add_run(str(n));r.font.superscript=True;run_font(r)
def addtext(p,text,fa):
 # Avoid forcing Latin/DOI text into RTL runs.
 for piece in re.split(r'([\u0600-\u06ff][\u0600-\u06ff\s،؛؟‌]*)',text):
  if not piece:continue
  r=p.add_run(piece);run_font(r,fa and bool(re.search('[\u0600-\u06ff]',piece)))
  if fa and re.search('[\u0600-\u06ff]',piece):r._element.get_or_add_rPr().append(OxmlElement('w:rtl'))
def repeat_header(row):
 trPr=row._tr.get_or_add_trPr();v=OxmlElement('w:tblHeader');v.set(qn('w:val'),'true');trPr.append(v)
def add_hyperlink(p,label,url):
 part=p.part;rid=part.relate_to(url,RELATIONSHIP_TYPE.HYPERLINK,is_external=True);hyper=OxmlElement('w:hyperlink');hyper.set(qn('r:id'),rid);r=OxmlElement('w:r');pr=OxmlElement('w:rPr');r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);hyper.append(r);p._p.append(hyper)
def write_doc(md,fa,filename):
 d=Document();sec=d.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=sec.bottom_margin=Inches(.8);sec.left_margin=sec.right_margin=Inches(.9)
 for n in ['Normal','Title','Heading 1','Heading 2']:
  s=d.styles[n];s.font.name=font_fa if fa else font_latin;s.font.color.rgb=RGBColor(0,0,0);s._element.get_or_add_rPr().rFonts.set(qn('w:cs'),font_fa if fa else font_latin)
 d.styles['Normal'].font.size=Pt(11);d.styles['Normal'].paragraph_format.line_spacing=1.2;d.styles['Normal'].paragraph_format.space_after=Pt(7)
 d.styles['Title'].font.size=Pt(19);d.styles['Heading 1'].font.size=Pt(13);d.styles['Heading 2'].font.size=Pt(11.5)
 d.styles['Heading 1'].paragraph_format.space_before=Pt(14);d.styles['Heading 1'].paragraph_format.space_after=Pt(5)
 # page number, discreet and neutral
 footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=footer.add_run();fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');r._r.addnext(fld)
 ref_order=[];ref_index={}
 def inlines(p,s,as_fa):
  s=s.replace('**','').replace('`','')
  pos=0
  for m in re.finditer(r'\[([^\]]+)\]\((https?://[^)]+)\)',s):
   addtext(p,s[pos:m.start()],as_fa);u=m.group(2).rstrip('.');key=u.lower()
   if key not in ref_index:ref_index[key]=len(ref_order)+1;ref_order.append(u)
   superscript(p,ref_index[key]);pos=m.end()
  addtext(p,s[pos:],as_fa)
 lines=md.splitlines();i=0
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    l=lines[i].strip();i+=1
    if re.match(r'^\|[\s:|\-]+\|$',l):continue
    rows.append([x.strip() for x in l.strip('|').split('|')])
   if not rows:continue
   count=max(map(len,rows));tab=d.add_table(rows=0,cols=count);tab.alignment=WD_TABLE_ALIGNMENT.CENTER;tab.style='Table Grid';tab.autofit=True
   for ri,row in enumerate(rows):
    cells=tab.add_row().cells
    if ri==0:repeat_header(tab.rows[-1])
    for ci,val in enumerate(row):
     cell=cells[ci];cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;p=cell.paragraphs[0];setrtl(p,fa);p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1.05;inlines(p,val,fa)
     if ri==0:
      sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E9EDF2');cell._tc.get_or_add_tcPr().append(sh)
     for r in p.runs:r.font.size=Pt(8.5);r.bold=ri==0
   d.add_paragraph('');continue
  if line.startswith('# '):
   p=d.add_paragraph(style='Title');setrtl(p,fa);addtext(p,line[2:].replace(':',''),fa);p.paragraph_format.keep_with_next=True
   p=d.add_paragraph('نام نویسندگان و وابستگی سازمانی: برای تکمیل توسط نویسندگان' if fa else 'Author names and affiliations: to be completed by the authors');setrtl(p,fa);p.runs[0].italic=True;p.paragraph_format.space_after=Pt(14);i+=1;continue
  if line.startswith('## '):
   p=d.add_paragraph(style='Heading 1');setrtl(p,fa);inlines(p,line[3:],fa);p.paragraph_format.keep_with_next=True;i+=1;continue
  if line.startswith('### '):
   p=d.add_paragraph(style='Heading 2');setrtl(p,fa);inlines(p,line[4:],fa);p.paragraph_format.keep_with_next=True;i+=1;continue
  p=d.add_paragraph();setrtl(p,fa);inlines(p,line,fa);i+=1
 d.add_page_break();p=d.add_paragraph('منابع' if fa else 'References',style='Heading 1');setrtl(p,fa)
 for n,u in enumerate(ref_order,1):
  x=meta.get(u.lower());p=d.add_paragraph();p.paragraph_format.space_after=Pt(5);p.paragraph_format.line_spacing=1.05
  if x:
   authors=x.get('authors') or [];name=', '.join(authors[:3])+(' et al.' if len(authors)>3 else '') if authors else 'Author information to verify'
   title=x.get('title') or 'Title to verify';source=x.get('source') or 'Source to verify';yr=x.get('year') or '';vol=x.get('volume') or '';pages=x.get('pages') or '';text=f'{n}. {name}. {title}. {source} {vol}, {pages} ({yr}). {u}'
  else:text=f'{n}. Reference details to verify. {u}'
  r=p.add_run(text);run_font(r);r.font.size=Pt(9)
 # Transparent working inventory, not a list of included studies.
 d.add_page_break();p=d.add_paragraph('پیوست فهرست رکوردهای جست‌وجوی اولیه' if fa else 'Appendix preliminary search inventory',style='Heading 1');setrtl(p,fa)
 note=('این ۱۵۱ رکورد حاصل جست‌وجوی اکتشافی و پالایش خودکار هستند، نه مطالعات واردشده به مرور. رکوردهای تکراری، مرور، تشخیص و موارد خارج از دامنه نیز در آن وجود دارد؛ عنوان هر رکورد به منبع نمایه‌شده پیوند دارد. غربالگری و بررسی متن کامل این پیوست تکمیل نشده است.' if fa else 'These 151 records are the exploratory, automatically filtered candidate inventory, not the included-study count. Duplicates, reviews, detection-only studies and out-of-scope modalities remain. Titles link to indexed sources; screening and full-text assessment are incomplete.')
 p=d.add_paragraph();setrtl(p,fa);addtext(p,note,fa)
 for idx,x in enumerate(a,1):
  p=d.add_paragraph();p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1.0
  names=x.get('authors') or [];lead=names[0]+' et al.' if len(names)>1 else (names[0] if names else 'Author to verify')
  p.add_run(f'{idx}. {lead} ({x.get("year","")}). ');add_hyperlink(p,x.get('title','Untitled'),x.get('doi') or x.get('landing') or x.get('openalex'))
  for r in p.runs:run_font(r);r.font.size=Pt(8.5)
 d.save(str(P/filename));print(filename,'refs',len(ref_order),'words',len(md.split()),'candidates',len(a),'unknown references', [u for u in ref_order if u.lower() not in meta])
write_doc(FA,True,'Complete_review_FA.docx');write_doc(EN,False,'Complete_review_EN.docx')

