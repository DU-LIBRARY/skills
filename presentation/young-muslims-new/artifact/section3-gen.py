import re, html, json, sys
A='/tmp/claude-0/-home-user-skills/b7070a4f-d2e5-5468-aac7-8aa9227121ce/scratchpad/artifact-files/5bae9c61-ef8d-4742-8793-ce4a119fe107/project'
OUT='/tmp/claude-0/-home-user-skills/b7070a4f-d2e5-5468-aac7-8aa9227121ce/scratchpad/part1/art/project'
T={n:open(f'{A}/slides/{n}.html').read() for n in ['character','qalam','sunnah','askself']}
def notes(s,t): return re.sub(r'<aside>.*?</aside>','<aside>'+html.escape(t,quote=False)+'</aside>',s,flags=re.S)
def sub1(pat,rep,s):
    r,n=re.subn(pat,rep,s,count=1,flags=re.S); assert n==1,pat; return r
def num(s,n,cls): return sub1(r'(<p class="'+cls+r'">)\d+(</p>)', r'\g<1>'+str(n)+r'\2', s)
S={}
# ---------- pillar openers
def opener(id,n,which,ar,title,subt,foot,rh,nt):
    s=T['character'].replace('<section id="character"',f'<section id="{id}"',1)
    s=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\g<1>'+rh+r'\2',s)
    s=sub1(r'>PILLAR THREE<','>'+which+'<',s)
    s=sub1(r'<p class="ar pd-ar"[^>]*>الأخلاق</p>',f'<p class="ar pd-ar" style="margin-top:10px;margin-bottom:34px">{ar}</p>',s)
    s=sub1(r'<p class="pd-t">[^<]*</p>',f'<p class="pd-t">{title}</p>',s)
    s=sub1(r'<p class="pd-s">[^<]*</p>',f'<p class="pd-s">{subt}</p>',s)
    s=sub1(r'(<p class="pd-foot d3"[^>]*>).*?(</p>)',r'\g<1>'+foot+r'\2',s)
    s=num(s,n,'num pd-n'); return notes(s,nt)
# ---------- verse / single hadith on the green field
def verse(id,n,rh,kick,ar,tr,ref,nt,foot=None,trsize=None,arsize=None):
    s=T['qalam'].replace('<section id="qalam"',f'<section id="{id}"',1)
    s=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\g<1>'+rh+r'\2',s)
    s=sub1(r'(<p class="pd-num"[^>]*>)[^<]*(</p>)',r'\g<1>'+kick+r'\2',s)
    s=sub1(r'(<p class="ar gv-ar"[^>]*>).*?(</p>)',r'\g<1>'+ar+r'\2',s)
    s=sub1(r'(<p class="gv-tr"[^>]*>).*?(</p>)',r'\g<1>'+tr+r'\2',s)
    s=sub1(r'(<p class="gv-ref"[^>]*>).*?(</p>)',r'\g<1>'+ref+r'\2',s)
    if trsize: s=s.replace('<p class="gv-tr" style="font-size:57px;',f'<p class="gv-tr" style="font-size:{trsize}px;',1)
    if arsize: s=s.replace('<p class="ar gv-ar" style="font-size:95px"',f'<p class="ar gv-ar" style="font-size:{arsize}px"',1)
    if foot: s=s.replace('<div class="folio pd-folio">',f'<p class="gv-foot d3">{foot}</p>\n<div class="folio pd-folio">',1)
    s=num(s,n,'num pd-n'); return notes(s,nt)
# ---------- two ahadith stacked
def hadith2(id,n,rh,items,nt):
    s=T['sunnah'].replace('<section id="sunnah"',f'<section id="{id}"',1)
    s=sub1(r'(<p class="pd-rh">)[^<]*(</p>)',r'\g<1>'+rh+r'\2',s)
    cols=''.join(f'<div class="sn-c{" first" if i==0 else ""}"><p class="ar sn-ar">{a}</p><p class="sn-tr">{t}</p><p class="sn-ref">{r}</p></div>' for i,(a,t,r) in enumerate(items))
    s=sub1(r'(<div class="sn sv d2">).*?(</div></div>)(?=\s*<div class="folio)',r'\g<1>'+cols+'</div>',s)
    s=num(s,n,'num pd-n'); return notes(s,nt)
