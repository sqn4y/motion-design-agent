from pathlib import Path
import math,bisect
root=Path(__file__).resolve().parent
movie=root.parent.parent/'Исходники'/'copy_8BA1B14C-714D-4F94-8562-57B7EE154841.mov'
out=root.parent.parent/'Готовые'
title='Телефон меня подслушивает'
F=30
def f(t):return int(round(float(t)*30))
def ts(k):
    m=round(k*1000/F)
    return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
scenes=[]
class Scene:
    def __init__(self,id,spans,captions,fx,tone):
        self.id=id
        self.tone=tone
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
# * orange, + italic, ^ black condensed, ~ blue. Source timecodes in seconds.
Scene('cold','31.13 33.43','''
31.13 «Да,
31.86/32.28 он меня|*ПОДСЛУШИВАЕТ».
''','31.13:shutter 31.86:click 32.28:hit','live')
Scene('live','2.3 9','''
2.3/2.63 Я|^ПРОГРАММИСТ,
3.31/4.07 и меня гораздо|*БОЛЬШЕ
4.58 пугает то,
5.52/5.79 что|^ТЕЛЕФОН
6.33/6.95 может знать|+обо мне
7.67/8.03 БЕЗ|*МИКРОФОНА.
''','2.3:swipe 2.64:keys 4.07:tick 5.57:wind 6.95:tap 7.72:stop','live')
Scene('friends','17.62 19.42;19.87 23.70','''
17.62/18.9 У тебя бывало|+такое?
19.87/20.43 Сидишь|^С ДРУГОМ,
21.17/21.88 обсуждаешь|покупку
22.48/22.96 нового|*ДИВАНА.
''','17.62:impact 18.9:pop 19.87:paper 20.43:paper 21.3:tick 22.14:spring 23.03:tap','cream')
Scene('feed','23.88 26.92','''
23.88/24.58 Открываешь|^ТЕЛЕФОН,
25.02 а там
25.54/26.17 *РЕКЛАМА|^ДИВАНОВ.
''','23.88:unlock 24.44:swipe 25.51:ding 26.18:click','blue')
Scene('search','27.12 29.63','''
27.12 Хотя
27.86/28.84 ты их даже|*НЕ ГУГЛИЛ.
''','27.12:wind 27.81:keys 28.84:scratch','cream')
Scene('suspect','29.83 33.29','''
29.83/30.47 И первая|+мысль
31.18 «Да,
31.86/32.28 он меня|*ПОДСЛУШИВАЕТ!»
''','29.83:low 30.48:pop 31.18:shutter 31.88:radio 32.29:hit','dark')
Scene('eye','34.78 39.62','''
34.78/35.22 И сейчас|расскажу,
36.16/37.03 почему|^РЕАЛЬНОСТЬ
37.68 может быть
38.36/38.79 даже|*СТРАШНЕЕ.
''','34.78:wind 36.22:tick 37.03:reverse 38.57:stop 38.79:impact','dark')
Scene('youtube','44.37 49.14','''
44.37 +Представь.
45.18 ^НЕДЕЛЮ НАЗАД
46.04 ты смотрел
47.02/47.50 обзор|^КВАРТИР
48.32/48.51 на|*YouTube.
''','44.37:page 45.18:turn 45.67:tick 46.04:tap 47.11:shutter 48.48:play','cream')
Scene('renovate','49.68 52.82','''
49.68 ~ВЧЕРА
50.45 интересовался
51.34/52.07 стоимостью|*РЕМОНТА.
''','49.68:page 50.37:keys 51.45:zip 52.08:cash','cream')
Scene('interiors','52.96 56.10','''
52.96/53.22 А|^СЕГОДНЯ
54.05 листал
54.48/55.08 фотографии|+интерьера.
''','52.96:shutter 54.10:paper 54.66:page 55.25:turn','blue')
Scene('three','56.40 57.15;57.87 60.82','''
56.40 Для тебя
57.87/58.20 это|*ТРИ
58.78 совершенно
59.29/60.04 случайных|^ДЕЙСТВИЯ.
''','56.40:swipe 58.04:tick 58.27:tick 58.5:tick 59.33:tap 60.01:pull','cream')
Scene('system','61.87 68.05','''
61.87/62.92 А для рекламного|^АЛГОРИТМА
63.80 признаки того,
64.97/65.46 что ты|собираешься
66.44/67.06 обустраивать|*КВАРТИРУ.
''','61.87:low 62.87:connect 63.81:scan 65.16:tick 66.31:pull 67.06:spring','dark')
Scene('google','68.63 72.04;72.24 75.23','''
68.63/69.03 ~Google|действительно
69.72 может использовать
70.57/71.10 историю|^ПРОСМОТРОВ,
72.24/72.84 поисковые|~ЗАПРОСЫ
73.8/74.57 и активность|^НА САЙТАХ
''','68.63:swipe 69.08:tap 70.53:play 72.24:keys 73.85:click 74.69:click','cream')
Scene('ads','75.23 75.58;75.73 77.72','''
75.23/76.71 для персонализации|*РЕКЛАМЫ.
''','75.73:zip 76.72:ding','dark')
Scene('yesterday','89.68 97.08','''
89.68/90.21 И вот что|+интересно.
91.24 Если бы тебе
92.08 показали
92.66/93.20 рекламу|*ДИВАНОВ
93.78 ^ВЧЕРА,
94.54 ты бы, возможно,
95.66/96.14 её даже|~НЕ ЗАМЕТИЛ.
''','89.68:reverse 90.29:click 91.25:page 92.15:swipe 92.68:tap 93.79:tick 94.69:swipe 95.95:paper','cream')
Scene('today','97.16 103.22','''
97.16/97.45 Но|^СЕГОДНЯ
98.07/99.02 ты обсуждал его|+с другом.
99.75/100.44 И теперь|это кажется
101.40/102.16 невероятным|*СОВПАДЕНИЕМ.
''','97.16:turn 98.11:pop 99.03:paper 99.77:reverse 100.56:tick 101.43:connect 102.15:impact','blue')
Scene('mic','103.42 109.74','''
103.42 Получается,
104.61 чтобы показать тебе
105.65/106.02 нужную|^РЕКЛАМУ,
106.79 телефону
107.4 даже не обязательно
108.39/108.73 тебя|*ПОДСЛУШАТЬ.
''','103.42:page 104.67:scan 105.91:ding 106.9:swipe 107.55:radio 108.53:stop 108.82:scratch','cream')
Scene('predict','113.91 121.26','''
113.91 ^АЛГОРИТМ
114.78/115.16 может|+догадаться,
115.94/116.74 что ты захочешь|*КУПИТЬ,
117.54 ещё до того,
118.68/119.15 как ты сам|об этом
120.02 *ЗАДУМАЕШЬСЯ.
''','113.91:connect 115.18:scan 116.67:cash 117.53:reverse 118.75:tick 119.25:tick 120.04:ding','dark')
Scene('question','128.03 133.66','''
128.03 А у тебя
128.53/129.26 после какого|^РАЗГОВОРА
129.88/130.44 появилась|+подозрительно
131.51/132.02 *ТОЧНАЯ|^РЕКЛАМА?
''','128.03:paper 128.58:pop 129.23:typing 130.46:wind 131.51:hit 132.03:final','cream')
by={s.id:s for s in scenes}
N=sum(s.n for s in scenes)
assert scenes[2].start==270 and all(s.tone!='live' for s in scenes[2:])
if __name__=='__main__':
    subs=[]
    for s in scenes:
        print(s.id,s.n,'%.2f -> %.2f'%(s.start/F,(s.start+s.n)/F),'cuts',[round(k/30,2) for k,x,n in s.ranges])
        for a,p in s.cues:
            b=s.cue(a[0])[2]
            if b-a[-1]<10:print('brief',p)
            txt=' '.join(k.lstrip('*^+~') for k in p)
            subs.append(f'{len(subs)+1}\n{ts(a[0]+s.start)} --> {ts(b+s.start)}\n{txt}')
    (root/'voice.srt').write_text('\n\n'.join(subs)+'\n',encoding='utf-8-sig')

