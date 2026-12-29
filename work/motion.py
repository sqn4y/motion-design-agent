from typefx import *
from PIL import ImageOps
def star(draw,x,y,r,color):
    points=[]
    for j in range(80):
        q=j*pi/40
        points.append((x+r*cos(q)**3,y+r*sin(q)**3))
    draw.polygon(points,color)
def tick(draw,x,y,r,color,w):
    draw.line([(x-r,y),(x-r*.24,y+.7*r),(x+r,y-.65*r)],color,width=w,joint='curve')
def dots(im,x,y):
    d=ImageDraw.Draw(im)
    for i,c in enumerate([coral,'#ffcd68',mint]):
        u=x+i*34
        d.ellipse((u-9,y-9,u+9,y+9),c)
@lru_cache(maxsize=6)
def photo(name):
    k=['student','notebook','hall','keyboard'].index(name)
    src=Image.open(root/'photos.png').convert('RGB')
    w,h=src.width//2,src.height//2
    x,y=k%2*w,k//2*h
    src=src.crop((x+4,y+4,x+w-4,y+h-4))
    src=ImageOps.fit(src,(W,H),Image.Resampling.LANCZOS,centering=(.5 if k!=1 else .58,.5))
    # Film still, keep a fixed editorial crop under the animated type
    mm=.92-.49*np.exp(-((np.arange(H,dtype='f')[:,None]-1130)/265)**2)
    a=np.asarray(src)
    a=cv2.multiply(a,rgb_mask(mm*np.ones((1,W))),scale=1/255)
    a[::5]=cv2.convertScaleAbs(a[::5],alpha=.93)
    return Image.fromarray(a)
@lru_cache(maxsize=5)
def field(name):
    a=radial(W,H,560,780,635,638)
    b=radial(W,H,90,480,640,520)
    c=radial(W,H,1060,1255,700,822)
    l,r={'down':((109,13,34),(68,18,4)),'clock':((27,54,132),(4,84,108)),
         'explain':((12,73,81),(42,39,113)), 'copy':((73,28,139),(43,40,130))}.get(name,((29,53,152),(39,25,113)))
    bg=np.array([5,7,17],'f')+(a[...,None]*np.array([17,26,40],'f'))+b[...,None]*np.array(l,'f')+c[...,None]*np.array(r,'f')
    m=np.random.default_rng(9456).normal(0,2.4,(H,W)).astype('f')
    bg+=m[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(bg,0,255)))
    d=ImageDraw.Draw(im,'RGBA')
    for x in range(-20,W,68):
        d.line((x,0,x,H),(176,209,255,15),1)
    for y in range(-12,H,68):
        d.line((0,y,W,y),(176,209,255,15),1)
    for x in range(48,W,204):
        for y in range(56,H,204):
            d.line((x-5,y,x+5,y),(200,210,255,50),2)
            d.line((x,y-5,x,y+5),(200,210,255,50),2)
    return im
def backdrop(name,t):
    im=field(name).copy()
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(58):
        x=(i*673+sin(i*17+t)*15)%W
        y=(i*293-t*(18+(i*53)%65))%H
        r=1+(i%3)
        d.ellipse((x-r,y-r,x+r,y+r),(201,231,255,int(66+53*sin(3*t+i))))
    return im
@lru_cache(maxsize=1)
def cur():
    im=blank(115,130)
    pts=[(11,10),(102,71),(65,76),(84,111),(63,122),(44,84),(14,109)]
    ImageDraw.Draw(im).polygon(pts,white,'#070d1d',width=5)
    return im
def pointer(im,x,y,q):
    place(im,cur(),x+36,y+47,scale=.84-.16*max(0,1-abs(q)*7),angle=9)
