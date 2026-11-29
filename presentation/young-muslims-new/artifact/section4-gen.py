import re, html, json
A='/tmp/claude-0/-home-user-skills/b7070a4f-d2e5-5468-aac7-8aa9227121ce/scratchpad/artifact-files/5bae9c61-ef8d-4742-8793-ce4a119fe107/project'
OUT='/tmp/claude-0/-home-user-skills/b7070a4f-d2e5-5468-aac7-8aa9227121ce/scratchpad/part1/art/project'
T={n:open(f'{A}/slides/{n}.html').read() for n in ['service','qalam','scholars','pillars','cover','purpose']}
def sub1(p,r,s):
    o,n=re.subn(p,r,s,count=1,flags=re.S); assert n==1,p; return o
def notes(s,t): return re.sub(r'<aside>.*?</aside>','<aside>'+html.escape(t,quote=False)+'</aside>',s,flags=re.S)
src=T['scholars']
GRAIN=re.search(r'<svg class="grain".*?</svg>',src,re.S).group(0)
CORN=''.join(re.findall(r'<div class="corner c\d">.*?</svg></div>',src,re.S))
def dot(c): return f'<svg aria-label="" width="22" height="22" viewBox="-50 -50 100 100"><g fill="{c}"><rect x="-30" y="-30" width="60" height="60"/><rect x="-30" y="-30" width="60" height="60" transform="rotate(45)"/></g></svg>'
LG='/_blob/6a31a50d68b4f7e4d58ebb356511db3c'; LY='/_blob/35a6b3f06228f3ff2da00582f721cf23'
def head(id,cls): return f'<section id="{id}" class="{cls}" data-transition="fade">\n{GRAIN}<div class="frame-o"></div><div class="frame-i"></div>{CORN}\n'
def folio(n,dark=False):
    if dark: return f'<div class="folio pd-folio">{dot("#E3C37E")}<p class="num pd-n">{n}</p>{dot("#E3C37E")}</div>'
    return f'<div class="folio">{dot("#17433A")}<p class="num">{n}</p>{dot("#17433A")}</div>'
def aside(t): return '<aside>'+html.escape(t,quote=False)+'</aside>\n</section>\n'
S={}; N=32
# 32 opener (copy of the latest pillar opener)
s=T['service'].replace('<section id="service"','<section id="excellence"',1)
s=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\1Pillar six · Striving for Excellence\2',s)
s=s.replace('>PILLAR FIVE<','>PILLAR SIX<',1)
s=sub1(r'(<p class="ar pd-ar"[^>]*>)[^<]*(</p>)',r'\1الإحسان\2',s)
s=sub1(r'(<p class="pd-t">)[^<]*(</p>)',r'\1Striving for Excellence\2',s)
s=sub1(r'(<p class="pd-s">)[^<]*(</p>)',r'\1Our identity of iḥsān\2',s)
s=sub1(r'(<p class="pd-foot d3"[^>]*>).*?(</p>)',r'\1Our faith asks us for sincerity, dedication<br>and a determination to give our very best.\2',s)
s=sub1(r'(<p class="num pd-n">)\d+(</p>)',r'\g<1>'+str(N)+r'\2',s)
S['excellence']=notes(s,"6. Striving for Excellence: Our Identity of Iḥsān\n\nIslam teaches us to strive for excellence in everything we do. As Muslims, we should never be content with laziness, carelessness or half-hearted effort. Rather, our faith encourages us to approach our responsibilities with sincerity, dedication and a determination to give our very best.")
# 33 hadith (verse layout)
s=T['qalam'].replace('<section id="qalam" class="paper pillar"','<section id="ihsan" class="paper pillar hasfoot"',1)
s=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\1Striving for Excellence · The Sunnah\2',s)
s=sub1(r'(<p class="pd-num"[^>]*>)[^<]*(</p>)',r'\1THE PROPHET ﷺ SAID\2',s)
s=sub1(r'(<p class="ar gv-ar"[^>]*>).*?(</p>)',r'\1إِنَّ ٱللَّهَ كَتَبَ ٱلْإِحْسَانَ عَلَىٰ كُلِّ شَيْءٍ\2',s)
s=sub1(r'(<p class="gv-tr"[^>]*>).*?(</p>)',r'\1“Indeed, Allah has prescribed excellence in all things.”\2',s)
s=sub1(r'(<p class="gv-ref"[^>]*>).*?(</p>)',r'\1ṢAḤĪḤ MUSLIM\2',s)
s=s.replace('<div class="folio pd-folio">','<p class="gv-foot d3">This is the spirit of <i>iḥsān</i>: doing what is right, doing it well, for the pleasure of Allah.</p>\n<div class="folio pd-folio">',1)
s=sub1(r'(<p class="num pd-n">)\d+(</p>)',r'\g<1>'+str(N+1)+r'\2',s)
S['ihsan']=notes(s,"The Prophet ﷺ said: “Indeed, Allah has prescribed excellence in all things.” (Ṣaḥīḥ Muslim)\n\nThis is the spirit of Iḥsān: striving to do what is right, doing it well and seeking the pleasure of Allah in everything we undertake.")
# 34 legacy of excellence: four works + panel
W=[('ARCHITECTURE','The Alhambra','Breathtaking beauty and intricate geometry · Spain','#102F29'),
   ('ARCHITECTURE','Mimar Sinan','The magnificent Ottoman mosques','#17433A'),
   ('PHILOSOPHY','Ibn Rushd','Remarkable intellectual achievement','#1D4F44'),
   ('HISTORY','Ibn Khaldūn','Extraordinary historical insight','#245B4F')]
