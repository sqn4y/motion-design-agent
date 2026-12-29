import sys,os,math,bisect,json
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
movie=base.parents[1]/'Исходники'/'IMG_8135.MOV'
dest=base.parents[1]/'Готовые'
title='Как думает ChatGPT'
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



# All timecodes below refer to the uncut source. Only 'intro' uses camera footage.
add('intro','0 5','''
0/1.12 lead Сейчас|я
1.42/1.72/2.06 five на|5|секунд
2.73/3.05 change тебя|превращу
3.94 brand в ChatGPT.
''','0:shutter 1.1:air 1.71:drop 2.75:tap 3.92:lift 4.12:ping',1)
add('look','14.60 15.36/15.64 17.24','''
14.60 look Смотри.
15.64/16.24/16.65 say Если я|скажу|тебе
''','14.60:swipe 15.64:click 16.23:keys',1.06)
add('winter','17.59 19.03/19.24 20.78/20.82 21.46','''
17.59/18.09/18.44 winter «Зимой|с неба|падает…»
19.24/19.72/20.02 quiz Какое|слово|ты представил?
20.82 maybe Скорее всего,
''','17.59:paper 18.1:tick 18.44:tick 19.24:air 19.69:click 20.31:tick 20.85:riser',1.)
add('snow','21.46 21.98/22.12 22.97','''
21.46 snow снег.
22.12 congrats Поздравляю!
''','21.46:chord 21.46:drop 22.16:pop',1.)
add('thought','23.36 27.22','''
23.36/23.85/24.16 did Ты только|что|сделал
24.71/25.22 same примерно|то же самое,
25.95/26.48 net что делает|нейросеть.
''','23.36:swipe 23.85:tap 24.7:click 25.22:pop 26.48:scan',1.058)
add('books','27.46 31.37','''
27.46/27.96 imagine А теперь|представь,
28.7/29.12 read что ты|прочитал
29.73/30.37/30.92 pages миллиарды|страниц|книг,
''','27.46:rip 27.97:pop 28.7:paper 29.15:paper 29.73:drop 30.39:three 30.94:tap')
add('sources','31.55 32.5/32.56 33.65/33.71 35.20','''
31.55 news статей,
32.56 chat диалогов
33.71/34.62 code и программного|кода.
''','31.55:paper 32.56:pop 32.95:tap 33.71:swipe 34.05:keys')
add('guess','35.69 38.61/39.14 40.55','''
35.69/36.41 each И каждый|раз
36.85/37.70 forced тебя заставляли|угадать
39.14/39.95 next продолжение|текста.
''','35.69:air 36.87:keys 37.72:pop 39.14:tap 39.63:tick 40.02:tick',1.055)
add('wrong','44.19 46.25/46.46 48.09','''
44.19 wrong Ошибся —
45.16/45.46 fix тебя|поправили.
46.46/46.85/47.16 again Потом|ещё|раз.
''','44.19:zap 44.37:stamp 45.18:swipe 45.52:chord 46.46:click 46.88:click 47.15:click',1.06)
add('count','48.17 49.58','''
48.17/48.37/48.92 trillion И так|триллионы|раз.
''','48.17:lift 48.33:three 48.94:drop',1)
add('training','54.16 57.59','''
54.16/54.95 train Примерно так|проходит
55.34/55.90 base базовое|обучение
56.37/56.99 model языковой|модели.
''','54.16:swipe 54.96:tick 55.33:tap 55.93:split 56.35:split 57:ping',1.04)
add('turn','57.86 60.36','''
57.86/58.57 turn Но дальше|происходит
59.06/59.53 hook самое|интересное.
''','57.86:low 58.55:click 59.09:tap 59.5:lift')
add('predict','60.75 62.11/62.23 63.18/63.32 64.93','''
60.75/61.15 precision Чтобы|точнее
62.23 predict предсказать
63.32/64.14 finish продолжение|текста,
''','60.75:paper 61.14:keys 62.23:click 63.32:pop 64.13:chord')
add('learn','64.93 67.59','''
64.93/65.76 learn нейросеть|учится
66.31 recognize распознавать
''','64.93:air 65.76:scan 66.31:tick 66.79:tick')
add('patterns','68.23 69.99/70.04 71.78/71.86 73.89','''
68.23/69.26 words закономерности|языка,
70.04/71.10 math математические|связи
71.86/72.26/72.73 logic и даже|принципы|программирования.
''','68.23:paper 69.25:tap 70.04:swipe 70.46:tick 70.82:tick 71.1:ping 71.86:swipe 72.62:keys')
add('request','81.94 85.43','''
81.94/82.53/82.98 ask И когда ты|просишь|ChatGPT
83.60/84.33 app написать тебе|приложение,
''','81.94:air 82.49:pop 82.94:chord 83.6:keys 84.28:keys 85.13:send',1.03)
add('build','85.59 87.80/87.87 89.56','''
85.59/86.56 makes он генерирует|код
86.92 slowly постепенно,
87.87/88.58 calc каждый раз|вычисляя,
''','85.59:swipe 85.73:keys 86.49:tap 86.92:keys 87.88:split 88.61:tap',1.05)
add('tokens','89.66 91.92','''
89.66/90.06 which какой|фрагмент
90.52/91.12 follows должен идти|следующим.
''','89.66:lift 90.03:click 90.53:click 90.83:click 91.11:ping',1.015)
add('sure','92.27 97.31','''
92.27/92.87 why Именно|поэтому
93.44/93.71 sometimes он|иногда
94.03/94.85 sure с абсолютной|уверенностью
95.55/96.05/96.53 error выдаёт|полную|чушь.
''','92.27:air 93.4:tap 94.04:scan 94.84:ping 95.55:keys 96.05:stamp 96.55:zap',1.04)
add('truth','99.23 101.21/101.29 102.24','''
99.23/99.56/100.67 seems Ведь|правдоподобный|ответ
101.29/101.96 right и правильный|ответ —
''','99.23:rip 99.61:tap 100.63:click 101.29:swipe 101.93:chord',1.)
add('end','102.24 105.65','''
102.24/102.62 two это|две
103.22/103.83/104.42 different совершенно|разные|вещи.
''','102.24:lift 102.61:drop 103.22:click 103.83:swipe 104.42:finish',1.)
sec={s.id:s for s in sections}
N=sum(s.n for s in sections)
assert sections[0].n==150 and all(k.start>=150 for k in sections[1:])
def subtitles():
    items=[]
    for s in sections:
        for i,(times,style,parts) in enumerate(s.c):
            a=s.start+times[0]
            b=s.start+s.cue(times[0])[-1]
            phrase=' '.join(parts)
            if style in ('five','brand','snow','predict','slowly','trillion','code','app','sometimes','right','different','base','follows','hook','model','fix','calc','congrats','chat','next') and items and len(items[-1][2])+len(phrase)<60 and '\n' not in items[-1][2]:
                a,_,prev=items.pop()
                phrase=prev+(' ' if len(prev)+len(phrase)<33 else '\n')+phrase
            items.append((a,b,phrase))
    return '\n\n'.join(f'{n+1}\n{smpte(a)} --> {smpte(b)}\n{p}' for n,(a,b,p) in enumerate(items))+'\n'
if __name__=='__main__':
    for s in sections:
        print(s.id,s.n,'%.2f -> %.2f'%(s.start/30,(s.start+s.n)/30),[(list(round(t/30,2) for t in tt),sty) for tt,sty,_ in s.c])
    print(N,N/30)
    (base/'voice.srt').write_text(subtitles(),encoding='utf-8-sig')