def code(im,t):
    win=blank(920,625)
    d=ImageDraw.Draw(win)
    rounded(win,(2,2,917,619),39,'#0d1122','#59638a',3)
    d.line((2,96,914,96),'#313851',3)
    dots(win,59,50)
    label(win,'homework.py',465,54,36,'#d7e3ff',650,'consola')
    for j in range(3):label(win,str(j+1),65,174+86*j,44,'#586695',500,'consola')
    if t>2.05:
        rounded(win,(339,220,423,301),11,'#194351',mint,2)
    lines=[[('numbers ',white),('= ',coral),('[3, 5, 7]','#fdca78')],[('answer ',white),('= ',coral),('sum',mint),('(numbers)',white)],[('print',mint),('(answer)',white)]]
    xend=120;yend=174
    remaining=round(clamp(t/.99)*sum(len(txt) for line in lines for txt,_ in line))
    for j,line in enumerate(lines):
        x=118
        for txt,c in line:
            if remaining<=0:break
            w=txt[:remaining]
            remaining-=len(w)
            d.text((x,174+j*86),w,font=font(46,600,'consola'),anchor='lm',fill=c)
            x+=font(46,600,'consola').getlength(w)
            xend=x;yend=174+j*86
    if t<1.08:d.rectangle((xend+3,yend-25,xend+6,yend+22),mint)
    d.line((3,422,912,422),'#29324e',3)
    label(win,'ВЫВОД',122,487,25,'#98a7cb',700,spacing=2)
    if t>1.10:
        label(win,'15',91,552,65,mint,820)
        w=pop((t-1.10)/.24)
        if w>0:
            d.ellipse((810-39*w,518-39*w,810+39*w,518+39*w),mint)
            tick(d,810,518,19*w,'#08132c',8)
    q=ease(t/.3)
    place(im,win,cx,805+156*(1-q),.924+.063*q+.023*t,angle=-2+1.55*t)
    if t>=1.55:
        p=ease((t-1.55)/.49)
        pointer(im,890-428*p,1150-379*p,t-2.06)
    if t>2.15:
        bubble=blank(412,112)
        rounded(bubble,(2,2,410,110),54,white)
        label(bubble,'Почему 15?',205,55,50,'#121630',810,spacing=-2)
        place(im,bubble,624,426,.99*pop((t-2.15)/.23),angle=4)
@lru_cache(maxsize=10)
def bubble(text,color,ink,w,pt):
    im=blank(w,151)
    rounded(im,(1,1,w-2,149),55,color)
    label(im,text,w/2,75,pt,ink,740,spacing=-2,maxw=w-65)
    return im
def ask(im,t,good):
    d=ImageDraw.Draw(im)
    if not good:
        v=Image.new('RGBA',(W,H),(6,9,27,int(88+28*ease(t/.45))))
        im.paste(v,(0,0),v)
    # Live question, then a different response to the same arithmetic exercise
    q='Объясни по шагам' if good else 'Реши за меня'
    base=612 if good else 690
    card=blank(916,160)
    rounded(card,(2,2,913,156),72,'#f6f7ff','#b9cff8',3)
    x=55
    txt=q[:int(clamp((t+.035)/.77)*len(q))]
    cd=ImageDraw.Draw(card)
    cd.text((x,75),txt,anchor='lm',font=font(53,710),fill='#13172e')
    if t<.83:
        u=x+font(53,710).getlength(txt)
        cd.rectangle((u,48,u+4,111),'#4252fe')
    cd.ellipse((778,24,890,136),'#455bff' if t<.89 else '#11363a')
    cd.line((834,106,834,55),white,9)
    cd.line([(810,79),(834,55),(858,79)],white,9,joint='curve')
    place(im,card,cx,base+84*(1-ease(t/.21)),.965+.035*ease(t/.2),angle=0)
    if .45<t<1.25:
        x=889-59*ease((t-.45)/.42)
        y=base+236-220*ease((t-.45)/.44)+195*ease((t-.98)/.33)
        pointer(im,x,y,t-.89)
    if t>.93:
        p=pop((t-.93)/.22)
        xx,yy=160,base+202
        d.ellipse((xx-56*p,yy-56*p,xx+56*p,yy+56*p),mint)
        star(d,xx,yy,37*p,'#08263a')
        if not good:
            place(im,bubble('Ответ: 15',white,'#101831',405,65),452,yy,p)
            if t>1.48:
                p=pop((t-1.48)/.25)
                tag=blank(211,147)
                s=ImageDraw.Draw(tag)
                s.ellipse((28,2,168,142),coral)
                s.line((70,43,125,101),'#1c1020',15)
                s.line((125,43,70,101),'#1c1020',15)
                place(im,tag,760,yy+36,p,angle=-13)
        else:
            for j,(at,txt,col,ink) in enumerate([(1.09,'3 + 5 = 8',white,'#121a33'),(1.86,'8 + 7 = 15',mint,'#0c2032')]):
                if t>at:
                    place(im,bubble(txt,col,ink,443,65),479,yy+174*j,pop((t-at)/.24))
            if t>2.12:
                p=pop((t-2.12)/.28)
                tick(d,810,yy+176,39*p,mint,17)
