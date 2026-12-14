# Builds the English pages in /en/ from the German pages.
# Translations: strings.json/en.json (main pages) and strings_art_new.json/en_art.json (blog and articles),
# matched by position. After changing German text, add the new German string and its English text,
# then run:  python3 tools/i18n/build_en.py
import re,json,html,os,glob
ROOT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')+'/'
import os; D=os.path.dirname(os.path.abspath(__file__))+'/'
CORE=['index.html','leistungen.html','galerie.html','hygiene.html','ueber-uns.html','story.html','blog.html','nagelstudio-konstablerwache-frankfurt.html','gelnaegel-frankfurt.html','manikuere-frankfurt-innenstadt.html','pedikuere-frankfurt.html','shellac-oder-gel.html','nageldesign-pflege-tipps.html','nageltrends-winter-frankfurt.html','studio-rundgang-frankfurt.html']
SITE='https://nailgalleryfrankfurt.de/'
M={}
for a_,b_ in [('strings.json','en.json'),('strings_art_new.json','en_art.json')]:
    M.update({a:b for a,b in zip(json.load(open(D+a_)),json.load(open(D+b_))) if b is not None})
norm=lambda t:' '.join(t.split())
def url(p,lang): 
    q='' if p=='index.html' else p
    return SITE+('en/' if lang=='en' else '')+q
def hreflang(p):
    return ('<link rel="alternate" hreflang="de" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n'%(url(p,'de'),url(p,'en'),url(p,'de')))
def switch(href,label,lang,title):
    return '<a class="nav-lang" href="%s" hreflang="%s" lang="%s" title="%s">%s</a>'%(href,lang,lang,title,label)
NAVEND=re.compile(r'(<div class="nav-menu">.*?)(\n\s*</div>\s*\n</nav>)',re.S)

# ---- 1. German pages: DE · EN switch next to Instagram + hreflang (idempotent)
OLDSW=re.compile(r'\n\s*<a class="nav-lang"[^>]*>[A-Z]{2}</a>')
SW=re.compile(r'\s*<div class="(nav-lang[^"]*)"[^>]*>.*?</div>',re.S)
def sw(de_href,en_href,cur,cls='nav-lang'):
    a=lambda h,l,t:'<a href="%s" hreflang="%s" lang="%s"%s>%s</a>'%(h,l,l,' aria-current="page"' if cur==l else '',t)
    return '<div class="%s" role="group" aria-label="Sprache / Language">'%cls+a(de_href,'de','DE')+a(en_href,'en','EN')+'</div>'
IGEND=re.compile(r'(<a class="nav-ig"[^>]*>.*?</a>)',re.S)
MENUEND=re.compile(r'(<div class="nav-menu">.*?)(\n\s*</div>\s*\n</nav>)',re.S)
for f in sorted(glob.glob(ROOT+'*.html')):
    n=os.path.basename(f); s=open(f,encoding='utf-8').read(); o=s
    s=OLDSW.sub('',s); s=SW.sub('',s)
    de_h,en_h=n,'en/'+(n if n in CORE else 'index.html')
    if 'class="nav-ig"' in s:
        s=IGEND.sub(lambda m:m.group(1)+'\n  '+sw(de_h,en_h,'de','nav-lang nav-lang--bar'),s,count=1)
        s=MENUEND.sub(lambda m:m.group(1)+'\n    '+sw(de_h,en_h,'de','nav-lang nav-lang--menu')+m.group(2),s,count=1)
    if '<div class="footer-bottom">' in s:
        s=re.sub(r'(<div class="footer-bottom">\s*<span>&copy; 2026 Nail Gallery</span>)',lambda m:m.group(1)+'\n      '+sw(de_h,en_h,'de','nav-lang nav-lang--foot'),s,count=1)
    elif '<footer class="legal-foot">' in s:
        s=re.sub(r'(<footer class="legal-foot">.*?)(\n</footer>)',lambda m:m.group(1)+'\n  '+sw(de_h,en_h,'de','nav-lang nav-lang--foot')+m.group(2),s,count=1,flags=re.S)
    if n in CORE and 'hreflang="en"' not in s.split('</head>')[0]:
        s=s.replace('<link rel="canonical"',hreflang(n)+'<link rel="canonical"',1)
    if s!=o: open(f,'w',encoding='utf-8').write(s)

