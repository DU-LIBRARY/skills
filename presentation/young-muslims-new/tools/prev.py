import json, os, re, shutil
S='/tmp/claude-0/-home-user-skills/b7070a4f-d2e5-5468-aac7-8aa9227121ce/scratchpad'
A=S+'/artifact-files/5bae9c61-ef8d-4742-8793-ce4a119fe107/project'; D=S+'/part1/deck'
out=os.getcwd(); shutil.rmtree(out+'/project',ignore_errors=True); shutil.copytree(A,out+'/project')
deck=json.load(open(A+'/deck.json')); css=open(A+'/deck.css').read()
links=''.join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck['faces'].values())
BL={'6a31a50d68b4f7e4d58ebb356511db3c':D+'/logo-green-c.png','35a6b3f06228f3ff2da00582f721cf23':D+'/logo-gold-c.png','8a274f387e726b42b354c33eb97f2d1b':D+'/callig-gold.png'}
G=f'<div class="grain" style="background:url(file://{D}/grain.png);background-size:256px;opacity:.5"></div>'
for sid in deck['order']:
    sec=open(f'{A}/slides/{sid}.html').read()
    for b in re.findall(r'/_blob/([0-9a-f]+)',sec): assert b in BL,(sid,b)
    sec=re.sub(r'/_blob/([0-9a-f]+)',lambda m:'file://'+BL[m.group(1)],sec)
    sec=re.sub(r'<svg class="grain".*?</svg>',G,sec,flags=re.S)
    sec=re.sub(r'<svg[^>]*viewBox="0 0 1920 1080"[^>]*>(?:(?!</svg>).)*feTurbulence.*?</svg>',G.replace('class="grain"','class="grain" data-g'),sec,flags=re.S)
    open(f'{out}/prev-{sid}.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8">{links}<style>body{{margin:0}}section{{position:relative;display:block;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}}aside{{display:none}}*{{animation:none!important;transition:none!important}}{css}</style></head><body>{sec}</body></html>')
print(len(deck['order']))
