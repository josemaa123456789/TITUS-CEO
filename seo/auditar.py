import sys, os, re, json, collections, urllib.parse
from html.parser import HTMLParser
root, dominio = sys.argv[1], sys.argv[2]
class P(HTMLParser):
    def __init__(s): super().__init__(); s.d=collections.defaultdict(list); s.intitle=False; s.title=''; s.inh1=False; s.svg=0; s.titled=False
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='svg': s.svg+=1
        if t=='title' and not s.svg and not s.titled: s.intitle=True
        if t=='h1': s.d['h1'].append(1)
        if t=='html': s.d['lang'].append(a.get('lang'))
        if t=='meta':
            k=a.get('name') or a.get('property')
            if k: s.d['meta:'+k.lower()].append(a.get('content',''))
        if t=='link' and a.get('rel'): s.d['link:'+a['rel']].append(a.get('href'))
        if t=='script' and a.get('type')=='application/ld+json': s.d['ld'].append(1)
        if t=='a' and a.get('href'): s.d['a'].append(a['href'])
        if t=='img': s.d['img'].append(a)
    def handle_endtag(s,t):
        if t=='svg' and s.svg: s.svg-=1
        if t=='title' and s.intitle: s.intitle=False; s.titled=True
    def handle_data(s,x):
        if s.intitle: s.title+=x
pages={}
for dp,_,fs in os.walk(root):
    for f in fs:
        if f.endswith('.html'):
            p=os.path.join(dp,f); r='/'+os.path.relpath(p,root)
            u=r[:-len('index.html')] if r.endswith('index.html') else r[:-5]
            pages[u]=p
sm=set()
for f in os.listdir(root):
    if f.startswith('sitemap') and f.endswith('.xml'):
        for l in re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(root,f)).read()):
            sm.add(urllib.parse.urlparse(l).path)
iss=collections.Counter(); ej=collections.defaultdict(list); titles=collections.Counter(); descs=collections.Counter()
inbound=collections.Counter(); ext=collections.Counter()
for u,p in pages.items():
    if '404' in u or 'google' in u: continue
    h=P(); h.feed(open(p,errors='ignore').read()); d=h.d; t=h.title.strip()
    noidx=any('noindex' in x for x in d['meta:robots'])
    def flag(k):
        iss[k]+=1
        if len(ej[k])<3: ej[k].append(u)
    if noidx: flag('noindex'); continue
    titles[t]+=1
    if not t: flag('sin title')
    elif len(t)>65: flag('title >65')
    ds=d['meta:description']
    if not ds or not ds[0]: flag('sin description')
    else:
        descs[ds[0]]+=1
        if len(ds[0])>165: flag('desc >165')
        if len(ds[0])<70: flag('desc <70')
    if not d['link:canonical']: flag('sin canonical')
    if not d['meta:og:image']: flag('sin og:image')
    if not d['meta:og:title']: flag('sin og:title')
    if not d['ld']: flag('sin JSON-LD')
    if len(d['h1'])!=1: flag('h1 != 1')
    if not d['lang'] or not d['lang'][0]: flag('sin lang')
    if any(not i.get('alt') and i.get('alt')!='' for i in d['img']): flag('img sin alt')
    if any(not (i.get('width') and i.get('height')) for i in d['img']): flag('img sin width/height')
    if u not in sm and sm: flag('fuera del sitemap')
    for a in d['a']:
        pu=urllib.parse.urlparse(a)
        if pu.netloc and dominio not in pu.netloc: ext[pu.netloc]+=1; continue
        if pu.scheme in ('mailto','tel','javascript'): continue
        path=urllib.parse.urljoin(u,pu.path) if pu.path else u
        path=path.rstrip('/') or '/'
        inbound[path]+=1
broken=[]
norm={ (k.rstrip('/') or '/'):k for k in pages}
for k,v in inbound.items():
    if k not in norm and not os.path.exists(root+k) and not os.path.exists(root+k+'.html'): broken.append((k,v))
orph=[u for u in pages if (u.rstrip('/') or '/') not in inbound and '404' not in u]
print(f'paginas {len(pages)} | sitemap {len(sm)} | robots {os.path.exists(root+"/robots.txt")}')
for k,v in iss.most_common(): print(f'  {k}: {v}  ej {ej[k]}')
print('  titles duplicados:', sum(c for t,c in titles.items() if c>1), [t for t,c in titles.most_common(3) if c>1])
print('  desc duplicadas:', sum(c for t,c in descs.items() if c>1))
print('  enlaces internos rotos:', len(broken), broken[:8])
print('  huérfanas (sin enlace interno):', len(orph), orph[:6])
print('  externos top:', ext.most_common(8))
in_sm_not_page=[s for s in sm if (s.rstrip('/') or '/') not in norm and not os.path.exists(root+s)]
print('  sitemap->no existe:', len(in_sm_not_page), in_sm_not_page[:5])
