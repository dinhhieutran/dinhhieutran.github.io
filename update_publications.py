"""Regenerate the static publication list from publications.tsv."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import re
root=Path(__file__).resolve().parent
items=[]
statuses={'published':'','accepted':'Accepted','under-review':'Under review','submitted':'Submitted','revision':'Under revision'}
for line in (root/'publications.tsv').read_text(encoding='utf-8').splitlines():
    if not line.strip(): continue
    year,kind,selected,status,title,authors,venue,doi=line.split('|')
    if status == 'deleted': continue
    if status not in statuses: raise ValueError(f'Unknown publication status: {status}')
    review=status in ('under-review','submitted','revision')
    url='https://doi.org/'+doi if doi else ('https://orbilu.uni.lu/handle/10993/70377' if review and title.startswith('Fast and Universal Helstrom Error Evaluation') else '' if review else 'https://scholar.google.com/scholar?q='+quote(title))
    label='DOI ›' if doi else 'Preprint ›' if review else 'Find paper ›'
    heading=f'<a href="{escape(url,quote=True)}">{escape(title)}</a>' if url else escape(title)
    action=f'<a class="pub-action" href="{escape(url,quote=True)}" aria-label="{escape(label+" "+title,quote=True)}">{label}</a>' if url else ''
    auth=escape(authors).replace('Dinh-Hieu Tran','<strong>Dinh-Hieu Tran</strong>')
    badge=f' <span class="pub-status">· {statuses[status]}</span>' if statuses[status] else ''
    items.append(f'<article class="publication" data-kind="{kind}" data-status="{status}" data-review="{str(review).lower()}" data-selected="{str(selected=="yes").lower()}"><div class="pub-year">{("Manuscript" if review else year)}</div><div><h3>{heading}</h3><p class="pub-authors">{auth}</p><p class="pub-venue">{escape(venue)}{badge}</p></div>{action}</article>')
p=root/'index.html'; txt=p.read_text(encoding='utf-8')
block='<!-- PUBLICATIONS START -->\n'+'\n'.join(items)+'\n<!-- PUBLICATIONS END -->'
if '<!-- PUBLICATIONS -->' in txt: txt=txt.replace('<!-- PUBLICATIONS -->',block)
else: txt=re.sub(r'<!-- PUBLICATIONS START -->.*?<!-- PUBLICATIONS END -->',lambda _:block,txt,flags=re.S)
p.write_text(txt,encoding='utf-8')
print(f'Rendered {len(items)} publications and manuscripts')
