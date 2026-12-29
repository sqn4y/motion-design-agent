import sys,os,math,bisect,json
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
movie=base.parents[1]/'Исходники'/'copy_1F274211-EF1C-45CB-BC0E-AC62232AE15D.mov'
dest=base.parents[1]/'Готовые'
title='Claude и VPS — студийный монтаж'
fps=30
F=lambda t:round(float(t)*30)
def smpte(f):
    m=round(f*1000/30)
    return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
sections=[]
def add(name,spans,captions,events='',speed=1.075):
    sections.append(Take(name,spans,captions,events,speed))
class Take:
    def __init__(self,id,spans,caps,events,speed):
        self.id=id
        self.start=sum(len(s.frames) for s in sections)
        self.ranges=[]; self.frames=[]
        for row in spans.split('/'):
            a,b=map(F,row.split())
            outn=round((b-a)/speed)
            self.ranges.append((len(self.frames),a,b,outn))
            self.frames.extend(a+min(b-a-1,math.floor((k+.48)*(b-a)/outn)) for k in range(outn))
        self.n=len(self.frames)
        self.d=self.n/30
        self.c=[]
        for row in caps.strip().splitlines():
            clock,style,value=row.split(' ',2)
            line=value.split('|')
            starts=[self.index(t) for t in clock.split('/')]
            assert len(starts)==len(line),(starts,line)
            self.c.append((starts,style,line))
        assert not self.c[0][0][0]
        self.fx=[]
        for evt in events.split():
            tick,kind=evt.split(':')
            self.fx.append((self.index(tick),kind))
    def index(self,s):return bisect.bisect_left(self.frames,F(s))
    def cue(self,i):
        j=bisect.bisect_right([t[0] for t,_,_ in self.c],i)-1
        return (*self.c[j],self.c[j+1][0][0] if j+1<len(self.c) else self.n)