# ---- 2. English pages
def tr_text(seg):
    t=html.unescape(seg); k=norm(t)
    if k in M:
        lead=t[:len(t)-len(t.lstrip())]; trail=t[len(t.rstrip()):]
        return html.escape(lead+M[k]+trail,quote=False).replace('\xa0','&nbsp;')
    return seg
ATTR=re.compile(r'(\s(?:alt|aria-label|title|placeholder|data-base|data-accent|content))="([^"]*)"')
def tr_tag(tag):
    def f(m):
        v=norm(html.unescape(m.group(2)))
        return m.group(1)+'="'+html.escape(M[v],quote=True)+'"' if v in M else m.group(0)
    return ATTR.sub(f,tag)
def fixpath(v):
    if re.match(r'(https?:|mailto:|tel:|#|data:|//|\.\./)',v) or v=='': return v
    base=v.split('#')[0].split('?')[0]
    if base in CORE: return v
    return '../'+v
PATHATTR=re.compile(r'(\s(?:href|src|poster|data-src))="([^"]*)"')
def fix_tag(tag):
    tag=PATHATTR.sub(lambda m:m.group(1)+'="'+fixpath(m.group(2))+'"',tag)
    tag=re.sub(r'(\ssrcset)="([^"]*)"',lambda m:m.group(1)+'="'+', '.join(' '.join([fixpath(p.split()[0])]+p.split()[1:]) for p in m.group(2).split(','))+'"',tag)
    return tag
def fix_css(s): return re.sub(r"url\((['\"]?)(assets/)",r"url(\1../\2",s)
def tr_json(o):
    if isinstance(o,dict):
        r={k:tr_json(v) for k,v in o.items()}
        if r.get('@type') in ('BreadcrumbList','WebPage','CollectionPage','AboutPage','ImageGallery','BlogPosting','Article','Blog'):
            r=json.loads(re.sub(r'https://nailgalleryfrankfurt\.de/((?:%s)?)(?=["#])'%'|'.join(map(re.escape,CORE[1:])),lambda m:SITE+'en/'+m.group(1),json.dumps(r,ensure_ascii=False)))
        return r
    if isinstance(o,list): return [tr_json(x) for x in o]
    if isinstance(o,str) and o in M: return M[o]
    return o
JSREP=[("'Bild '","'Image '"),("'Highlight '","'Highlight '"),("'Karte: Nail Gallery, Vilbeler Str. 27, Frankfurt'","'Map: Nail Gallery, Vilbeler Str. 27, Frankfurt'")]
os.makedirs(ROOT+'en',exist_ok=True)
for n in CORE:
    s=open(ROOT+n,encoding='utf-8').read()
    parts=re.split(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|<[^>]+>)',s,flags=re.S)
    out=[]
    for p in parts:
        if p.startswith('<script'):
            if 'ld+json' in p:
                body=re.search(r'>(.*)</script>',p,re.S).group(1)
                p=p.replace(body,json.dumps(tr_json(json.loads(body)),ensure_ascii=False))
            else:
                p=fix_tag(p[:p.index('>')+1])+p[p.index('>')+1:]
                for a,b in JSREP: p=p.replace(a,b)
                p=fix_css(p)
        elif p.startswith('<style'): p=fix_css(p)
        elif p.startswith('<!--'): pass
        elif p.startswith('<'):
            p=fix_tag(tr_tag(p)); p=fix_css(p)
        else: p=tr_text(p)
        out.append(p)
    s=''.join(out)
    s=s.replace('<html lang="de"','<html lang="en"',1)
    s=s.replace('content="de_DE"','content="en_GB"')
    s=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="%s">'%url(n,'en'),s,count=1)
    s=re.sub(r'(<meta property="og:url" content=")[^"]*(")',lambda m:m.group(1)+url(n,'en')+m.group(2),s,count=1)
    s=SW.sub(lambda m:m.group(0)[:len(m.group(0))-len(m.group(0).lstrip())]+sw('../'+n,n,'en',m.group(1)),s)
    open(ROOT+'en/'+n,'w',encoding='utf-8').write(s)
    # untranslated leftovers
    left=[x for x in re.findall(r'>([^<>]*[äöüÄÖÜß][^<>]*)<',re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S)) if x.strip()]
    print(n,'leftover:',left[:6])
