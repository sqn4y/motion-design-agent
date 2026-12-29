from pathlib import Path
import math
F=30
root=Path(__file__).resolve().parent
src=next((root.parent/'Исходники').glob('copy_6815294E*.MOV'))
out=root.parent/'Готовые'
out.mkdir(exist_ok=True)
def fr(t): return round(t*F)
# Scenes contain source intervals, initial and final crop, motion and optional cutaways.
class Scene:
    def __init__(self,id,edl,sub,fx='',art=''):
        self.id=id
        self.shots=[]
        self.src=[]
        for line in edl.split(';'):
            a,b,z1,z2,m=line.split()
            a,b=fr(float(a)),fr(float(b))
            self.shots.append((len(self.src),len(self.src)+b-a,float(z1),float(z2),m))
            self.src.extend(range(a,b))
        self.n=len(self.src)
        self.sub=[]
        for line in sub.strip().splitlines():
            time,phrase=line.strip().split(' ',1)
            parts=phrase.split('|')
            times=list(map(float,time.split('/')))
            assert len(times)==len(parts),line
            self.sub.append(([(self.at(t),p) for t,p in zip(times,parts)],self.n))
        for i in range(len(self.sub)-1):
            self.sub[i]=(self.sub[i][0],self.sub[i+1][0][0][0])
        self.fx=[]
        for pair in fx.split():
            t,ev=pair.split(':')
            self.fx.append((self.at(float(t)),ev))
        self.art=[]
        for item in art.split(';'):
            if not item: continue
            t,u,name=item.split()
            self.art.append((self.at(float(t)),self.at(float(u)),name))
    def at(self,t):
        import bisect
        return bisect.bisect_left(self.src,fr(t))
sc={}
def add(id,*args):
    sc[id]=Scene(id,*args)