# Speech, camera changes and music cues are tied to the source clock in seconds.
add('ask','10.30 13.47', '''
10.30/10.67/11.22 intro Как|работать|с Claude,
12/12.40/12.70/12.87 forbid чтобы|тебя|не|забанили?
''','10.30:shutter 10.64:tap 11.24:air 11.31:chord 12:swipe 12.85:stamp',1.04)
add('vpn','13.73 15.87','''
13.73/14.22 vpn Ни один|VPN
14.82/15.14 neg тебе|не поможет.
''','13.73:drop 14.22:pop 15.10:zap')
add('only','22.83 23.8/24.03 24.65','''
22.83/23.25/24.03 only Тебе|поможет|только
''','22.83:air 24.03:tick')
add('server','29.67 30.61/30.73 31.95/32.02 33.04','''
29.67/30.73/31.30 server виртуальный|приватный|сервер.
32.02 acronym VPS.
''','29.67:rip 30.73:tap 31.3:tap 32.02:shutter 32.04:drop',1.07)
add('what','33.18 34.40/90.03 92.25','''
33.18/33.78 q Что же это|такое?
90.03/90.35 lower Это|обычный
91.08/91.54 big мощный|компьютер,
''','33.18:swipe 90.03:tap 91.08:low 91.53:tick')
add('split','92.47 93.18/93.29 95.91','''
92.47/93.29/93.54 split который|был|разделён
94.06/94.60/95.32 steps на несколько|виртуальных|машин.
''','92.47:drop 93.48:riser 93.79:split 94.04:split 94.32:split 95.32:click')
add('example','53.80 56.10','''
53.80 aside Допустим,
54.64/55.39 blue ты арендовал|VPS
''','53.8:air 54.66:tick 55.39:pop')
add('de','56.2 57.46','''
56.20/56.60 country где-то|в Германии.
''','56.20:paper 56.6:shutter',1.0)
add('remote','100.77 102.13/102.23 103.15','''
100.77/101.30/102.23 lower Ты на этом|виртуальном|сервере
102.65 lower можешь
''','100.77:swipe 101.30:tap 102.35:tick',1.03)
add('agent','103.27 105.14/105.29 106.92','''
103.27/103.90/104.21 agent развернуть|своего|ИИ-агента.
105.29/106.11/106.36 logo В нашем случае|это|Claude.
''','103.27:air 103.42:keys 104.21:chord 105.29:lift 106.36:ping',1.02)
add('home','107.2 109.63','''
107.2/107.97 big И со своего|компьютера,
108.49/108.87 lower который|находится
''','107.2:swipe 107.97:tick 108.53:tap')
add('ru','109.86 111.17','''
109.86/110.33 country где-то|в России,
''','109.86:paper 110.36:shutter',1.)
add('route','111.23 111.98/112.09 115.61','''
111.23/112.09/112.71 route ты можешь|виртуально|подключаться
113.42/113.83/114.49 link к своей|виртуальной|машине
114.80 land в Германии
''','111.23:drop 112.09:tap 112.75:lift 113.52:ping 114.8:chord')
add('return','115.77 116.9/117.25 118.35/118.90 119.80','''
115.77/117.25/117.63 use и пользоваться|своим|Claude
118.9 aside как обычно.
''','115.77:swipe 117.62:pop 118.94:tap',1.04)
add('view','159.9 162.8','''
159.90 brand Anthropic
160.40/160.78 lower не будет|видеть
161.15/162 big твой IP-адрес|из России.
''','159.9:low 160.4:tap 161.15:keys 162:tick',1.03)
add('ip','162.88 164.03/164.27 165.39/165.49 166.97','''
162.88/163.29 reveal Он будет|видеть лишь
164.27 ip IP-адреса
165.49/165.83/166.43 ip2 твоих|виртуальных|машин.
''','162.88:swipe 163.51:scan 164.27:click 165.49:split 165.78:split 166.13:split')
add('help','232.57 236.70','''
232.57/233.06/233.59 warm Если тебе|нужна|помощь
234.05/234.46 blue в аренде|VPS
235.29/235.83 lower и его|настройке,
''','232.57:lift 233.59:chord 234.46:pop 235.83:click',1.035)
add('send','238.59 241.87','''
238.59/238.98/239.32/239.89 send просто|напиши|в комментариях|«VPS».
240.29/240.94/241.26 lower Моя команда|с тобой|свяжется,
''','238.59:swipe 239.08:tick 239.68:three 240.23:send 241.20:tick',1.)
add('close','242.12 242.77/242.94 244.68','''
242.12/242.94/243.48 final и мы|всё тебе|настроим.
''','242.12:air 243.46:finish',1.)
sec={s.id:s for s in sections}
N=sum(s.n for s in sections)
def subtitles():
    items=[]
    for s in sections:
        for i,(times,style,parts) in enumerate(s.c):
            a=s.start+times[0]
            b=s.start+s.cue(times[0])[-1]
            phrase=' '.join(parts)
            if style=='server':phrase='виртуальный приватный сервер.'
            if style=='ip2':phrase='твоих виртуальных машин.'
            if style=='send':phrase='просто напиши в комментариях\n«VPS».'
            if items and (items[-1][1]-items[-1][0]<20 or style=='acronym') and len(phrase)+len(items[-1][2])<58 and '\n' not in items[-1][2] and '\n' not in phrase:
                a,_,prev=items.pop()
                phrase=prev+(' ' if len(prev)+len(phrase)<33 else '\n')+phrase
                if style=='agent':phrase='можешь развернуть\nсвоего ИИ-агента.'
            items.append((a,b,phrase))
    return '\n\n'.join(f'{n+1}\n{smpte(a)} --> {smpte(b)}\n{p}' for n,(a,b,p) in enumerate(items))+'\n'
if __name__=='__main__':
    for s in sections:
        print(s.id,s.n,'%.2f -> %.2f'%(s.start/30,(s.start+s.n)/30),[(list(round(t/30,2) for t in tt),sty) for tt,sty,_ in s.c])
    print(N,N/30)
    (base/'voice.srt').write_text(subtitles(),encoding='utf-8-sig')
