import re,json,pathlib
p=pathlib.Path('fundus_ma_review')
for f in ['section_methods.md','section_evaluation.md','article_fa_expanded.md']:
 s=(p/f).read_text('utf-8-sig'); u=list(dict.fromkeys(re.findall(r'\]\((https?://[^)]+)\)',s)));print(f,len(u));print('\n'.join(u))