# * mint, ! coral, ^ bold white, + italic mint. Break cues timed to individual words.
add('intro','0.2 1.53 1.31 1.14 hit;1.66 3.64 1.14 1.29 push;3.86 4.93 1.025 1.06 slow;5.23 6.99 1.18 1.32 hit',
'''
0.2/0.8 Я начал|*ЗАМЕЧАТЬ
1.66 что есть одна
2.52/2.95 ^БОЛЬШАЯ|!ПРОБЛЕМА
3.86 в образовании
5.23/5.68 это домашнее|*ЗАДАНИЕ
''','0.2:snap 0.8:tick 2.95:low 3.86:air 5.23:hit 6.25:pen','5.24 7 notebook')
add('after','7.74 8.98 1.03 1.1 slow;9.23 10.26 1.18 1.23 slow',
'''
7.74 После появления
9.23 +нейросетей
''','7.74:air 9.23:shine')
add('hook','10.53 11.87 1.33 1.16 hit;11.87 13.73 1.04 1.18 push',
'''
10.53 ^ВСЕ ДЕТИ
11.46 *РЕШАЮТ
11.87/12.28 домашнее|^ЗАДАНИЕ
12.7/12.89 через|*НЕЙРОСЕТИ
''','10.53:snap 11.46:tick 11.84:click 12.89:shine','12.72 13.74 orbit')
add('purpose','14.4 15.76 1.24 1.19 slow;15.76 17.1 1.04 1.12 slow;17.1 19.48 1.15 1.23 slow',
'''
14.4/14.89 Суть домашнего|^ЗАДАНИЯ
15.76/16.49 *это закрепление|материала
17.1 который был
17.65 вам выдан
18.22/18.67 в вузах|+или в школе
''','14.4:air 15.76:page 16.49:pen 18.22:click','15.76 17.66 notebook;18.22 19.5 hall')
add('practice','19.83 21.5 1.045 1.13 slow;21.5 22.93 1.15 1.2 slow;23.07 23.65 1.2 1.21 slow;23.78 25.9 1.29 1.36 push',
'''
19.83 Но наши дети,
20.74 к сожалению,
21.5/22.03 пользуются|*НЕЙРОСЕТЯМИ
23.07 и не имеют
24.29/24.7 !НИКАКОЙ|^ПРАКТИКИ
25.24 в итоге
''','19.83:air 21.5:typing 22.33:tap 23.78:fall 24.7:low','21.5 24.29 ask')
add('lesson','26.47 29.39 1.035 1.21 push;30.17 33.25 1.18 1.23 slow;33.25 35.46 1.38 1.27 hit',
'''
26.47 Когда ребёнок
27.23/27.75 приходит|*НА МОЙ УРОК
28.32 или на мою пару
30.17/30.8 с решённым|^ДОМАШНИМ ЗАДАНИЕМ
31.95 и я прошу его
32.72 +разобрать,
33.25/33.41 он|!НЕ ПОНИМАЕТ,
34.09 что здесь даже
34.69 ^ПРОИСХОДИТ
''','26.47:air 27.75:tick 30.17:typing 31.32:ok 32.65:tap 33.25:stop 34.69:low','30.17 33.25 code;33.25 35.5 rec')
add('coding','35.98 36.93 1.02 1.06 slow;37.86 40.2 1.16 1.26 push',
'''
35.98 Это особенно
37.86 касается именно
38.92/39.18 сферы|*ПРОГРАММИРОВАНИЯ
''','35.98:air 38.92:keys','38.92 40.25 keyboard')
add('students','40.7 42.88 1.05 1.11 slow;43.96 46.14 1.23 1.17 slow',
'''
40.7/41.02 Мои|*СТУДЕНТЫ,
41.55 которых я обучаю,
43.96 к сожалению,
44.8/45.26 используют|+нейросети
''','40.7:page 43.96:air 45.26:tick','40.7 42.9 student')
add('maybe','47.22 49.25 1.03 1.17 slow;49.25 50.97 1.22 1.26 slow;51.85 53.38 1.07 1.14 slow;53.38 55.09 1.24 1.17 slow',
'''
47.22 Возможно,
48.16/48.51 это|*НЕПЛОХО,
49.25 если нейросеть
50.03 тебе объяснит
51.85/52.59 тему, которую|^ТЫ НЕ ПОНЯЛ,
53.38 или я не смог
54.25 тебе объяснить
''','47.22:reverse 48.51:ok 50.03:tick 51.85:page 53.38:air','51.85 53.38 student')
add('give','55.41 56.4 1.03 1.17 push;57.26 58.98 1.22 1.3 slow;58.98 60.76 1.12 1.24 push;61.99 63.67 1.38 1.27 hit',
'''
55.41/55.68 Но|!ПОЛНОСТЬЮ
57.26/57.88 отдавать|своё задание
58.5 *НЕЙРОСЕТИ
59.01/60.02 и не понять|!СУТИ
61.99 Это очень
62.58/63.12 !УЖАСНО|и плохо
''','55.41:low 57.26:click 57.91:click 58.5:tap 59.01:air 60.04:fall 61.99:stop','57.26 58.99 copy')
add('where','63.71 65.58 1.05 1.09 slow',
'''
63.71/64.16 Куда мы|!КАТИМСЯ?
64.77 Я не знаю
''','63.71:snap','63.71 65.6 rec')
add('time','66.79 69.48 1.06 1.18 slow;70.16 71.2 1.23 1.27 slow;71.67 72.85 1.14 1.19 slow;79.77 80.4 1.03 1.08 slow;81.8 84.49 1.19 1.3 slow',
'''
66.79 Я думаю, что
67.96/68.76 через несколько|*МЕСЯЦЕВ
70.16 или же даже
71.67/72.09 через|*ГОД
79.77 у нас
81.8/82.37 появится|+новый метод
83.09/83.68 закрепления|^МАТЕРИАЛА
''','66.79:air 67.96:wind 68.76:tick 70.16:tick 71.67:tick 72.09:low 79.77:reverse 82.37:shine','67.96 72.9 clock')
add('sense','84.57 87.85 1.035 1.16 push;88.17 89.31 1.33 1.36 slow',
'''
84.57 То есть уже
85.46/85.88 домашние|^ЗАДАНИЯ,
86.4 к сожалению,
87.04/88.17 утратили|!СВОЙ СМЫСЛ
''','84.57:air 87.04:fall 88.17:pen','88.17 89.31 slash')
add('decline','90.79 94.23 1.02 1.17 slow',
'''
90.79 Идёт
91.42/92.24 полнейшая|!ДЕГРАДАЦИЯ
93.14 наших детей
''','90.79:low 91.42:wind 92.24:stop','91.42 94.23 down')
add('college','94.62 95.7 1.28 1.21 slow;96.13 98.29 1.04 1.09 slow;98.29 100.4 1.12 1.18 slow;100.4 103.38 1.24 1.35 push',
'''
94.62 Поверьте мне,
96.13 +из года в год
97.19 в наших вузах,
98.29 к сожалению,
99.23 к нам приходят дети,
100.4 которые вообще
101.34/102.54 не интересуются|!УЧЁБОЙ
''','94.62:air 96.13:page 98.29:air 100.4:tick 102.54:low','96.13 98.29 hall')
add('use','118.23 120.5 1.025 1.14 push;120.61 122.45 1.25 1.19 slow;122.65 123.84 1.08 1.12 slow;123.84 126.87 1.04 1.21 push',
'''
118.23 *НЕЙРОСЕТИ
118.93 нужно использовать
120.07 ^ТАК,
120.61 чтобы они тебе
121.54 +объясняли
122.65/123.28 ^СЛОЖНЫЕ|*ТЕМЫ
123.84 или даже
124.37 обучали тебя
125.52/126.07 каким-то|*НАВЫКАМ
''','118.23:reverse 120.07:tick 120.61:typing 121.54:tap 122.65:ok 123.84:air 126.07:shine','120.61 123.84 explain')
add('auto','127.01 128.14 1.09 1.17 slow;128.27 131.88 1.18 1.23 slow;132.04 134.83 1.05 1.1 slow;135.83 136.6 1.15 1.16 slow;136.9 138.07 1.2 1.23 slow;138.3 140.4 1.31 1.21 slow',
'''
127.01 Но полностью
128.27 !АВТОМАТИЗИРОВАТЬ
129.55 свои домашние
130.61 ^ЗАДАНИЯ
131.24 и свой
132.04 процесс
133.02 закрепления
133.67/135.83 практических|*НАВЫКОВ
136.9 в образовании
138.3 Это очень
139.1/139.56 !УЖАСНО|сказывается
''','127.01:low 128.27:keys 130.61:click 132.04:air 133.67:page 136.9:air 138.3:stop','128.27 131.24 keyboard;133.67 136.9 notebook')
add('regret','140.79 143.73 1.02 1.135 slow;143.85 144.63 1.18 1.21 slow;145.53 147.14 1.23 1.31 slow',
'''
140.79 К сожалению,
141.47/142.27 идёт полнейшая|!ДЕГРАДАЦИЯ
143.19 и мне
143.85 ^ЖАЛЬ
145.53/146.15 подрастающее|поколение
''','140.79:air 142.27:low 143.85:wind','143.85 147.14 student')
add('end','112.57 113.55 1.04 1.13 slow;113.64 114.68 1.24 1.17 slow;115.39 116.53 1.035 1.08 slow;116.53 118.32 1.18 1.31 push',
'''
112.57 *РАЗВИВАЙТЕСЬ.
113.64 ^УЧИТЕСЬ.
115.39 Не используйте
116.46 нейросети
117.06 !ВО ВРЕД СЕБЕ.
''','112.57:ok 113.64:tap 115.39:air 117.06:final','117.06 118.32 end')
versions={
'short':'hook lesson coding purpose practice maybe give use end'.split(),
'long':'intro after hook purpose practice lesson coding students maybe give where time sense decline college use auto regret end'.split()
}
def spans(ver):
    n=0
    for id in versions[ver]:
        yield n,sc[id]
        n+=sc[id].n
def length(ver):return sum(sc[id].n for id in versions[ver])
def stamp(f):
    m=round(f*1000/F)
    return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
titles={'short':'Нейросети и домашка','long':'Нейросети и домашка — полная версия'}
if __name__=='__main__':
    for ver in versions:
        print(ver,length(ver)/F)
        srt=[]
        for n,s in spans(ver):
            print(s.id,round(n/F,2),round(s.n/F,2))
            for parts,b in s.sub:
                a=parts[0][0]
                if (b-a)<12: print('short cue',parts,b-a)
                txt=' '.join(k.lstrip('*!+^') for i,k in parts)
                srt.append(f'{len(srt)+1}\n{stamp(n+a)} --> {stamp(n+b)}\n{txt}')
        (root/(ver+'.srt')).write_text('\n\n'.join(srt)+'\n',encoding='utf-8-sig')