# ---------- deep panel left, numbered list right
def split(id,n,rh,kick,h,foot,rows,nt):
    s=T['askself'].replace('<section id="askself"',f'<section id="{id}"',1)
    s=sub1(r'(<p class="ax-rh">)[^<]*(</p>)',r'\g<1>'+rh+r'\2',s)
    s=sub1(r'(<div class="ax-in d1">\s*<p class="pd-num">)[^<]*(</p>)',r'\g<1>'+kick+r'\2',s)
    s=sub1(r'(<p class="ax-h">).*?(</p>)',r'\g<1>'+h+r'\2',s)
    s=sub1(r'(<p class="ax-f">).*?(</p>)',r'\g<1>'+foot+r'\2',s)
    rr=''.join(f'<div class="ax-r"><p class="ax-n">{i+1:02d}</p><p class="ax-q">{q}</p></div>' for i,q in enumerate(rows))
    s=sub1(r'(<div class="ax-list d2">).*?(</div>)(?=\s*<div class="folio">)',r'\g<1>'+rr+r'\2',s)
    s=num(s,n,'num'); return notes(s,nt)

def furn_from(tpl,id,cls):
    s=T[tpl]
    grain=re.search(r'<svg class="grain".*?</svg>',s,re.S).group(0)
    corners=''.join(re.findall(r'<div class="corner c\d">.*?</svg></div>',s,re.S))
    return f'<section id="{id}" class="{cls}" data-transition="fade">\n{grain}<div class="frame-o"></div><div class="frame-i"></div>{corners}\n'
SMG='<svg aria-label="" width="22" height="22" viewBox="-50 -50 100 100"><g fill="#17433A"><rect x="-30" y="-30" width="60" height="60"/><rect x="-30" y="-30" width="60" height="60" transform="rotate(45)"/></g></svg>'
LG='/_blob/6a31a50d68b4f7e4d58ebb356511db3c'
def folio(n): return f'<div class="folio">{SMG}<p class="num">{n}</p>{SMG}</div>'
def aside(t): return '<aside>'+html.escape(t,quote=False)+'</aside>\n</section>\n'

N=20
S['society']=opener('society',N,'PILLAR FOUR','المجتمع','Confident in Society','Our identity as British Muslims',
  'Our commitment to Islam and our responsibility to wider society<br>are not in conflict.','Pillar four · Confident in Society',
  "4. Confident in Society: Our Identity as British Muslims\n\nAs Muslims growing up in Britain, we are an important part of the society in which we live. Our commitment to Islam and our responsibility towards wider society are not in conflict. Rather, our faith should inspire us to contribute positively to the world around us.")
S['hujurat']=verse('hujurat',N+1,'Confident in Society · The Qurʾān','ALLAH TAʿĀLĀ SAYS',
  'يَٰٓأَيُّهَا ٱلنَّاسُ إِنَّا خَلَقْنَٰكُم مِّن ذَكَرٍ وَأُنثَىٰ<br>وَجَعَلْنَٰكُمْ شُعُوبًا وَقَبَآئِلَ لِتَعَارَفُوٓا۟',
  '“O mankind! Indeed, We created you from a male and a female<br>and made you into peoples and tribes so that you may know one another.”','SŪRAT AL-ḤUJURĀT 49:13',
  "Islam teaches us to recognise and respect human diversity as part of Allah’s creation. Allah tells us in the Noble Qurʾān: “O mankind! Indeed, We created you from a male and a female and made you into peoples and tribes so that you may know one another.” (Sūrat al-Ḥujurāt: 13)\n\nOur differences in ethnicity, culture and background should not become barriers between us. Rather, they provide opportunities for understanding, cooperation and mutual respect.",
  trsize=44,arsize=84)