tiles=''.join(f'<div class="ht" style="background:{c}"><p class="ht-f">{f}</p><p class="ht-n">{n}</p><p class="ht-d">{d}</p></div>' for f,n,d,c in W)
S['legacy']=(head('legacy','paper herit')+'<div class="hp"></div>\n'+f'<img class="hd-logo" src="{LG}" alt="Imam Muhammad Adam Institute logo">\n<p class="rh-r hp-rh">A legacy of excellence</p>\n{folio(N+2)}\n'
 '<div class="ht-head d1"><p class="kick">THROUGHOUT MUSLIM CIVILISATION</p><h2 class="ht-h">A legacy of <i>excellence</i></h2></div>\n'
 f'<div class="ht-grid ht2 cv-grid lg-grid d2">{tiles}</div>\n'
 '<div class="hp-in d3"><p class="hp-k">NOT HALF-HEARTED EFFORT</p><p class="hp-t">These took years of <i>study</i></p><div class="cv-rule"></div>'
 '<p class="cv-p">Discipline, patience and an unwavering commitment to excellence.</p></div>\n'
 +aside("A Legacy of Excellence\n\nThroughout history, Muslim civilisation produced remarkable examples of excellence in scholarship, architecture, science, literature and craftsmanship.\n\nConsider the breathtaking beauty and intricate geometry of the Alhambra in Spain, or the magnificent mosques designed by the Ottoman architect Mimar Sinan. Think of the intellectual achievements of Ibn Rushd, or the extraordinary historical insights of Ibn Khaldūn.\n\nThese achievements were not the result of carelessness or half-hearted effort. They required years of study, discipline, patience and an unwavering commitment to excellence."))
# 35 Imam Malik and Zayd ibn Thabit (same layout as slide 12)
def col(name,hon,story,became,first):
    return (f'<div class="sc-col{" first" if first else ""}"><p class="sc-name">{name}</p><p class="sc-hon">{hon}</p>'
            f'<p class="ss-story">{story}</p><p class="ss-arrow">◆</p><p class="ss-became">{became}</p></div>')
