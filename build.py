from pathlib import Path
import json,html,os,re,shutil,base64,hashlib
from urllib.parse import quote
root=Path(__file__).parent
out=root/'site'
data=json.loads((root/'source/content.json').read_text())
thumb_file=root/'source/thumbnails.json'
thumbs=json.loads(thumb_file.read_text()) if thumb_file.exists() else {}
thumb_dir=out/'assets'/'thumbnails'
thumb_dir.mkdir(parents=True,exist_ok=True)
for key,value in thumbs.items():
    (thumb_dir/(key+'.webp')).write_bytes(base64.b64decode(value['data'],validate=True))

style_version=hashlib.sha256((out/'assets/style.css').read_bytes()).hexdigest()[:12]
script_version=hashlib.sha256((out/'assets/app.js').read_bytes()).hexdigest()[:12]
categories=list(dict.fromkeys(a['category'] for a in data))
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
esc=html.escape
def page(title,desc,content,depth=0,active='',kind='WebPage',path=''):
    base='../'*depth or './'
    site_url=os.environ.get('SITE_URL','').rstrip('/')
    canonical=f'<link rel="canonical" href="{esc(site_url+"/"+path)}">' if site_url else ''
    schema=json.dumps({'@context':'https://schema.org','@type':kind,'name':title,'description':desc,'inLanguage':'hi',**({'url':site_url+'/'+path} if site_url else {})},ensure_ascii=False)
    return f'''<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | KhojMatrix</title><meta name="description" content="{esc(desc)}"><meta property="og:title" content="{esc(title)} | KhojMatrix"><meta property="og:description" content="{esc(desc)}"><meta name="theme-color" content="#0a1019">{canonical}<link rel="icon" href="{base}assets/favicon.svg"><link rel="stylesheet" href="{base}assets/style.css?v={style_version}"><script type="application/ld+json">{schema}</script><script defer src="{base}assets/app.js?v={script_version}"></script></head><body><header class="top"><div class="shell"><div class="topline"><a class="brand" href="{base}"><span class="mark">K</span><span>Khoj<em>Matrix</em></span></a><div class="top-actions"><form class="search" action="{base}" role="search"><span aria-hidden="true">⌕</span><input id="search" type="search" name="q" aria-label="Search articles" placeholder="Search topics, articles…"></form><button id="theme" type="button" class="icon-btn" aria-label="Enable light mode">☀</button></div></div><nav class="nav" aria-label="Main navigation"><a href="{base}" class="{'active' if active=='Home' else ''}">Home</a>{''.join(f'<a href="{base}categories/{slug(c)}/" class="{("active" if active==c else "")}">{esc(c)}</a>' for c in categories)}<a href="{base}tools/">Utilities</a></nav></div></header><main class="shell main">{content}</main><footer class="footer"><div class="shell footer-inner"><div><strong>KhojMatrix</strong> · Knowledge, Technology & Discovery</div><div><a href="{base}about/">About</a> &nbsp;·&nbsp; <a href="{base}privacy/">Privacy</a> &nbsp;·&nbsp; © 2026 KhojMatrix</div></div></footer></body></html>'''
def write(path,body):
    p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body,encoding='utf-8')
def art(a,base,detail=False):
    thumbnail=thumbs.get(a['slug'])
    if thumbnail:
        loading='eager' if detail else 'lazy'
        return f'<div class="art photo {a["color"]}"><img src="{base}assets/thumbnails/{a["slug"]}.webp" alt="{esc(thumbnail["alt"])}" width="{thumbnail["width"]}" height="{thumbnail["height"]}" loading="{loading}" decoding="async"></div>'
    return f'<div class="art {a["color"]}" aria-hidden="true"><span>{a["icon"]}</span></div>'
def card(a,base):
    return f'<a class="article-card" data-search="{esc(" ".join([a["category"],a["title"],a["en"],a["description"]]))}" href="{base}articles/{a["slug"]}/">{art(a,base)}<div class="card-body"><div class="meta">{esc(a["category"])} <small>· {esc(a["label"])}</small></div><h3>{esc(a["title"])}</h3><p>{esc(a["description"])}</p><span class="read">Read article →</span></div></a>'
def grid(items,base):
    return '<div class="article-grid">'+''.join(card(a,base) for a in items)+'</div><div id="empty" class="empty hidden">कोई आर्टिकल नहीं मिला। दूसरा शब्द खोजें।</div>'