S['dignity']=hadith2('dignity',N+2,'Confident in Society · The Prophetic example',[
  ('أَلَيْسَتْ نَفْسًا','“Is it not a soul?” The Prophet ﷺ, standing for a Jewish funeral','ṢAḤĪḤ AL-BUKHĀRĪ 1312'),
  ('مَا زَالَ جِبْرِيلُ يُوصِينِي بِالْجَارِ حَتَّى ظَنَنْتُ أَنَّهُ سَيُوَرِّثُهُ','“Jibrīl continued to advise me regarding the neighbour until I thought he would make him an heir.”','ṢAḤĪḤ AL-BUKHĀRĪ AND ṢAḤĪḤ MUSLIM')],
  "The Prophetic Example of Human Dignity\n\nThe Prophet ﷺ demonstrated this principle through his own conduct. On one occasion, a Jewish funeral procession passed by, and the Prophet ﷺ stood up out of respect. When the Companions pointed out that the deceased was Jewish, he replied: “Is it not a soul?” (Ṣaḥīḥ al-Bukhārī, 1312)\n\nWhat a powerful reminder of the dignity and respect owed to every human being, regardless of their religion or background.\n\nCaring for Our Neighbours\n\nIslam also places tremendous importance on the rights of our neighbours. The Prophet ﷺ said: “Jibrīl continued to advise me regarding the neighbour until I thought he would make him an heir.” (Ṣaḥīḥ al-Bukhārī and Ṣaḥīḥ Muslim)\n\nSayyidunā ʿAbdullāh ibn ʿAmr (raḍiya Allāhu ʿanhumā) would remind his family to share meat with their Jewish neighbour. (Jāmiʿ al-Tirmidhī, 1943) Our kindness, generosity and sense of responsibility must extend to everyone around us, not only those who share our faith.")
S['actions']=split('actions',N+3,'Confident in Society · Our responsibility','OUR RESPONSIBILITY','Simple,<br><i>meaningful</i><br>actions',
  'Our schools, neighbourhoods and communities should be better places because we are in them.',
  ['Supporting <i>food banks</i>','Helping <i>elderly</i> neighbours','Caring for our local <i>environment</i>','Taking part in <i>charitable</i> initiatives','<i>Assisting</i> those in need','Projects that <i>improve</i> our communities'],
  "Our Responsibility as British Muslims\n\nAs young Muslims, we should aspire to become responsible, compassionate and active members of British society, without compromising our Islamic principles and values.\n\nWe can demonstrate this through simple but meaningful actions: supporting food banks, helping elderly neighbours, caring for our local environment, participating in charitable initiatives, assisting those in need and contributing to projects that improve our communities.\n\nBut our contribution should extend beyond acts of charity. We should be recognised for our honesty, fairness, trustworthiness and willingness to stand up for what is right. Our schools, neighbourhoods and wider communities should be better places because of our presence within them.\n\nWe should never see our Islamic identity as an obstacle to contributing to society. Rather, it should be the very foundation that inspires us to do so.")
S['justice']=verse('justice',N+4,'Confident in Society · Standing for justice','ALLAH TAʿĀLĀ SAYS',
  'يَٰٓأَيُّهَا ٱلَّذِينَ ءَامَنُوا۟ كُونُوا۟ قَوَّٰمِينَ بِٱلْقِسْطِ<br>شُهَدَآءَ لِلَّهِ وَلَوْ عَلَىٰٓ أَنفُسِكُمْ',
  '“O believers! Stand firmly for justice as witnesses for Allah,<br>even against yourselves.”','SŪRAT AL-NISĀʾ 4:135',
  "Standing Firmly for Justice\n\nAnother defining part of our identity as Muslims is our unwavering commitment to justice, fairness and the dignity of every human being. Allah commands us: “O believers! Stand firmly for justice as witnesses for Allah, even against yourselves.” (Sūrat al-Nisāʾ: 135)\n\nJustice is not something we uphold only when it benefits us. It is a principle we must stand for, even when it is difficult or goes against our own interests.\n\nWe should therefore reject racism, discrimination, bullying and exploitation, whether directed towards Muslims or any other community. We must never allow the prejudice of others to make us prejudiced ourselves.",
  foot='Justice is a principle we stand for, even when it is difficult<br>or goes against our own interests.',trsize=48,arsize=84)
