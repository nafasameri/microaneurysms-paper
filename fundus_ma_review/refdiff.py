from pathlib import Path
import re
p=Path('fundus_ma_review');f=(p/'article_fa_expanded.md').read_text(encoding='utf8');e='\n'.join((p/x).read_text(encoding='utf8') for x in ['article_en_intro.md','article_en_recent.md','section_methods.md','section_evaluation.md','article_en_end.md']);u=lambda s:set(x.lower() for x in re.findall(r'\]\((https?://[^)]+)\)',s));print('FA only',*sorted(u(f)-u(e)),sep='\n')