S['malik']=(head('malik','paper')+f'<img class="hd-logo" src="{LG}" alt="Imam Muhammad Adam Institute logo">\n<p class="rh-r">Striving for Excellence · Our scholars</p>\n'
 '<p class="kick sc-k0 d1">EXCELLENCE IN OUR SCHOLARS</p>\n<div class="sc-duo ss-duo d2">'
 +col('Imām <i>Mālik</i>','raḥimahullāh','Before narrating ḥadīth, he made wuḍūʾ, dressed neatly and sat with dignity','Honouring the words of the Prophet&nbsp;ﷺ',True)
 +col('Sayyidunā Zayd ibn <i>Thābit</i>','raḍiya Allāhu ʿanhu','Asked by the Prophet&nbsp;ﷺ to learn the writing of the Jews','Learnt Hebrew in about two weeks',False)
 +'</div>\n<div class="band d3"><p class="band-t">Discipline, dedication, sincerity and <i>respect</i></p></div>\n'+folio(N+3)+'\n'
 +aside("We see this same dedication in the lives of our great Islamic scholars.\n\nIt is related that whenever Imām Mālik (raḥimahullāh) prepared to narrate the aḥādīth of the Prophet ﷺ, he would perform wuḍūʾ, dress neatly and sit with dignity and respect. He understood the honour of transmitting the words of the Messenger of Allah ﷺ and approached this responsibility with the utmost care.\n\nConsider also Sayyidunā Zayd ibn Thābit (raḍiya Allāhu ʿanhu). When the Prophet ﷺ instructed him to learn the writing of the Jews so that he could assist with correspondence, he dedicated himself to the task and learnt a new language, Hebrew, in approximately two weeks.\n\nThese examples remind us that excellence requires more than ability. It demands discipline, dedication, sincerity and respect for the responsibilities entrusted to us."))
# 36 Excellence in our own lives / mistakes (split like slide 14)
rows=''.join(f'<div class="cl-r"><p class="cl-n">{n}</p><p class="cl-w">{w}</p></div>' for n,w in zip(['i','ii','iii','iv','v'],['Memorising the Qurʾān','Studying Arabic','Solving maths problems','Playing sport','Helping at home']))
S['mistakes']=(head('mistakes','paper herit cls')+'<div class="hp"></div>\n'+f'<img class="hd-logo" src="{LG}" alt="Imam Muhammad Adam Institute logo">\n<p class="rh-r hp-rh">In our own lives</p>\n{folio(N+4)}\n'
 f'<div class="cl-left d1"><p class="kick">IN EVERYTHING WE DO</p><h2 class="cl-h">Our very <i>best</i>, whether…</h2><div class="cl-list d2">{rows}</div></div>\n'
 '<div class="cl-pan d3"><p class="cl-k">AND WHEN WE FALL SHORT</p><p class="mk-big">Excellence is not never making <i>mistakes</i>.</p><div class="cl-rule"></div>'
 '<p class="cl-p3">It is the determination to <b>learn from them, improve and keep striving</b>.</p></div>\n'
 +aside("Striving for Excellence in Our Own Lives\n\nAs young Muslims, we should carry this same spirit of Iḥsān into everything we do. Whether we are memorising the Qurʾān, studying Arabic, solving mathematical problems, participating in sports or helping our parents at home, we should approach every responsibility with sincerity, care and our best effort.\n\nWe should strive to develop discipline, punctuality and perseverance, refusing to allow laziness or distractions to prevent us from reaching our potential.\n\nAnd when we encounter difficulties or experience failure, we should not lose heart. Excellence does not mean never making mistakes; it means having the determination to learn from them, improve ourselves and continue striving.\n\nAbove all, our ambitions must remain guided by humility, gratitude and the desire to earn Allah’s pleasure."))