# coffee: a route across the page
stops=[('YEMEN','Where coffee drinking <i>flourished</i>'),('THE MUSLIM WORLD','Spread through its <i>cities and markets</i>'),('EUROPE','Eventually <i>reached</i> the continent'),('LONDON','Central to its famous <i>coffeehouses</i>')]
route=''.join(f'<div class="cf-s"><div class="cf-dot"></div><p class="cf-k">{k}</p><p class="cf-v">{v}</p></div>' for k,v in stops)
S['coffee']=(furn_from('askself','coffee','paper')+f'<img class="hd-logo" src="{LG}" alt="Imam Muhammad Adam Institute logo">\n<p class="rh-r">Confident in Society · Our legacy</p>\n{folio(N+5)}\n'
  '<div class="cen cf-top d1"><p class="kick">A LEGACY OF COEXISTENCE AND CONTRIBUTION</p><h2>Even something as familiar as <i>coffee</i></h2></div>\n'
  f'<div class="cf-line d2"></div><div class="cf-route d2">{route}</div>\n'
  '<div class="band d3"><p class="band-t">Muslims have not merely lived alongside others. They have <i>enriched</i> them.</p></div>\n'
  +aside("A Legacy of Coexistence and Contribution\n\nWhen the Prophet ﷺ established the Muslim community in Madīnah, he concluded agreements that set out rights and responsibilities for different groups, including Jewish communities.\n\nMuslim merchants, travellers and scholars helped connect distant civilisations, spreading knowledge, ideas and innovations across Africa, Asia and Europe.\n\nEven something as familiar as coffee has an interesting connection to our history. Coffee drinking flourished in Yemen and spread through the Muslim world before eventually reaching Europe, where it became central to the famous coffeehouses of London.\n\nOur history reminds us that Muslims have not merely lived alongside other communities. They have contributed to their development and enrichment. That legacy continues in Britain today: doctors and nurses, teachers, scientists and engineers, entrepreneurs, charity workers and public servants.\n\nAnd now, it is our responsibility to carry this legacy forward."))
S['service']=opener('service',N+6,'PILLAR FIVE','الخدمة','Committed to Service','Our identity of khidmah and responsibility',
  'True greatness is not measured by what we accumulate for ourselves,<br>but by the good we bring to the lives of others.','Pillar five · Committed to Service',
  "5. A Life of Service: Our Identity of Khidmah and Responsibility\n\nIn Islam, true greatness is not measured by how much we accumulate for ourselves, but by how much good we bring to the lives of others.")
S['qasas']=verse('qasas',N+7,'Committed to Service · The Qurʾān','ALLAH TAʿĀLĀ SAYS','وَأَحْسِن كَمَآ أَحْسَنَ ٱللَّهُ إِلَيْكَ',
  '“And do good as Allah has done good to you.”','SŪRAT AL-QAṢAṢ 28:77',
  "Allah reminds us in the Noble Qurʾān: “And do good as Allah has done good to you.” (Sūrat al-Qaṣaṣ: 77)\n\nEvery blessing Allah has given us, whether our health, wealth, knowledge, intelligence, time or talents, comes with a responsibility. Our abilities are not simply gifts to enjoy, but trusts (amānāt) that we must use wisely and for the benefit of others.\n\nOur knowledge should help us educate and guide others. Our wealth should enable us to support those in need. Our strength should protect the vulnerable, and our influence should bring goodness into the lives of others.",
  foot='Every blessing Allah has given us is an <i>amānah</i>,<br>a trust to use for the benefit of others.')