def copykeys(im,t):
    for j,txt in enumerate(['Ctrl','C' if t<.64 else 'V']):
        w=310 if not j else 215
        cap=blank(w,245)
        d=ImageDraw.Draw(cap)
        shift=round(24*max(0,1-abs(t-(.67 if j else .1))*7))
        rounded(cap,(2,38,w-3,238),42,'#7986a6','#eef8ff',2)
        rounded(cap,(3,6+shift,w-4,188+shift),40,'#e7eaf6' if j==0 else mint,'#ffffff',3)
        label(cap,txt,w/2,96+shift,89,'#121633',845,spacing=-3)
        place(im,cap,339 if j==0 else 785,804+14*sin(3*t+j),.99*pop((t+.06-.044*j)/.28),angle=7 if not j else -6)
    label(im,'+',584,789,80)
    word='Копировать' if t<.64 else 'Вставить'
    place(im,bubble(word,'#3748d5',white,492,55),540,1033,.83*pop(((t if t<.64 else t-.64)+.08)/.25))
    pointer(im,1070-270*ease((t+.04)/.57),1210-338*ease((t+.04)/.56),t-.67)
def graph(im,t):
    d=ImageDraw.Draw(im)
    if t<=0:return
    q=clamp(t/1.53)
    x,y=115,628
    for j in range(8):
        top=638+j*45+28*sin(j*4)
        rounded(im,(126+j*108,1060-(1060-top)*ease((t-j*.105)/.44),198+j*108,1062),8,'#702536')
    pts=[(88,558),(267,652),(397,612),(610,788),(718,745),(953,969)]
    p=np.asarray(pts)
    u=clamp(q)*4.999
    j=int(u)
    xx,yy=p[j]+(p[j+1]-p[j])*(u-j)
    d.line(pts[:j+1]+[(xx,yy)],coral,16,joint='curve')
    d.ellipse((xx-17,yy-17,xx+17,yy+17),white)
def clockface(im,t):
    d=ImageDraw.Draw(im)
    x,y=540,785
    for i in range(60):
        a=i*pi/30
        r=296+(1-ease((t+.02-i*.003)/.4))*100
        seg=30 if i%5==0 else 12
        d.line((x+r*sin(a),y-r*cos(a),x+(r-seg)*sin(a),y-(r-seg)*cos(a)),mint if i%5==0 else '#88a4c4',7 if i%5==0 else 4)
    for j,angle in enumerate([t*5+2,t*.72+.8]):
        d.line((x,y,x+(217-j*66)*sin(angle),y-(217-j*66)*cos(angle)),mint if not j else white,12+4*j)
    d.ellipse((x-19,y-19,x+19,y+19),white)
    r=337
    d.arc((x-r,y-r,x+r,y+r),-90,min(270,-90+t*86),'#778cff',6)
