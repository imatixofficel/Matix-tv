#!/usr/bin/env python3
"""Merge verified-playable channel lists into data/channels.json (re-runnable)."""
import json, re, sys, os
SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
def m3u(p):
    out=[];cur=None
    for l in open(os.path.join(SRC,p),encoding='utf-8').read().splitlines():
        if l.startswith('#EXTINF'):
            logo=re.search(r'tvg-logo="([^"]*)"',l); grp=re.search(r'group-title="([^"]*)"',l)
            cur={'name':l.split(',',1)[-1].strip(),'logo':logo.group(1) if logo else '','group':grp.group(1) if grp else ''}
        elif l.startswith('http') and cur: cur['url']=l.strip(); out.append(cur); cur=None
    return out
fas=json.load(open(os.path.join(SRC,'data/persian-channels.json')))['playable']
per=json.load(open(os.path.join(SRC,'data/persiana-channels.json')))['playable']
dn=[]
for f in ['web/darknama.m3u','web/darknama-tr.m3u','web/darknama-ar.m3u']: dn+=m3u(f)

CATS=[('general','شبکه‌های عمومی'),('entertainment','سرگرمی'),('movies','فیلم و سریال'),('turkish','ترکی'),
      ('music','موسیقی'),('news','خبر'),('kids','کودک'),('sports','ورزشی'),('culture','مستند و فرهنگ'),('religious','مذهبی'),('other','سایر')]
GMAP={'General':'general','Entertainment':'entertainment','Movies':'movies','Series':'movies','Music':'music','News':'news','Kids':'kids',
 'Sports':'sports','Religious':'religious','Culture':'culture','Documentary':'culture','Education':'culture','Family':'entertainment','Classic':'movies',
 'Comedy':'entertainment','Classic;Music':'music','Undefined':'other',
 'اخبار':'news','اخبار فارسی':'news','کودک و نوجوان':'kids','سرگرمی':'entertainment','فیلم و سریال':'movies','موزیک':'music','کوردی':'other',
 'شبکه های جم':'entertainment','مذهبی':'religious','مستند':'culture','ورزشی':'sports','افغانستان':'general','ترکی':'turkish','عربی':'other',
 'فیلم و موسیقی':'movies','شبکه‌های فارسی':'general','شبکه‌های خارجی':'news','سراسری':'general'}
NAMEMAP={'family':'entertainment','series':'movies','cinema':'movies','korea':'movies','persiana+':'entertainment','iranian':'general','comedy':'entertainment',
 'reality':'entertainment','türkiye':'turkish','medical':'culture','docs':'culture','junior':'kids','fight':'sports','music':'music','nostalgia':'entertainment',
 'سنتی':'music','setmix':'music','travel':'culture','true-crime':'culture','fashion tv':'entertainment','miami tv':'music','english club tv':'culture'}
FA={'IRIB 1':'شبکه یک','IRIB 2':'شبکه دو','IRIB 3':'شبکه سه','IRIB 4':'شبکه چهار','IRIB Mostanad':'مستند','IRIB Omid':'امید','IRIB UHD':'شبکه UHD',
 'IRINN':'خبر','IRINN 2':'خبر ۲','BBC Persian':'بی‌بی‌سی فارسی','Fars TV':'فارس','Isfahan TV':'اصفهان','Hamedan TV':'همدان','Ilam TV':'ایلام',
 'Boushehr TV':'بوشهر','Amouzesh TV':'آموزش','Alborz TV':'البرز','Dena TV':'دنا','Baran TV':'باران','Aftab TV':'آفتاب','Aflak TV':'افلاک','Atrak TV':'اتراک',
 'Abadan TV':'آبادان','Afra Film':'افرا فیلم','Cafe Film':'کافه فیلم','Classic TV':'کلاسیک','Gold Star':'گلد استار','Grand Cinema':'گرند سینما','iFilm Persian':'آی‌فیلم',
 'iFilm 2':'آی‌فیلم ۲','Avang TV':'آوانگ','Didgah TV':'دیدگاه','Hamoon TV':'هامون','Golkhane Tv':'گلخانه','Jahanbin TV':'جهان‌بین','Family':'فمیلی','Series':'سریز',
 'Cinema':'سینما','Korea':'کره','Comedy':'کمدی','Reality':'ریالیتی','Junior':'جونیور','Fight':'فایت','Music':'موزیک','Nostalgia':'نوستالژی','Travel':'سفر','Docs':'مستند','Medical':'پزشکی'}
SKIP=re.compile(r'iran international|ایران اینترنشنال|radio|رادیو',re.I)
def clean(n):
    n=re.sub(r'\s*group-title="[^"]*"','',n); n=re.sub(r'\s*\((\d{3,4})p\)\s*','',n); return n.strip()
rows=[]; seen=set()
def add(x,src,surl,verified):
    name=clean(x['name']); 
    if SKIP.search(name) or SKIP.search(x['name']): return
    url=x['url']; key=re.sub(r'[^a-z0-9ء-ي]','',name.lower())
    if url in seen or key in seen: return
    seen.add(url); seen.add(key)
    g=x.get('group','') or ''; g=re.sub(r'\s*group-title="[^"]*"','',g)
    m=re.search(r'group-title="([^"]*)"',x['name'])
    if m: g=m.group(1)
    cat=NAMEMAP.get(name.lower()) or GMAP.get(g) or 'other'
    q=re.search(r'\((\d{3,4})p\)',x['name'])
    rows.append(dict(title=FA.get(name,name),originalTitle=name if FA.get(name) else '',logo=x.get('logo') or '',category=cat,
      streamUrl=url,streamType='hls',availableQualities=[q.group(1)+'p'] if q else [],sourceName=src,sourceUrl=surl,
      status='verified' if verified else 'unverified',isDemo=False))
for x in per: add(x,'Persiana TV','https://github.com/Samhouston010/persiana-tv-epg',True)
for x in fas: add(x,'iptv-org','https://github.com/iptv-org/iptv',True)
for x in dn: add(x,'DarkNama FaTv','https://github.com/DarkNamaTv/FaTv',False)
order={c:i for i,(c,_) in enumerate(CATS)}
rows.sort(key=lambda r:(order[r['category']],0 if r['status']=='verified' else 1))
DESC={'general':'شبکه‌ی عمومی فارسی‌زبان','entertainment':'سرگرمی و برنامه‌های متنوع','movies':'فیلم و سریال','turkish':'سریال و برنامه‌های ترکی','music':'موزیک و کلیپ',
 'news':'اخبار و گزارش زنده','kids':'ویژه‌ی کودک و نوجوان','sports':'ورزش و مسابقات','culture':'مستند، سفر و فرهنگ','religious':'برنامه‌های مذهبی','other':'شبکه‌ی زنده'}
for i,r in enumerate(rows,1):
    r['id']=f'ch{i:03d}'; r['number']=i; r['description']=DESC[r['category']]
out={'version':1,'categories':[{'id':c,'title':t} for c,t in CATS],'channels':rows}
json.dump(out,open('data/channels.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
import collections; print(len(rows),collections.Counter(r['category'] for r in rows))