S['aid']=verse('aid',N+8,'Committed to Service · The Sunnah','THE PROPHET ﷺ SAID','وَٱللَّهُ فِي عَوْنِ ٱلْعَبْدِ مَا كَانَ ٱلْعَبْدُ فِي عَوْنِ أَخِيهِ',
  '“Allah continues to assist His servant<br>as long as the servant assists his brother.”','ṢAḤĪḤ MUSLIM',
  "This is the essence of khidmah: a life of service, compassion and responsibility. The Prophet ﷺ beautifully expressed this principle when he said: “Allah continues to assist His servant as long as the servant assists his brother.” (Ṣaḥīḥ Muslim)",
  foot='This is the essence of <i>khidmah</i>: a life of service, compassion and responsibility.',arsize=84)
S['ithar']=verse('ithar',N+9,'Committed to Service · The Ṣaḥābah','ALLAH TAʿĀLĀ SAYS','وَيُؤْثِرُونَ عَلَىٰٓ أَنفُسِهِمْ وَلَوْ كَانَ بِهِمْ خَصَاصَةٌ',
  '“And they give preference to others over themselves,<br>even though they themselves are in need.”','SŪRAT AL-ḤASHR 59:9',
  "The Spirit of Service Among the Ṣaḥābah\n\nThe Companions of the Prophet ﷺ demonstrated extraordinary generosity and selflessness. A hungry man came to the Prophet ﷺ seeking food. An Anṣārī Companion welcomed him home, though he and his wife had barely enough for their own family. They put out the lamp and pretended to eat alongside him, so that their guest could eat without embarrassment, and went to sleep hungry. Allah praised them: “And they give preference to others over themselves, even though they themselves are in need.” (Sūrat al-Ḥashr: 9; Ṣaḥīḥ al-Bukhārī, 3798)\n\nSayyidunā ʿUthmān ibn ʿAffān (raḍiya Allāhu ʿanhu) purchased the Well of Rūmah in Madīnah and made its water available to all. The true value of wealth lies in the good we accomplish through it.",
  foot='The Companions showed extraordinary generosity and selflessness.',arsize=88)
# civilisation: four institutions + featured hospital panel
inst=[('HEALING','Hospitals','#102F29'),('LEARNING','Centres of learning','#17433A'),('ENDOWMENT','Awqāf','#1D4F44'),('PUBLIC GOOD','Public facilities','#245B4F')]
tiles=''.join(f'<div class="ht" style="background:{c}"><p class="ht-f">{f}</p><p class="ht-n">{n}</p></div>' for f,n,c in inst)
S['civilisation']=(furn_from('askself','civilisation','paper herit')+'<div class="hp"></div>\n'
  f'<img class="hd-logo" src="{LG}" alt="Imam Muhammad Adam Institute logo">\n<p class="rh-r hp-rh">Our heritage of service</p>\n{folio(N+10)}\n'
  '<div class="ht-head d1"><p class="kick">INSPIRED BY KHIDMAH</p><h2 class="ht-h">A civilisation built upon <i>service</i></h2></div>\n'
  f'<div class="ht-grid ht2 cv-grid d2">{tiles}</div>\n'
  '<p class="cv-note d2">Serving communities across the Muslim world</p>\n'
  '<div class="hp-in d3"><p class="hp-k">FOR EXAMPLE</p><p class="hp-t">The Aḥmad ibn Ṭūlūn <i>Hospital</i></p><p class="cv-place">EGYPT</p>'
  '<div class="cv-rule"></div><p class="cv-p">Part of a wider tradition of providing medical care to those in need.</p></div>\n'
  +aside("A Civilisation Built Upon Service\n\nThroughout Islamic history, this spirit of khidmah inspired remarkable institutions dedicated to the welfare of society. Muslims established hospitals, centres of learning, charitable endowments (awqāf) and public facilities that served communities across the Muslim world.\n\nHospitals such as the Aḥmad ibn Ṭūlūn Hospital in Egypt reflected a wider tradition of providing medical care to those in need.\n\nThat same responsibility remains with us today. A doctor who relieves suffering, a teacher who nurtures young minds, an engineer who improves people’s lives, a businessperson who acts with honesty, or an Islamic scholar who guides the community can all make their work a means of khidmah when guided by sincere intentions."))
