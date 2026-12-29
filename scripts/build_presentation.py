import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tmp/pdf-deps'))
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

OUT=ROOT/'output/pdf'
OUT.mkdir(parents=True,exist_ok=True)
(ROOT/'tmp/pdfs').mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
W,H=960,540
INK='#172322'; PAPER='#F3F4EF'; MUTED='#596964'; MINT='#B9F2D2'; LINE='#CCD5CE'
c=canvas.Canvas(str(OUT/'Motion_Design_ИИ_агент_ЧГУ.pdf'),pagesize=(W,H))
c.setTitle('Motion Design — ИИ-агент для студенческих медиа ЧГУ')
c.setAuthor('Motion Design')
dark=False
def box(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def text(s,x,y,size=18,color=None,bold=False,width=850):
 color=color or ('#F3F4EF' if dark else INK)
 st=ParagraphStyle('p',fontName='ArialBold' if bold else 'Arial',fontSize=size,leading=size*1.25,textColor=HexColor(color))
 p=Paragraph(s,st);pw,ph=p.wrap(width,1000)
 assert y+ph<515,(s,y,ph)
 p.drawOn(c,x,H-y-ph)
 return ph
def line(x,y,w,color=LINE):box(x,y,w,0.8,color)
def start(n,title=None,sub=None,is_dark=False,source=None):
 global dark
 dark=is_dark;box(0,0,W,H,INK if dark else PAPER)
 text('MOTION DESIGN',48,28,10,MINT if dark else MUTED,bold=True)
 text(f'{n:02d} / 10',858,28,10,MINT if dark else MUTED,width=65)
 if title:text(title,48,75,32,bold=True)
 if sub:text(sub,48,125,16,'#BCD0C6' if dark else MUTED,width=855)
 if source:text(source,48,496,9,'#BCD0C6' if dark else MUTED,width=850)
def end():c.showPage()
def col(x,num,title,body,y=215,w=250):
 text(num,x,y,38,'#76A68B' if dark else '#4B8066')
 text(title,x,y+65,21,bold=True,width=w)
 text(body,x,y+104,17,'#BCD0C6' if dark else MUTED,width=w)

start(1,is_dark=True)
text('Motion<br/>Design',48,105,66,bold=True,width=790)
box(48,294,74,5,MINT)
text('ИИ-агент для студенческих медиа',48,324,27,width=860)
text('Чеченский государственный университет<br/>имени Ахмата Абдулхамидовича Кадырова',48,382,18,'#BCD0C6',width=820)
text('mooshen  /  Авторский проект автоматизации видеомонтажа',48,477,12,MINT)
end()

start(2,'Кому помогает агент','Основная аудитория: студенты ЧГУ, которые создают университетский медиаконтент')
col(48,'01','Авторам сюжетов','Подготовка интервью, репортажей и коротких сюжетов о жизни университета.')
col(348,'02','Командам соцсетей','Адаптация отснятого материала под вертикальные ролики и единое оформление.')
col(648,'03','Редакторам медиа','Проверка фактов и финального монтажа перед публикацией.')
end()

start(3,'Цель и задачи проекта','Сократить ручную работу между съёмкой события и подготовкой ролика к публикации')
text('Подготовка видео<br/>для студенческих<br/>медиа ЧГУ',48,219,31,bold=True,width=400)
items=[('Найти факты','Подобрать информацию об университете с указанием источников.'),('Подготовить монтаж','Составить последовательность сцен по теме и длительности.'),('Оформить видео','Добавить субтитры, титры и анимационную графику.'),('Передать на проверку','Сохранить ролик и материалы для редактора.')]
for i,(a,b) in enumerate(items):
 y=198+i*69;line(470,y,440);text(a,470,y+10,18,bold=True,width=440);text(b,470,y+35,14,MUTED,width=440)
end()

start(4,'Как работает код mooshen','Пример реального монтажного процесса в папке work/clip8135',True)
for x,a,b,code in [(48,'План сцен','Интервалы исходника<br/>и тексты субтитров','edit.py'),(270,'Оформление','Графика, титры<br/>и обработка кадров','studio.py / rush.py'),(492,'Звуковая дорожка','Обработка речи<br/>и сведение звука','voice.py / mix.py'),(714,'Готовый ролик','Рендер сцен,<br/>экспорт MP4 и SRT','render.py')]:
 box(x,205,194,5,MINT);text(a,x,230,20,bold=True,width=194);text(b,x,273,16,'#BCD0C6',width=194);text(code,x,340,14,MINT,width=194)
text('Автоматизация выполняет подготовленный монтажный сценарий.',48,411,23,width=850)
text('ИИ-координатор для создания и запуска таких сценариев станет следующим уровнем системы.',48,463,12,'#BCD0C6')
end()

start(5,'Какие инструменты использует проект','Основной монтаж реализован в Python, дополнительные среды заданы в конфигурации')
rows=[('FFmpeg и FFprobe','Декодирование, экспорт и проверка параметров видео'),('Python, NumPy, OpenCV','Таймлайн, обработка кадров и сборка сцен'),('Skia и ModernGL','Графика, анимационные композиции и GPU-рендер'),('Remotion, React, Hyperframes','Дополнительные инструменты в package.json'),('Whisper и PyTorch','Зависимости для распознавания речи в списке среды')]
for i,(a,b) in enumerate(rows):
 y=194+i*53;line(48,y,864);text(a,48,y+13,18,bold=True,width=330);text(b,400,y+13,16,MUTED,width=510)
text('Основание: package.json, montage.ps1, requirements-montage.txt, work/, .tools/check/.',48,493,9,MUTED)
end()

start(6,'Настройка и запуск mooshen','Монтаж запускается после установки зависимостей и подготовки ресурсов выбранной сцены')
steps=[('Зависимости','Создать Python-окружение, установить requirements-render.txt и выполнить npm ci.'),('Пути к инструментам','montage.ps1 задаёт PATH и пути FFmpeg / FFprobe, remotion.config.ts указывает Chrome.'),('Исходные материалы','Подготовить видео, шрифты и графику. Проверить пути и таймлайн в edit.py.'),('Команды рендера','Для clip8135: render.py cast, затем anim. После подготовки mix.wav выполнить mux.')]
for i,(a,b) in enumerate(steps):
 y=187+i*73;text(f'0{i+1}',48,y,28,'#4B8066');text(a,110,y+1,19,bold=True,width=770);text(b,110,y+31,16,MUTED,width=770)
end()

start(7,'Результаты из проекта mooshen','Два готовых ролика из локальной папки «Готовые», обложки созданы в этом же проекте')
c.drawImage(str(ROOT/'docs/assets/chatgpt-cover.jpg'),48,H-178-284,width=160,height=284,preserveAspectRatio=True,mask='auto')
c.drawImage(str(ROOT/'docs/assets/claude-cover.jpg'),492,H-178-284,width=160,height=284,preserveAspectRatio=True,mask='auto')
text('Как думает<br/>ChatGPT',228,195,23,bold=True,width=235)
text('69,13 секунды<br/>1080 × 1920, 30 кадр/с',228,271,17,MUTED,width=235)
text('Исходный код<br/>work/clip8135/',228,351,17,MUTED,width=235)
text('Claude и VPS',672,195,23,bold=True,width=240)
text('Студийный монтаж',672,232,16,MUTED,width=240)
text('51,27 секунды<br/>1080 × 1920, 30 кадр/с',672,271,17,MUTED,width=240)
text('Исходный код<br/>work/reel4/',672,351,17,MUTED,width=240)
text('Параметры проверены через FFprobe. Эти примеры демонстрируют монтаж, а не проведённый пилот в ЧГУ.',48,493,9,MUTED)
end()

start(8,'Поиск информации об университете','Модуль развития: ответы по официальным источникам с проверяемыми ссылками')
text('Вопрос студента',48,204,16,MUTED)
text('«Где найти сведения<br/>о подразделении ЧГУ<br/>для моего сюжета?»',48,244,28,bold=True,width=398)
for i,(a,b) in enumerate([('Источники','Официальный сайт chesu.ru и раздел сведений об образовательной организации.'),('Подготовка ответа','Поиск релевантных страниц, краткое изложение и ссылки на подтверждения.'),('Проверка актуальности','Дата обращения и проверка редактором. При нехватке данных агент просит уточнение.')]):
 y=195+i*88;text(a,500,y,19,bold=True,width=410);text(b,500,y+30,16,MUTED,width=410)
text('Официальные источники: chesu.ru и chesu.ru/sveden/. Интеграция поиска пока не подтверждена кодом проекта.',48,493,9,MUTED)
c.linkURL('https://chesu.ru/',(48,30,340,48),relative=0)
end()

start(9,'Готовность проекта и развитие агента','В GitHub опубликован код именно проекта mooshen')
text('Основа прототипа',48,201,24,bold=True,width=405)
text('43 Python-файла монтажа в work/, конфигурация и инструкции.<br/><br/>Таймлайны, субтитры, графика и обработка звука.<br/><br/>В локальной папке «Готовые» есть 5 экспортированных роликов.',48,249,19,MUTED,width=405)
text('Следующий этап',516,201,24,bold=True,width=396)
text('Единый ИИ-координатор с интерфейсом для студента.<br/><br/>Поиск по официальным материалам ЧГУ.<br/><br/>Автоматический запуск задач и испытания в студенческой редакции.',516,249,19,MUTED,width=396)
text('Для повторного рендера нужны исходные медиа и ресурсы сцены. Подробности настройки находятся в README.',48,493,9,MUTED)
end()

start(10,'Пилот в студенческой медиакоманде','Следующий шаг: проверить полный цикл на реальном университетском сюжете',True)
text('Один репортаж.<br/>Полный цикл работы.',48,210,35,bold=True,width=405)
text('Исходные кадры события, подтверждённая справка о нём и короткий ролик для соцсетей.',48,328,18,'#BCD0C6',width=397)
text('Что измеряем',528,207,23,bold=True,width=380)
for i,s in enumerate(['Время подготовки против ручного монтажа','Количество исправлений редактора','Точность субтитров и фактов','Соответствие формату публикации']):
 y=257+i*45;line(528,y,384,'#40564C');text(s,528,y+12,16,'#BCD0C6',width=380)
text('Исходный код: github.com/sqn4y/motion-design-agent',48,470,15,MINT,width=860)
c.linkURL('https://github.com/sqn4y/motion-design-agent',(48,44,700,74),relative=0)
end()
c.save()

import pypdfium2 as pdfium
from PIL import Image,ImageOps,ImageDraw
doc=pdfium.PdfDocument(str(OUT/'Motion_Design_ИИ_агент_ЧГУ.pdf'))
assert len(doc)==10
thumbs=[]
for i,p in enumerate(doc):
 im=p.render(scale=1.4).to_pil();im.save(ROOT/f'tmp/pdfs/slide-{i+1:02}.png')
 im.thumbnail((480,270));thumbs.append(im)
sheet=Image.new('RGB',(960,1350),'#ffffff')
for i,im in enumerate(thumbs):sheet.paste(im,((i%2)*480,(i//2)*270))
sheet.save(ROOT/'tmp/pdfs/contact.png')
from pypdf import PdfReader
r=PdfReader(OUT/'Motion_Design_ИИ_агент_ЧГУ.pdf')
assert len(r.pages)==10
for i,p in enumerate(r.pages):
 t=p.extract_text();assert len(t)>100,(i,t)
print('Created and rendered 10 pages:',OUT/'Motion_Design_ИИ_агент_ЧГУ.pdf')