hero='<section class="hero"><div class="hero-copy"><div class="eyebrow">Discover. Learn. Build.</div><h1>ज्ञान की खोज,<br><span>सीमाओं के पार.</span></h1><p>AI, विज्ञान, टेक्नोलॉजी, रेडियो, ओपन सोर्स और डिजिटल टूल्स — एक ही जगह, अपनी भाषा में।</p><a class="btn" href="#articles">Explore articles →</a><a class="btn secondary" href="tools/">Online tools</a></div><div class="atlas" aria-hidden="true"><div class="orbit"></div><div class="globe">K</div><span class="point p1">✧ AI</span><span class="point p2">◈ TECH</span><span class="point p3">⌁ RADIO</span><span class="point p4">✳ SCIENCE</span></div></section>'
topics='<div class="section-head" id="topic-heading"><div><h2>Explore topics</h2><p>अपनी रुचि के विषय चुनें</p></div></div><div class="topics">'+''.join(f'<a class="topic" href="categories/{slug(c)}/"><span class="topic-icon">{next(a["icon"] for a in data if a["category"]==c)}</span>{esc(c)}</a>' for c in categories)+'</div>'
home=hero+topics+f'<section id="articles"><div class="section-head"><div><h2>Knowledge library</h2><p>प्रारंभिक गाइड और जानकारी</p></div><span class="count" id="count">{len(data)} articles</span></div>{grid(data,"./")}</section>'
write('index.html',page('AI, Technology, Science & Digital Tools','AI, तकनीक, विज्ञान, साइबर सुरक्षा, रेडियो और डिजिटल टूल्स की हिंदी जानकारी।',home,active='Home',kind='WebSite'))
for c in categories:
    group=[a for a in data if a['category']==c]; path=f'categories/{slug(c)}/'
    content=f'<div class="page-head"><a class="crumb" href="../../">Home /</a><h1>{esc(c)}</h1><p>इस विषय की गाइड और उपयोगी जानकारी।</p></div><div class="section-head"><h2>Articles</h2><span class="count" id="count">{len(group)} articles</span></div>'
    if c=='Online Tools':content+='<p><a class="btn" href="../../tools/">Open calculators →</a></p>'
    write(path+'index.html',page(c,f'{c} guides and resources in Hindi',content+grid(group,'../../'),2,c,path=path))
for a in data:
    path=f'articles/{a["slug"]}/'
    content=f'<article class="article"><div class="page-head"><a class="crumb" href="../../categories/{slug(a["category"])}/">Home / {esc(a["category"])}</a><h1>{esc(a["title"])}</h1><p>{esc(a["description"])}</p><div class="meta">{esc(a["label"])} · KhojMatrix Editorial</div></div>{art(a,"../../",True)}'+''.join(f'<p>{esc(p)}</p>' for p in a['body'])+f'<p><a class="read" href="../../categories/{slug(a["category"])}/">← More in {esc(a["category"])}</a></p></article>'
    write(path+'index.html',page(a['title'],a['description'],content,2,a['category'],'Article',path))
tools='''<div class="page-head"><a class="crumb" href="../">Home /</a><h1>Online utilities</h1><p>सरल कैलकुलेटर जो आपके ब्राउज़र में ही चलते हैं।</p></div><div class="toolbox"><form class="tool" data-tool="units"><h2>Unit converter</h2><label>Value<input name="value" type="number" step="any" required value="1"></label><label>Conversion<select name="mode"><option value="kw">kW to W</option><option value="w">W to kW</option><option value="km">km to m</option><option value="m">m to km</option></select></label><button class="btn">Convert</button><output class="result" aria-live="polite"></output></form><form class="tool" data-tool="energy"><h2>Energy calculator</h2><label>Power (kW)<input type="number" name="value" min="0" step="any" required value="1"></label><label>Duration (hours)<input type="number" name="mode" min="0" step="any" required value="1"></label><button class="btn">Calculate kWh</button><output class="result" aria-live="polite"></output></form></div>'''
write('tools/index.html',page('Online utilities','Unit and energy calculators',tools,1,path='tools/'))
for name,title,body in [('about','About KhojMatrix','KhojMatrix एक स्वतंत्र ज्ञान और तकनीकी जानकारी का डिजिटल प्लेटफॉर्म है। यह प्रारंभिक संस्करण है; नई सामग्री और सुविधाएँ क्रमशः जोड़ी जाएँगी।'),('privacy','Privacy','इस प्रारंभिक वेबसाइट में कोई अकाउंट, विज्ञापन ट्रैकर या निजी डेटा संग्रह फॉर्म नहीं है। थीम की पसंद आपके ब्राउज़र में स्थानीय रूप से सेव होती है। होस्टिंग प्रदाता अपने सामान्य तकनीकी लॉग रख सकता है।')]:
    write(name+'/index.html',page(title,body,f'<article class="article"><div class="page-head"><h1>{title}</h1></div><p>{body}</p></article>',1,path=name+'/'))
write('404.html',page('Page not found','यह पेज उपलब्ध नहीं है।','<div class="page-head"><h1>404 — Page not found</h1><a class="btn" href="./">Return home</a></div>',path='404.html'))
write('.nojekyll','')
site_url=os.environ.get('SITE_URL','').rstrip('/')
paths=['']+[f'categories/{slug(c)}/' for c in categories]+[f'articles/{a["slug"]}/' for a in data]+['tools/','about/','privacy/']
if site_url:
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+esc(site_url+'/'+p)+'</loc></url>' for p in paths)+'</urlset>')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+site_url+'/sitemap.xml\n')
else:write('robots.txt','User-agent: *\nAllow: /\n')
print(f'Built {len(paths)} pages')