S['shepherd']=verse('shepherd',N+11,'Committed to Service · True leadership','THE PROPHET ﷺ SAID','كُلُّكُمْ رَاعٍ وَكُلُّكُمْ مَسْئُولٌ عَنْ رَعِيَّتِهِ',
  '“Each of you is a shepherd, and each of you<br>is responsible for those under his care.”','ṢAḤĪḤ AL-BUKHĀRĪ AND ṢAḤĪḤ MUSLIM',
  "True Leadership Is Service\n\nIslam teaches us that leadership is not about prestige, authority or status. It is about responsibility, accountability and service to others. The Prophet ﷺ said: “Each of you is a shepherd, and each of you is responsible for those under his care.” (Ṣaḥīḥ al-Bukhārī and Ṣaḥīḥ Muslim)\n\nWhether we become scholars, professionals, community leaders or parents, we will all carry responsibilities towards others. True leadership is not measured by how many people serve us, but by how faithfully we fulfil our responsibilities towards those entrusted to our care.",
  foot='<b>True leadership is service</b>, measured by how faithfully we care for those entrusted to us.')
for k,v in S.items(): open(f'{OUT}/slides/{k}.html','w').write(v)
css=open(f'{A}/deck.css').read()
add="""
/* ==== Section 3 additions ==== */
.gv-foot { width: 1300px; font-size: 34px; font-style: italic; line-height: 1.35; color: var(--on); margin-top: 52px; padding-top: 26px; border-top: 1px solid rgba(227, 195, 126, 0.4); }
.gv-foot i, .gv-foot b { color: var(--gold-l); font-weight: 500; }
.cf-top { top: 236px; }
.cf-line { position: absolute; left: 330px; top: 506px; width: 1260px; height: 2px; background: var(--ink); }
.cf-route { position: absolute; left: 150px; top: 490px; width: 1620px; display: grid; grid-template-columns: repeat(4, 1fr); }
.cf-s { display: flex; flex-direction: column; align-items: center; text-align: center; padding: 0 20px; }
.cf-dot { width: 30px; height: 30px; background: var(--gold); transform: rotate(45deg); box-shadow: 0 0 0 8px var(--paper); }
.cf-k { font-size: 24px; letter-spacing: 5px; color: var(--acc); margin-top: 34px; }
.cf-v { font-size: 36px; line-height: 1.25; color: var(--ink); margin-top: 10px; }
.cf-v i { color: var(--acc); }
.cv-grid .ht { height: 190px; justify-content: space-between; }
.cv-grid .ht-n { font-size: 52px; }
.cv-note { position: absolute; left: 150px; top: 820px; width: 1060px; font-size: 32px; font-style: italic; color: var(--soft); }
.cv-place { font-size: 24px; letter-spacing: 5px; color: var(--gold-l); margin-top: 18px; }
.cv-rule { width: 100px; height: 2px; background: var(--gold-l); margin: 40px 0 30px; }
.cv-p { font-size: 36px; font-style: italic; line-height: 1.35; color: var(--on); }
"""
if '.gv-foot' not in css: css+=add
open(f'{OUT}/deck.css','w').write(css)
d=json.load(open(f'{A}/deck.json'))
for k in S:
    if k not in d['order']: d['order'].append(k)
d['sections']['s7']={"description":"Pillar four: Confident in Society, our identity as British Muslims.","start":"society"}
d['sections']['s8']={"description":"Pillar five: Committed to Service, our identity of khidmah.","start":"service"}
json.dump(d,open(f'{A}/deck.json','w'),ensure_ascii=False,indent=1)
print(len(d['order']), list(S))