def orbit(im,t):
    # Luminous nodes around the subtitle
    layer=blank(1060,512)
    d=ImageDraw.Draw(layer)
    x,y=530,256
    for k in range(3):
        q=.75*k+t*1.6
        pts=[]
        for j in range(100):
            a=2*pi*j/99
            pts.append((x+475*cos(a)*cos(.22*sin(q))-150*sin(a)*sin(.22*sin(q)),y+475*cos(a)*sin(.22*sin(q))+182*sin(a)*cos(.22*sin(q))))
        linepath(layer,pts,(55,255,211,85),2,ease(t/.44))
        for j in [0,45]:
            u,v=pts[(int(t*32)+25*k+j)%99]
            d.ellipse((u-7,v-7,u+7,v+7),mint)
            if k==1:star(d,u,v,27,white)
    place(im,layer,cx,1150,.84+.16*ease(t/.3),ease(t/.2))
def rec(im,t,i):
    d=ImageDraw.Draw(im)
    for x,dx in [(85,1),(995,-1)]:
        for y,dy in [(349,1),(1548,-1)]:
            d.line([(x+dx*115,y),(x,y),(x,y+dy*115)],'#b9bbcc',4)
    if t%.83<.60:d.ellipse((135,399,165,429),coral)
    label(im,'REC',236,415,46,coral,800,spacing=-1)
    label(im,'00 : %02d : %02d : %02d'%(i//1800,i//30%60,i%30),757,1484,37,'#e1e4f2',500,'consola')
def light(im,t,mode):
    if t<0:return
    alpha=0
    if mode=='swipe':
        p=t/.235
        if p>1:return
        x=-240+1580*ease(p)
        w=490
        col=(255,174,99)
        alpha=np.exp(-((np.arange(W)-x)/w)**2)*.49*(1-p)
    elif mode=='spark':
        if t>.18:return
        alpha=np.full(W,.44*(1-ease(t/.18)))
        col=(213,231,255)
    if isinstance(alpha,np.ndarray):
        mask=Image.fromarray(np.tile(np.uint8(255*alpha),(H,1)))
        im.paste(col,(0,0,W,H),mask)
def shot(frame,s,i):
    art=None
    t=0
    for a,b,name in s.art:
        if a<=i<b:
            art=name
            t=(i-a)/30
            break
    if art in ('student','hall','notebook','keyboard','ask'):
        im=photo(art if art!='ask' else 'keyboard').copy()
        if art=='ask':ask(im,t,False)
        if art=='keyboard':
            d=ImageDraw.Draw(im,'RGBA')
            for j in range(12):
                y=355+j*53
                v=''.join('1' if sin(ix*7+j*67+int(t*5)+3*cos(ix*3.1*j+ix*1.7))>0 else '0' for ix in range(34))
                d.text((33,y),v,font=font(43,500,'consola'),fill=(118,226,255,round((.5+.45*sin(t*4+j*.8))*90)))
        light(im,t,'swipe')
    elif art in ('code','explain','clock','copy','down'):
        im=backdrop(art,t)
        if art=='code':code(im,t)
        if art=='explain':ask(im,t,True)
        if art=='clock':clockface(im,t)
        if art=='copy':copykeys(im,t)
        if art=='down':graph(im,t)
        light(im,t,'spark')
    else:
        im=speaker(frame,s,i)
        if art=='orbit':orbit(im,t)
        if art=='rec':rec(im,t,s.src[i])
        if s.id in ('hook','intro','where') and i<6:light(im,i/30,'spark')
        if art=='rec' and s.id=='lesson':light(im,t,'spark')
    subtitles(im,s,i,art)
    if s.id=='end' and i>=s.n-9:im=ImageEnhance.Brightness(im).enhance(1-.99*smooth((i-s.n+10)/10))
    return im

