import json,re,sys
S='/tmp/claude-0/-home-user-skills/b7070a4f-d2e5-5468-aac7-8aa9227121ce/scratchpad'
A=S+'/artifact-files/5bae9c61-ef8d-4742-8793-ce4a119fe107/project'; O=S+'/railall'; D=S+'/part1/deck'
order=json.load(open(A+'/deck.json'))['order']
css=open(A+'/deck.css').read()
css=re.sub(r'\n*/\* ==== Pillar rail.*$','',css,flags=re.S)
css+='''

/* ==== Pillar rail: the six pillars across the top, the current one highlighted ==== */
.prail { position: absolute; left: 150px; top: 88px; width: 1620px; display: grid; grid-template-columns: repeat(6, 1fr); gap: 30px; }
.pr-i { border-top: 2px solid var(--rule); padding-top: 10px; text-align: center; opacity: 0.6; }
.pr-ar { font-size: 30px; line-height: 1.35; color: var(--mute); }
.pr-en { font-size: 18px; font-weight: 700; letter-spacing: 4px; color: var(--mute); margin-top: 21px; }
.pr-i.on { opacity: 1; border-top: 5px solid var(--acc); padding-top: 7px; }
.pr-i.on .pr-ar { color: var(--gold); font-weight: 700; }
.pr-i.on .pr-en { color: var(--acc); }
.prail.dk .pr-i { border-top-color: rgba(227, 195, 126, 0.4); opacity: 0.55; }
.prail.dk .pr-ar, .prail.dk .pr-en { color: var(--on); }
.prail.dk .pr-i.on { opacity: 1; border-top-color: var(--gold-l); }
.prail.dk .pr-i.on .pr-ar { color: var(--gold-l); }
.prail.dk .pr-i.on .pr-en { color: var(--paper); }
.prail.cl { left: 150px; width: 1080px; gap: 16px; }
.prail.cr { left: 790px; width: 980px; gap: 16px; }
.prail.cl .pr-en, .prail.cr .pr-en { font-size: 16px; letter-spacing: 2px; }
/* make room for the rail on the dark slides */
section.pillar .pd-c { margin-top: 56px; }
section.pillar:not(.hasfoot) .gv { margin-top: 50px; }
section.hasfoot .gv, section.hasfoot .gv-foot { margin-top: 45px; }
section[data-flat] > div[style*="top:140px"] { margin-top: 40px; }
'''
open(O+'/deck.css','w').write(css)
P=[('الإيمان','FAITH'),('العلم','KNOWLEDGE'),('الأخلاق','CHARACTER'),('المُعاشَرة','CONFIDENCE'),('الخدمة','SERVICE'),('الإحسان','EXCELLENCE')]
def pillar(n):  # n = 1-based slide number
    if n<=5: return set()
    for p,(a,b) in enumerate([(6,9),(10,14),(15,19),(20,25),(26,31),(32,36)]):
        if a<=n<=b: return {p}
    return set(range(6))
changed=[]
for n,sid in enumerate(order,1):
    if sid in ('cover','closing'): continue
    s=open(f'{A}/slides/{sid}.html').read(); o=s
    s=re.sub(r"<div class=\"prail\">.*?EXCELLENCE</p></div></div>\n?","",s,flags=re.S)
    s=re.sub(r'<img class="(hd-logo|pf-logo)"[^>]*>\n?','',s)
    s=re.sub(r'<p class="(rh-r|pd-rh|ax-rh)">.*?</p>\n?','',s)
    flat='data-flat' in s
    if flat:
        s=re.sub(r'\s*<img src="/_blob/[0-9a-f]+" alt="Imam Muhammad Adam Institute logo"[^>]*>','',s)
        s=re.sub(r'\s*<p style="position:absolute; top:126px;[^"]*">[^<]*</p>','',s)
    assert 'logo' not in s.split('<aside>')[0], sid
    cls=re.search(r'<section[^>]*class="([^"]*)"',s); cls=cls.group(1).split() if cls else []
    th=[]
    if flat or 'pillar' in cls: th.append('dk')
    if 'herit' in cls: th.append('cl')
    if 'askx' in cls: th.append('cr')
    on=pillar(n)
    rail=f'<div class="prail{" "+" ".join(th) if th else ""}">'+''.join(f'<div class="pr-i{" on" if i in on else ""}"><p class="pr-ar ar">{ar}</p><p class="pr-en">{en}</p></div>' for i,(ar,en) in enumerate(P))+'</div>\n'
    s=s.replace('<aside>',rail+'<aside>',1)
    open(f'{O}/slides/{sid}.html','w').write(s); changed.append(sid)
    print(n,sid,th,sorted(on))
json.dump(changed,open(O+'/changed.json','w'))
# previews
d=json.load(open(A+'/deck.json')); links=''.join(f'<link rel="stylesheet" href="{f["href"]}">' for f in d['faces'].values())
BL={'a538e5be11d4d54e04143b5cd0c7b3ff':D+'/logo-gold-c.png','f71ec80e0c3700fb63d643049740956b':D+'/logo-green-c.png','8a274f387e726b42b354c33eb97f2d1b':D+'/callig-gold.png'}
G=f'<div class="grain" style="background:url(file://{D}/grain.png);background-size:256px;opacity:.5"></div>'
for n,sid in enumerate(order,1):
    p=f'{O}/slides/{sid}.html'
    try: s=open(p).read()
    except: s=open(f'{A}/slides/{sid}.html').read()
    s=re.sub(r'/_blob/([0-9a-f]+)',lambda m:'file://'+BL.get(m.group(1),''),s)
    s=re.sub(r'<svg class="grain".*?</svg>',G,s,flags=re.S)
    s=re.sub(r'<svg[^>]*viewBox="0 0 1920 1080"[^>]*>(?:(?!</svg>).)*feTurbulence.*?</svg>',G,s,flags=re.S)
    open(f'{O}/prev/s{n:02d}.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8">{links}<style>body{{margin:0}}section{{position:relative;display:block;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}}aside{{display:none}}*{{animation:none!important}}{css}</style></head><body>{s}</body></html>')
