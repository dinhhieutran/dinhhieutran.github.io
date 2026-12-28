"""Publish the editable index as a set of independent static pages.

Run after update_publications.py and after copying assets, admin, and script.js
into the output directory. The repository index remains the single source
of truth for the existing administration editor.
"""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import argparse
import re

ROOT = Path(__file__).resolve().parent
NAV = [('index.html','About'),('research.html','Research'),
       ('publications.html','Publications'),('experience.html','Experience'),
       ('grants-awards.html','Grants & Awards'),('service.html','Service'),
       ('contact.html','Contact'),('cv.html','CV')]
ROUTES = {'home':'index.html','about':'index.html#about',
          'research':'research.html','publications':'publications.html',
          'experience':'experience.html','education':'experience.html#education',
          'grants':'grants-awards.html','honors':'grants-awards.html#honors',
          'service':'service.html','contact':'contact.html'}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())

class Elements(HTMLParser):
    """Retain exact source spans rather than reserializing the admin content."""
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [m.end() for m in re.finditer(r'\n', source)]
        self.stack, self.elements = [], []
        self.feed(source)
    def position_offset(self):
        line,col=self.getpos(); return self.lines[line-1]+col
    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag,dict(attrs),self.position_offset()))
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            t,attrs,start=self.stack[i]
            if t==tag:
                end=self.source.find('>',self.position_offset())+1
                self.elements.append((t,attrs,start,end))
                del self.stack[i:]; break
    def by_id(self, name):
        for tag,attrs,start,end in self.elements:
            if attrs.get('id')==name:
                return self.source[start:end]
        raise ValueError(f'Missing source element #{name}')
    def by_tag(self, name):
        for tag,attrs,start,end in self.elements:
            if tag==name:return self.source[start:end]
        raise ValueError(f'Missing source tag {name}')

def fix_links(text):
    for anchor,target in ROUTES.items():
        text=re.sub(r'href=["\'](?:index\.html)?#'+re.escape(anchor)+r'["\']',
                    lambda m:'href="'+target+'"',text)
    return text

def page_heading(section,title):
    section=re.sub(r'<h2>.*?</h2>', '<h1>'+escape(title)+'</h1>',section,count=1,flags=re.S)
    return section

def header(current):
    links=''.join(f'<a href="{path}"'+(' aria-current="page"' if path==current else '')+
                  f'>{escape(label)}</a>' for path,label in NAV)
    return '''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="shell nav-inner">
<a class="brand" href="index.html">Dinh-Hieu Tran<span class="brand-rule"></span></a>
<button class="nav-toggle icon-button" type="button" aria-expanded="false" aria-controls="nav" aria-label="Toggle navigation">Menu <span aria-hidden="true">☰</span></button>
<nav id="nav" aria-label="Main navigation">'''+links+'''</nav>
<button type="button" class="theme icon-button" aria-label="Switch color theme" title="Switch color theme"></button>
</div></header>'''

def page(current,title,content):
    desc='Dinh-Hieu Tran, researcher in wireless communications, non-terrestrial networks (satellite and UAV) and applied AI at the University of Luxembourg.'
    canonical='https://dinhhieutran.github.io/'+('' if current=='index.html' else current)
    full_title='Dinh-Hieu Tran | Wireless Communications, NTN & Applied AI' if current=='index.html' else title+' | Dinh-Hieu Tran'
    return f'''<!doctype html>
<html lang="en" data-theme="light"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title><meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{canonical}"><link rel="icon" href="assets/favicon.png">
<meta name="color-scheme" content="light dark"><link rel="stylesheet" href="editorial.css">
<script>try{{const t=localStorage.getItem('dht-theme');if(t)document.documentElement.dataset.theme=t;else if(matchMedia('(prefers-color-scheme: dark)').matches)document.documentElement.dataset.theme='dark'}}catch(e){{}}</script>
<script defer src="script.js"></script><script defer src="navigation.js"></script></head>
<body class="page-{current.replace('.html','')}">{header(current)}
<main id="main">{fix_links(content)}</main>
<footer><div class="shell visitor-counter"><a href="https://s05.flagcounter.com/more/7E9C" target="_blank" rel="noopener noreferrer"><img src="https://s05.flagcounter.com/count2/7E9C/bg_F6F4EE/txt_172B36/border_DAD6CB/columns_4/maxflags_24/viewers_0/labels_1/pageviews_1/flags_0/percent_0/" alt="Visitors by country and page views" referrerpolicy="no-referrer"></a><p>Visitor statistics · <a href="https://www.flagcounter.com/privacy.html" target="_blank" rel="noopener noreferrer">Privacy</a></p></div><div class="shell footer-inner"><span>Dinh-Hieu Tran · Luxembourg</span><div><a href="mailto:hieu.tran-dinh@uni.lu">Email</a><a href="admin/">Edit website</a><a href="#main">Back to top ↑</a></div></div></footer>
</body></html>'''

