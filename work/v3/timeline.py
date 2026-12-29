from pathlib import Path
import math,bisect
root=Path(__file__).resolve().parent
movie=root.parent.parent/'Исходники'/'copy_1F274211-EF1C-45CB-BC0E-AC62232AE15D.mov'
out=root.parent.parent/'Готовые'
title='Claude и VPS'
F=30
def f(t):return int(round(float(t)*30))
def ts(k):
    m=round(k*1000/F)
    return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
scenes=[]
class Scene:
    def __init__(self,id,spans,captions,fx):
        self.id=id
        self.start=sum(s.n for s in scenes)
        self.ranges=[]
        self.map=[]
        for pair in spans.split(';'):
            a,b=map(f,pair.split())
            self.ranges.append((len(self.map),a,b-a))
            self.map.extend(range(a,b))
        self.n=len(self.map); self.d=self.n/F
        self.cues=[]
        for row in captions.strip().splitlines():
            tm,txt=row.strip().split(' ',1)
            parts=txt.split('|')
            starts=[self.index(t) for t in tm.split('/')]
            assert len(parts)==len(starts),row
            self.cues.append((starts,parts))
        assert self.cues[0][0][0]==0,id
        self.fx=[]
        for v in fx.split():
            t,ev=v.split(':')
            self.fx.append((self.index(t),ev))
        scenes.append(self)
    def index(self,s):return bisect.bisect_left(self.map,f(s))
    def cue(self,i):
        j=bisect.bisect_right([t[0] for t,p in self.cues],i)-1
        return (*self.cues[j],self.cues[j+1][0][0] if j+1<len(self.cues) else self.n)
Scene('open','10.26 13.59','''
10.26/11.22 Как работать|*с Claude,
12.00/12.68 чтобы тебя|!не забанили?
''','10.26:play 10.77:tap 11.27:ding 12.62:mute')
Scene('vpn','13.72 15.96','''
13.72/14.24 Ни один|~VPN
14.82/15.14 тебе|!не поможет.
''','13.72:low 14.27:click 15.14:stop')
Scene('vps','22.8 23.82;24.02 24.7;29.65 33.06','''
22.8 Тебе поможет
24.02 только
29.65/30.76 виртуальный|приватный сервер.
32.04 *VPS
''','22.80:lift 24.10:tick 29.69:hit 30.76:tap 32.08:shine')
Scene('what','33.18 34.47','''
33.18/33.78 Что же это|~такое?
''','33.18:reverse')
Scene('rack','90.03 92.31;92.44 95.92','''
90.03 Это обычный
91.06/91.53 мощный|*компьютер,
92.44/93.30 который был|разделён
94.06/94.60 на несколько|~виртуальных машин.
''','90.03:low 91.23:click 92.46:wind 93.57:split 94.53:tap')
Scene('berlin','53.8 57.42','''
53.8 Допустим,
54.63/55.38 ты арендовал|*VPS
56.22/56.78 где-то|~в Германии.
''','53.8:air 54.83:tick 55.43:play 56.44:glide')
Scene('agent','100.8 103.13;103.28 105.18;105.27 106.95','''
100.8/101.42 Ты на этом|виртуальном сервере
102.65/103.35 можешь|*развернуть
103.89/104.21 своего|~ИИ-агента.
105.27/106.29 В нашем случае|*это Claude.
''','100.80:air 101.43:keys 103.31:connect 104.23:tick 105.31:wind 106.31:ding')
Scene('local','107.22 109.63;109.87 111.08','''
107.22/107.97 И со своего|компьютера,
108.54 который находится
109.87/110.39 где-то|~в России,
''','107.22:air 108.53:tick 110.36:ping')
Scene('link','111.24 115.61','''
111.24 ты можешь
112.08/112.72 виртуально|*подключаться
113.43/113.86 к своей|виртуальной машине
114.74 ~в Германии
''','111.24:reverse 112.08:pulse 112.71:connect 114.74:ping')
Scene('use','115.77 116.9;117.25 118.52','''
115.77 и пользоваться
117.25/117.65 своим|*Claude.
''','115.77:air 117.49:ding')
Scene('ip','159.9 162.8;162.88 164.10;164.26 166.99','''
159.9 *Anthropic
160.38/160.79 не будет|видеть
161.15/162 твой IP-адрес|~из России.
162.88/163.32 Он будет|видеть лишь
164.26 *IP-адреса
165.47/165.98 твоих|виртуальных машин.
''','159.9:low 161.15:keys 162.03:tick 162.88:air 164.26:tap 165.47:connect')
Scene('help','232.57 236.70','''
232.57/233.53 Если тебе нужна|*помощь
234.06/234.47 в аренде|~VPS
235.28/235.93 и его|настройке,
''','232.57:lift 233.53:tick 234.49:pop 235.52:click')
Scene('cta','238.59 241.92;242.11 244.61','''
238.59/239.18 просто напиши|в комментариях
239.89 *«VPS».
240.24/240.94 Моя команда|с тобой свяжется,
242.11 и мы
242.96/243.47 всё тебе|*настроим.
''','238.59:air 239.16:keys 239.90:send 241.06:ding 242.19:tick 243.42:final')
by={s.id:s for s in scenes}
N=sum(s.n for s in scenes)
if __name__=='__main__':
    for s in scenes:
        print(s.id,s.n,'%.2f -> %.2f'%(s.start/F,(s.start+s.n)/F),'cuts',[round(k/30,2) for k,x,n in s.ranges])
        for a,p in s.cues:
            b=s.cue(a[0])[2]
            if b-a[-1]<10:print('brief',p)
    print(N)

