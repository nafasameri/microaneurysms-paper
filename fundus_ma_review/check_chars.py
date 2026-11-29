from docx import Document
for f in ['Complete_review_FA.docx','Complete_review_EN.docx']:
 d=Document('fundus_ma_review/'+f);print(f,'replacement_characters',sum(p.text.count('\ufffd') for p in d.paragraphs),'damaged_headers',[(p.text.encode('ascii','backslashreplace').decode()) for p in d.paragraphs if p.style.name.startswith('Heading') and '\ufffd' in p.text])