def build(output):
    source=(ROOT/'index.html').read_text(encoding='utf-8')
    elems=Elements(source)
    hero=elems.by_id('home')
    hero=re.sub(r'<h1>.*?</h1>', '<h1>Dinh-Hieu Tran</h1>',hero,count=1,flags=re.S)
    # Keep editable headline, bio, photo, and social links. Do not retain the old award overlay.
    hero=re.sub(r'<div class="award-float">.*?</div></div>','',hero,count=1,flags=re.S)
    about=elems.by_id('about')
    about=about.replace('<h2>About Me</h2>','<h2>About me</h2>',1)
    research=page_heading(elems.by_id('research'),'Research')
    research=research.replace('<p>Selected projects and research topics.</p>','',1)
    publications=page_heading(elems.by_id('publications'),'Publications')
    honors=elems.by_id('honors')
    experience=page_heading(elems.by_id('experience').replace(honors,''),'Professional experience')
    grant_section=page_heading(elems.by_id('grants'),'Grants and awards')
    opening='<h2 class="subheading">Funded research projects</h2><p class="funding-note">Figures are total project budgets, not personal grants.</p>'
    grant_section=grant_section.replace('<div class="grant-list">',opening+'<div class="grant-list">',1)
    grant_section=grant_section.removesuffix('</section>')+'<div class="awards-block">'+honors.replace('<h3>Honors</h3>','<h2><a href="https://sites.google.com/site/trandinhhieu1989/funding-awards">Honors and awards</a></h2><p class="archive-link"><a href="https://sites.google.com/site/trandinhhieu1989/funding-awards">View award photos and details on Google Sites ↗</a></p>',1)+'</div></section>'
    service=page_heading(elems.by_id('service'),'Professional service')
    service=re.sub(r'(<article><h3>.*?</h3>)(.*?)(</article>)',r'\1<div class="service-items">\2</div>\3',service,flags=re.S)
    contact=page_heading(elems.by_id('contact'),'Contact')
    cv=Elements((ROOT/'cv.html').read_text(encoding='utf-8')).by_tag('main')
    cv=re.sub(r'^<main[^>]*>|</main>$','',cv,flags=re.S)
    cv='<div class="shell cv-page">'+cv+'</div>'
    cv=cv.replace('<p class="eyebrow">PUBLIC ACADEMIC CV</p>','')
    pages={
      'index.html':('About',hero+about),
      'research.html':('Research',research),
      'publications.html':('Publications',publications),
      'experience.html':('Professional experience',experience),
      'grants-awards.html':('Grants and awards',grant_section),
      'service.html':('Professional service',service),
      'contact.html':('Contact',contact),
      'cv.html':('Academic CV',cv)}
    output.mkdir(parents=True,exist_ok=True)
    for filename,(title,content) in pages.items():
        (output/filename).write_text(page(filename,title,content),encoding='utf-8')
    (output/'navigation.js').write_text('''(() => {
  const routes = '''+repr(ROUTES)+''';
  const key = location.hash.slice(1);
  if ((location.pathname === '/' || location.pathname.endsWith('/index.html')) &&
      key && !['home','about','main'].includes(key) && routes[key]) {
    location.replace(routes[key]);
  }
})();\n''',encoding='utf-8')
    (output/'editorial.css').write_text(CSS,encoding='utf-8')
    print('Built independent pages: '+', '.join(pages))