# 37 Heritage, responsibility, future (green field)
pre=T['purpose'].split('<div class="gv d1">')[0].replace('<section id="purpose"','<section id="future"',1)
pre=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\1Our heritage · Our future\2',pre)
S['future']=(pre+'<div class="ft d1"><p class="pd-num">OUR HERITAGE, OUR RESPONSIBILITY, OUR FUTURE</p>'
 '<p class="ft-a">Knowledge, power and human progress<br>must be guided by</p>'
 '<p class="ft-r d2">faith <span>◆</span> justice <span>◆</span> moral responsibility</p></div>\n'
 '<div class="ft-trio d3"><div class="ft-c"><p class="ft-k">PROUD</p><p class="ft-v">without becoming <i>complacent</i></p></div>'
 '<div class="ft-c"><p class="ft-k">CONFIDENT</p><p class="ft-v">without becoming <i>arrogant</i></p></div>'
 '<div class="ft-c"><p class="ft-k">AMBITIOUS</p><p class="ft-v">without forgetting <i>Allah</i> and His creation</p></div></div>\n'
 +folio(N+5,True)+'\n'
 +aside("Our Heritage, Our Responsibility, Our Future\n\nWe belong to an Ummah that has made remarkable contributions to human civilisation, through a tradition that recognised a fundamental truth: knowledge, power and human progress must be guided by faith, justice and moral responsibility. Without these guiding principles, knowledge can become a tool of exploitation and power an instrument of oppression.\n\nAt The Imam Muhammad Adam Institute, we are privileged to inherit a rich and living scholarly tradition while preparing ourselves for the challenges of the modern world. Our responsibility is neither to remain trapped in the past nor to forget where we came from, but to carry that legacy forward.\n\nWe must strive to be proud of our heritage without becoming complacent, confident in our beliefs without becoming arrogant, and ambitious in our goals without forgetting our responsibility to Allah and His creation."))
# 38 six pillars recap (pillars tiles + a line each)
D=['Know Allah, love His Messenger&nbsp;ﷺ, live by Islam with conviction','Love learning, think deeply, treat knowledge as a sacred trust',
   'Honesty, humility, kindness and respect, even unseen','Firm in our identity, contributing to British society',
   'Use our blessings to serve and bring goodness','Sincerity, discipline and dedication in all we do']
s=T['pillars'].replace('<section id="pillars" class="paper"','<section id="recap" class="paper recap"',1)
s=sub1(r'(<p class="rh-r">)[^<]*(</p>)',r'\1The six pillars\2',s)
s=sub1(r'<div class="pl-head d1">.*?</div>','<div class="pl-head d1"><p class="kick">AS WE REFLECT UPON OUR IDENTITY</p><h2>The six pillars of our <i>identity</i></h2></div>',s)
i=[0]
def addd(m):
    r=m.group(0)+f'<p class="t-d">{D[i[0]]}</p>'; i[0]+=1; return r
s=re.sub(r'<p class="t-en">[^<]*</p>',addd,s)
assert i[0]==6
s=sub1(r'(<p class="num">)\d+(</p>)',r'\g<1>'+str(N+6)+r'\2',s)
S['recap']=notes(s,"The Six Pillars of Our Identity\n\nAs we reflect upon our identity as young Muslims, let us remember the six foundational pillars that should guide our lives:\n\nStrong in Faith (Īmān): Know Allah, love His Messenger ﷺ and live by Islam with conviction.\nSeekers of Knowledge (ʿIlm): Develop a love for learning, think deeply and treat knowledge as a sacred trust.\nNoble in Character (Akhlāq and Adab): Embody honesty, humility, kindness and respect, even when no one is watching.\nConfident in Society: Remain firm in our Islamic identity while contributing positively to British society.\nCommitted to Service (Khidmah): Use our abilities and blessings to serve others and bring goodness to our communities.\nStriving for Excellence (Iḥsān): Pursue Iḥsān through sincerity, discipline and dedication in everything we do.")
# 39 final thought (green field)
pre=T['purpose'].split('<div class="gv d1">')[0].replace('<section id="purpose"','<section id="final"',1)
pre=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\1A final thought\2',pre)
S['final']=(pre+'<div class="fq d1"><p class="pd-num">A FINAL THOUGHT</p>'
 '<p class="fq-q">Our greatest achievement is not simply what we accomplish for ourselves, but the <i>kind of people we become</i> and the <i>goodness we leave behind</i>.</p>'
 '<div class="gv-rule d2"></div><p class="fq-s d3">This is who we are. This is who we aspire to become.</p></div>\n'
 +folio(N+7,True)+'\n'
 +aside("A Final Thought\n\nYears from now, people may not remember the examination grades we achieved, the qualifications we earned or the prizes we collected. But they will remember how we treated them, whether we kept our promises, whether we stood up for what was right and whether our presence made a positive difference in their lives.\n\nOur greatest achievement should not simply be what we accomplish for ourselves, but the kind of individuals we become and the goodness we leave behind.\n\nLet us therefore strive to become a generation of young Muslims who are strong in faith, rich in knowledge, noble in character, confident in their identity, dedicated to serving others and determined to pursue excellence.\n\nThis is the identity we aspire to develop, the responsibility we must embrace and the legacy we must strive to carry forward.\n\nThis is who we are. This is who we aspire to become. And this is the identity we seek to nurture at The Imam Muhammad Adam Institute."))
