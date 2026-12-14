import sys,re,json,html
from html.parser import HTMLParser
import os
ROOT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')+'/'
pages=sys.argv[1:]
ATTRS={'alt','aria-label','title','placeholder','data-base','data-accent'}
META={'description','og:title','og:description','twitter:title','twitter:description','og:image:alt'}
class P(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.out=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in('script','style','template'): 
            if t!='template': s.skip+=1
        d=dict(a)
        for k in ATTRS:
            v=d.get(k)
            if v and re.search('[A-Za-zÄÖÜäöüß]{2}',v): s.out.append(v.strip())
        if t=='meta' and (d.get('name') in META or d.get('property') in META) and d.get('content'): s.out.append(d['content'].strip())
    def handle_endtag(s,t):
        if t in('script','style'): s.skip-=1
    def handle_data(s,d):
        if s.skip: return
        v=' '.join(d.split())
        if v and re.search('[A-Za-zÄÖÜäöüß]{2}',v): s.out.append(v)
seen=[];
for p in pages:
    x=P(); x.feed(open(ROOT+p,encoding='utf-8').read())
    for v in x.out:
        if v not in seen: seen.append(v)
json.dump(seen,open(os.path.dirname(os.path.abspath(__file__))+'/strings_new.json','w'),ensure_ascii=False,indent=0)
print(len(seen), sum(len(v.split()) for v in seen))