CSS = r"""
:root{color-scheme:light;--paper:#f8f6f0;--surface:#fffdf8;--ink:#252c30;--muted:#575c5c;--line:#d6d2c8;--accent:#8d3e2d;--strong:#633120;--soft:#eeebe2;--serif:'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif;--sans:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
[data-theme=dark]{color-scheme:dark;--paper:#1f2425;--surface:#292f30;--ink:#f3eee1;--muted:#c0c3ba;--line:#475052;--accent:#edab91;--strong:#f8c1aa;--soft:#333a38}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:95px}body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--paper);color:var(--ink);font:16px/1.7 var(--sans);-webkit-font-smoothing:antialiased}main{flex:1}a{color:inherit;text-decoration:none}a:hover{color:var(--accent)}a:focus-visible,button:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:4px}button,input{font:inherit}button{cursor:pointer}p,h1,h2,h3{margin:0}p{color:var(--muted)}h1,h2{font-family:var(--serif);font-weight:500;line-height:1.13;letter-spacing:-.04em}h1{font-size:clamp(2.7rem,5.1vw,4.35rem)}h2{font-size:clamp(1.7rem,3vw,2.4rem)}h3{font-size:1.16rem;font-weight:650;line-height:1.37;letter-spacing:-.02em}img{display:block;max-width:100%}.shell{width:min(1160px,calc(100% - 88px));margin-inline:auto}.skip{position:absolute;z-index:100;top:-150px;left:1rem;background:var(--surface);padding:10px}.skip:focus{top:12px}
.site-header{position:sticky;top:0;background:var(--paper);z-index:20;border-top:4px solid var(--accent);border-bottom:1px solid var(--line)}.nav-inner{display:flex;align-items:center;gap:24px;min-height:78px}.brand{display:inline-flex;align-items:center;flex-shrink:0;font:600 1.25rem/1.15 var(--serif);white-space:nowrap;letter-spacing:-.035em}.brand-rule{width:7px;height:7px;background:var(--accent);display:block;margin-left:8px;transform:rotate(45deg)}.nav-inner nav{display:flex;align-items:center;justify-content:flex-end;gap:20px;margin-left:auto;flex-wrap:wrap}.nav-inner nav a{position:relative;font-size:.82rem;font-weight:530;white-space:nowrap;padding:24px 0;color:var(--muted)}.nav-inner nav a[aria-current=page]{color:var(--ink);font-weight:700}.nav-inner nav a[aria-current=page]::after{content:'';position:absolute;left:0;right:0;bottom:15px;height:2px;background:var(--accent)}.nav-inner nav a:hover{color:var(--accent)}.icon-button{border:0;background:transparent;color:var(--ink);padding:8px;flex-shrink:0}.theme{width:34px;height:34px;display:grid;place-items:center}.theme::before{content:'';width:16px;height:16px;border:1.5px solid currentColor;border-radius:50%;background:linear-gradient(90deg,currentColor 50%,transparent 50%);box-sizing:border-box}.nav-toggle{display:none}
.hero{padding-block:80px 60px;display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,.7fr);gap:clamp(36px,7vw,100px);align-items:center}.eyebrow{font-size:.77rem;line-height:1.5;color:var(--accent);font-weight:650;letter-spacing:.055em;text-transform:uppercase}.status-dot{display:none}.hero h1{font-size:clamp(3.2rem,6.2vw,5.3rem);margin:14px 0 3px;line-height:1.02;letter-spacing:-.065em}.hero .name-vn{font:1.03rem var(--serif);color:var(--muted);margin:10px 0 25px}.hero h2{font-family:var(--sans);font-weight:600;letter-spacing:-.045em;font-size:clamp(1.4rem,2.4vw,2rem);line-height:1.32}.hero .intro{margin-top:14px;max-width:580px;font-size:1.03rem}.hero-actions{display:flex;align-items:center;flex-wrap:wrap;gap:12px;margin:27px 0 20px}.button{display:inline-flex;justify-content:center;align-items:center;gap:9px;padding:10px 17px;border:1px solid var(--line);font-size:.88rem;font-weight:630;line-height:1.45;border-radius:2px}.button.primary{background:var(--ink);border-color:var(--ink);color:var(--paper)}.button.primary:hover{background:var(--accent);border-color:var(--accent);color:var(--paper)}.button.secondary{color:var(--ink);background:transparent}.button.secondary:hover{border-color:var(--accent);color:var(--accent)}.socials{display:flex;flex-wrap:wrap;gap:9px 16px;font-size:.82rem;color:var(--muted)}.socials a:hover,.text-link:hover,.credit:hover,.archive-link a:hover{text-decoration:underline;text-underline-offset:3px}.hero-portrait{width:100%;max-width:345px;justify-self:end;min-width:0}.photo-frame{border:0;background:transparent;border-radius:0;padding:0;transform:none}.photo-frame img{width:100%;height:auto;aspect-ratio:auto;object-fit:contain;border:1px solid var(--line);border-radius:1px}.photo-caption{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:11px 1px;border-bottom:1px solid var(--line);color:var(--muted)}.photo-caption span{font-size:.65rem;letter-spacing:.09em;text-transform:uppercase}.photo-caption strong{font-size:.8rem;font-weight:550;color:var(--ink)}
.section{padding-block:56px 70px}.section-head{display:flex;justify-content:space-between;align-items:baseline;gap:30px;margin-bottom:32px;padding-bottom:20px;border-bottom:1px solid var(--line)}.section-head>p{font-size:.94rem;max-width:300px}.text-link{color:var(--accent);font-size:.85rem;font-weight:630;white-space:nowrap}.page-index #about{border-top:1px solid var(--line);padding-top:32px}.page-index #about .section-head{border:0;padding:0;margin-bottom:20px}.about-grid{display:grid;grid-template-columns:1.35fr .65fr;gap:65px}.prose p+p{margin-top:17px}.prose a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}.focus-panel{padding-left:24px;border-left:2px solid var(--accent)}.focus-panel h3{margin-bottom:13px;font:600 1.13rem var(--serif)}.tags{display:flex;flex-wrap:wrap;gap:8px 12px}.tags span{font-size:.84rem;line-height:1.55;color:var(--muted)}.tags span:not(:last-child)::after{content:'·';color:var(--accent);margin-left:10px}
.research-band,.experience-band{background:transparent;border:0}.project-grid{display:grid;gap:0;grid-template-columns:1fr}.project{display:grid;grid-template-columns:minmax(180px,30%) minmax(0,1fr);gap:38px;align-items:start;padding:28px 0 34px;border-bottom:1px solid var(--line)}.project:first-child{padding-top:0}.project-image{position:relative;min-width:0;background:var(--soft)}.project-image img{width:100%;height:207px;object-fit:cover}.project-image span{display:block;position:static;background:transparent;color:var(--muted);padding:6px 9px;font-size:.68rem;letter-spacing:.035em;text-transform:none;font-weight:560}.project-body{min-width:0}.project-type{color:var(--accent);font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;font-weight:650;margin-bottom:6px}.project h3{font:500 clamp(1.55rem,2.7vw,2.1rem)/1.16 var(--serif);letter-spacing:-.035em;margin-bottom:10px}.project-body>p:not(.project-type){margin-bottom:15px}.project details{border-top:1px solid var(--line);padding:9px 0;color:var(--ink)}.project summary{cursor:pointer;font-size:.89rem;font-weight:650;color:var(--accent)}.project details p{font-size:.9rem;margin:10px 0}.related-list{padding-left:20px;margin:12px 0;display:grid;gap:12px}.related-list li{font-size:.91rem;line-height:1.45}.related-list a:hover{color:var(--accent);text-decoration:underline}.related-list small{display:block;color:var(--muted);font-size:.75rem;margin-top:3px}.related-note{font-size:.83rem}.credit{display:inline-block;margin-top:8px;color:var(--muted);font-size:.72rem}.research-note{display:flex;gap:15px;padding-top:24px;font-size:.93rem}.research-note strong{white-space:nowrap;font-weight:650}.research-note span{color:var(--muted)}
.section-intro{margin:-12px 0 28px}.pub-toolbar{display:flex;justify-content:space-between;align-items:center;gap:18px;border-bottom:1px solid var(--line);padding-bottom:13px}.filter-group{display:flex;gap:6px;flex-wrap:wrap}.filter{color:var(--muted);border:1px solid transparent;background:transparent;padding:6px 13px;font-size:.84rem;font-weight:550}.filter.active{border-color:var(--accent);color:var(--accent);font-weight:650}.filter:hover{color:var(--accent)}.search-wrap{display:flex;align-items:center;gap:9px;padding:5px 10px;border:1px solid var(--line);background:var(--surface)}.search-wrap input{min-width:0;width:180px;background:transparent;border:0;color:var(--ink);font-size:.85rem}.search-icon{width:12px;height:12px;border:1.5px solid var(--muted);border-radius:50%;position:relative;flex-shrink:0}.search-icon::after{content:'';position:absolute;right:-5px;bottom:-2px;width:6px;height:1.5px;background:var(--muted);transform:rotate(45deg)}.publication{display:grid;grid-template-columns:90px minmax(0,1fr) auto;gap:22px;padding:21px 0;border-bottom:1px solid var(--line);align-items:start}.publication[hidden]{display:none!important}.pub-year{color:var(--accent);font:500 1.23rem/1.5 var(--serif)}.publication[data-review=true] .pub-year{font:600 .75rem/1.8 var(--sans)}.publication h3{font-size:1.06rem;font-weight:620}.publication h3 a:hover{text-decoration:underline;text-underline-offset:3px}.pub-authors,.pub-venue{font-size:.86rem;color:var(--muted);margin-top:4px;line-height:1.5}.pub-authors strong{color:var(--ink);font-weight:650}.pub-venue{font-style:italic}.pub-status{font-size:.77rem;color:var(--accent);font-style:normal}.pub-action{color:var(--accent);font-size:.78rem;white-space:nowrap;border-bottom:1px solid var(--line);padding:2px 0}.pub-action:hover{border-color:var(--accent)}.pub-count{font-size:.83rem;margin-top:16px}.publication-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.experience-grid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr);gap:65px;align-items:start}.timeline{display:grid}.timeline article{padding:0 0 23px;margin:0 0 23px;border-bottom:1px solid var(--line)}.time{font-size:.75rem;letter-spacing:.025em;color:var(--accent);font-weight:650}.timeline h3{margin-top:5px;font:600 1.35rem var(--serif)}.org{font-size:.89rem;font-weight:600;color:var(--ink);margin:3px 0 7px}.timeline p:not(.org){font-size:.93rem}.timeline p:not(.org)+p:not(.org){margin-top:11px}.studies{border-top:3px solid var(--accent);padding-top:19px}.studies h3{font:600 1.45rem var(--serif);margin-bottom:13px}.studies>div{border-top:1px solid var(--line);padding:15px 0}.studies>div span{color:var(--accent);font-size:.78rem;font-weight:650;display:block;margin-bottom:4px}.studies strong{display:block;line-height:1.4;font-weight:640}.studies p{font-size:.87rem;margin-top:4px}.studies a:hover{text-decoration:underline}
.subheading{font-size:1.85rem;margin-bottom:6px}.funding-note{font-size:.88rem;margin-bottom:16px}.grant{display:grid;grid-template-columns:185px minmax(0,1fr);gap:40px;padding:26px 0;border-bottom:1px solid var(--line)}.grant-meta p{line-height:1.4}.grant-meta .grant-period{font-size:.83rem;font-weight:600;margin-bottom:6px;color:var(--muted)}.grant-meta .grant-budget{font:600 1.9rem/1.2 var(--serif);color:var(--accent)}.grant-content h3{font:600 1.7rem var(--serif);letter-spacing:-.035em;margin-bottom:3px}.grant-funder{font-size:.85rem;font-weight:600;color:var(--accent);margin:3px 0 10px}.grant-title{color:var(--ink);font-weight:600;line-height:1.45}.grant-role{margin-top:9px;font-size:.95rem}.grant-reference{font-size:.82rem;margin-top:8px}.grant-reference a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}.awards-block{margin-top:48px}.awards-block .studies{border-top:0;padding:0}.awards-block h2{font-size:1.85rem;margin-bottom:5px}.awards-block .archive-link{margin:0 0 18px;font-size:.88rem}.awards-block h2 a:hover{text-decoration:underline;text-underline-offset:4px}.awards-block .studies>div{display:grid;grid-template-columns:185px minmax(0,1fr);gap:0 40px;padding:17px 0}.awards-block .studies>div span{grid-row:span 2;font-size:.93rem}.awards-block .studies>div p{grid-column:2}.awards-block .studies>div strong{font-size:1rem}.award-paper{color:var(--accent);text-decoration:underline}.archive-link{font-size:.87rem;color:var(--accent);margin-top:18px}
.service-grid{display:grid;gap:35px}.service-grid article{display:grid;grid-template-columns:minmax(170px,235px) minmax(0,1fr);gap:10px 35px;border-bottom:1px solid var(--line);padding-bottom:28px}.service-grid h3{font:600 1.35rem/1.25 var(--serif);color:var(--ink)}.service-grid article p{font-size:.94rem;overflow-wrap:anywhere;padding-block:0}.service-items p+p{margin-top:13px}.service-grid strong{color:var(--accent);font-weight:650;margin-right:8px}
.contact{background:transparent}.contact-inner{display:grid;grid-template-columns:1.15fr .85fr;gap:65px;padding-block:65px 90px}.contact h1{margin-bottom:19px}.contact p{font-size:1rem}.contact-button{margin-top:22px;border-color:var(--accent);color:var(--accent);overflow-wrap:anywhere}.contact-info{border-left:2px solid var(--accent);padding-left:27px;align-self:start;margin-top:10px}.contact-info strong{display:block;font:600 1.2rem/1.35 var(--serif)}.contact-info p{font-size:.94rem;margin:14px 0}.contact-links{display:flex;gap:12px;flex-wrap:wrap;color:var(--accent);font-size:.85rem}.contact-links a:hover{text-decoration:underline}
.cv-page{max-width:880px;padding-block:45px 70px}.cv-page h1{font-size:3.2rem;margin:12px 0 8px}.cv-page section{margin-top:30px}.cv-page h2{font-size:1.7rem;margin-bottom:10px;border-bottom:1px solid var(--line);padding-bottom:7px}.cv-page h3{font-size:1rem;margin:12px 0 3px}.cv-page p,.cv-page li{font-size:.93rem;color:var(--muted)}.cv-page a{color:var(--accent)}.cv-page ul{padding-left:20px}.cv-controls{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:28px}
footer{border-top:1px solid var(--line);margin-top:auto}.visitor-counter{padding-block:24px 12px}.visitor-counter img{max-width:100%;height:auto}.visitor-counter p{font-size:.75rem;margin-top:8px}.visitor-counter p a{text-decoration:underline;text-underline-offset:2px}.footer-inner{padding-block:21px;display:flex;justify-content:space-between;gap:18px;color:var(--muted);font-size:.78rem}.footer-inner>div{display:flex;gap:20px;flex-wrap:wrap}
@media(min-width:1200px){.hero h1{white-space:nowrap}}@media(max-width:1130px){.shell{width:calc(100% - 56px)}.nav-inner{gap:16px}.nav-inner nav{gap:12px}.nav-inner nav a{font-size:.79rem}.brand{font-size:1.12rem}}
@media(max-width:920px){.nav-inner{min-height:64px;gap:12px}.brand{margin-right:auto}.nav-toggle{display:flex;align-items:center;gap:6px;font-size:.84rem;font-weight:600}.nav-inner nav{display:none;position:absolute;top:64px;left:0;right:0;background:var(--paper);border-bottom:1px solid var(--line);padding:12px 28px 18px;gap:0;grid-template-columns:1fr 1fr}.nav-inner nav.open{display:grid}.nav-inner nav a{padding:12px 8px;font-size:.94rem}.nav-inner nav a[aria-current=page]::after{bottom:4px;left:8px;right:auto;width:40px}.hero{padding-block:55px 45px;gap:32px}.hero h1{font-size:clamp(2.7rem,6vw,4.4rem)}.about-grid,.experience-grid{gap:32px}.project{gap:25px}.contact-inner{gap:35px}.grant,.awards-block .studies>div{grid-template-columns:155px 1fr;gap:10px 25px}}
@media(max-width:620px){.shell{width:calc(100% - 36px)}.nav-inner nav{padding-inline:18px}.hero{grid-template-columns:1fr;padding-block:38px 35px;gap:28px}.hero h1{font-size:clamp(2.9rem,11vw,4.4rem)}.hero .name-vn{margin-bottom:18px}.hero-portrait{justify-self:start;max-width:265px}.hero-actions{margin-top:20px}.section{padding-block:32px 48px}.section-head{display:block;margin-bottom:18px;padding-bottom:15px}.section-head .text-link{display:inline-block;margin-top:10px}.about-grid,.experience-grid,.contact-inner{grid-template-columns:1fr;gap:23px}.focus-panel{padding-left:14px}.project{grid-template-columns:1fr;gap:18px;padding:23px 0}.project-image img{height:185px}.project-image{max-width:none}.research-note{display:block}.research-note strong{display:block}.pub-toolbar{align-items:stretch;flex-direction:column;gap:12px}.search-wrap input{width:100%}.filter-group{gap:2px}.filter{padding:5px 9px}.publication{grid-template-columns:68px minmax(0,1fr);gap:10px;padding-block:16px}.pub-year{font-size:1rem}.pub-action{grid-column:2;justify-self:start}.publication h3{font-size:.98rem}.pub-authors,.pub-venue{font-size:.79rem}.grant,.awards-block .studies>div{grid-template-columns:1fr;gap:5px}.grant-meta{display:flex;align-items:center;justify-content:space-between;gap:12px}.grant-meta .grant-budget{font-size:1.45rem}.grant-meta .grant-period{margin-bottom:0}.awards-block .studies>div span{grid-row:auto}.awards-block .studies>div p{grid-column:auto}.service-grid article{grid-template-columns:1fr;gap:12px}.service-grid h3{grid-row:auto}.service-grid article p{grid-column:1}.contact-inner{padding-block:35px 70px}.contact-info{padding-left:15px}.footer-inner{flex-direction:column;gap:8px}.footer-inner>div{gap:14px}.cv-page{padding-block:32px 55px}.cv-page h1{font-size:2.5rem}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media print{.site-header,.cv-controls,footer,.skip{display:none!important}body{background:white;color:black;font-size:11pt}.cv-page{width:100%;max-width:none;padding:0}.cv-page h1{font-size:26pt}p,.cv-page li{color:#333}.cv-page section{break-inside:avoid}}
"""

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'_site')
    args=parser.parse_args()
    build(args.output)