# 40 closing = the cover again
s=T['cover'].replace('<section id="cover"','<section id="closing"',1)
S['closing']=re.sub(r'<aside>.*?</aside>','<aside>JazākumAllāhu khayran.</aside>',s,flags=re.S) if '<aside>' in s else s.replace('</section>','<aside>JazākumAllāhu khayran.</aside>\n</section>')
for k,v in S.items(): open(f'{OUT}/slides/{k}.html','w').write(v)
css=open(f'{A}/deck.css').read()
add="""
/* ==== Section 4 additions ==== */
.lg-grid .ht-d { font-size: 26px; font-style: italic; color: var(--on); }
.mk-big { font-size: 64px; line-height: 1.08; font-weight: 500; color: var(--paper); margin-top: 18px; }
.mk-big i { color: var(--gold-l); }
.ft { position: absolute; left: 160px; top: 190px; width: 1600px; text-align: center; }
.ft-a { font-size: 64px; font-weight: 500; line-height: 1.15; color: var(--paper); margin-top: 26px; }
.ft-r { font-size: 64px; font-style: italic; color: var(--gold-l); margin-top: 22px; padding: 18px 0; border-top: 1px solid rgba(227, 195, 126, 0.45); border-bottom: 1px solid rgba(227, 195, 126, 0.45); }
.ft-r span { font-style: normal; font-size: 30px; vertical-align: middle; }
.ft-trio { position: absolute; left: 160px; top: 680px; width: 1600px; display: grid; grid-template-columns: 1fr 1fr 1fr; }
.ft-c { text-align: center; padding: 0 30px; border-left: 1px solid rgba(227, 195, 126, 0.4); }
.ft-c:first-child { border-left: none; }
.ft-k { font-size: 24px; letter-spacing: 5px; color: var(--gold-l); }
.ft-v { font-size: 36px; line-height: 1.25; color: var(--paper); margin-top: 10px; }
.ft-v i { color: var(--gold-l); }
section.recap .tile { height: 250px; justify-content: flex-end; }
section.recap .t-ar { font-size: 60px; line-height: 1.5; }
.t-d { font-size: 25px; font-style: italic; line-height: 1.25; color: var(--on); margin-top: 8px; }
section.recap .t-en { margin-top: 6px; }
.fq { position: absolute; left: 260px; top: 200px; width: 1400px; height: 700px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }
.fq-q { font-size: 62px; line-height: 1.22; color: var(--paper); margin-top: 30px; }
.fq-q i { color: var(--gold-l); }
.fq-s { font-size: 36px; font-style: italic; color: var(--on); }
"""
if '.ft-trio' not in css: css+=add
open(f'{OUT}/deck.css','w').write(css)
d=json.load(open(f'{A}/deck.json'))
for k in S:
    if k not in d['order']: d['order'].append(k)
d['sections']['s9']={"description":"Pillar six: Striving for Excellence, our identity of iḥsān.","start":"excellence"}
d['sections']['s10']={"description":"Our heritage and future, the six pillars, and a final thought.","start":"future"}
json.dump(d,open(f'{A}/deck.json','w'),ensure_ascii=False,indent=1)
print(len(d['order']), list(S))
