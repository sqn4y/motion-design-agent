from timeline import *
import numpy as np, skia as sk, cv2, random, os
from math import *
from contextlib import contextmanager
from functools import lru_cache
os.chdir(root)
cv2.setNumThreads(3)
W,H=1080,1920
# Ink, paper, vermilion and ultramarine
K=0xff12151a; P=0xfff3ecdb; R=0xffff502b; B=0xff244eea; Y=0xffffd551; TE=0xff63ebc8
T=0xffede5cc; G=0xff7c7c75; L=0xff96c2ff
wh=0xffffffff
def cl(a):return min(1.,max(0.,a))
def linear(a,b,t):return a+(b-a)*t
def sm(t): t=cl(t);return t*t*(3-2*t)
def eo(t):return 1-(1-cl(t))**3
def ei(t):return cl(t)**3
def pop(t):
    t=cl(t)-1
    return 1+2.32*t*t*t+1.32*t*t
def seg(t,a,b):return cl((t-a)/(b-a))
def r(t,a,b):return eo(seg(t,a,b))
def u(t,a,b):return sm(seg(t,a,b))
def p(t,a,b):return pop(seg(t,a,b))
def sat(c,alpha=1):return (int(255*cl(alpha))<<24)|(c&0xffffff)
def pen(c,w=0,a=1,blur=0):
    q=sk.Paint(Color=sat(c,a),AntiAlias=True)
    if w:
        q.setStyle(sk.Paint.kStroke_Style);q.setStrokeWidth(w)
        q.setStrokeCap(sk.Paint.kRound_Cap);q.setStrokeJoin(sk.Paint.kRound_Join)
    if blur>0:q.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
    return q
@contextmanager
def tx(x=0,y=0,z=1,rot=0,yz=None):
    C.save()
    C.translate(x,y)
    if rot:C.rotate(rot)
    if z!=1 or yz is not None:C.scale(z,z if yz is None else yz)
    try:yield
    finally:C.restore()
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def box(x,y,w,h,c,rad=0,st=0,a=1,blur=0):
    if w<=0 or h<=0 or a<=0:return
    q=pen(c,st,a,blur)
    if rad:C.drawRoundRect(rect(x,y,w,h),rad,rad,q)
    else:C.drawRect(rect(x,y,w,h),q)
def oval(x,y,rx,ry,c,st=0,a=1,blur=0):
    if rx>0 and ry>0:C.drawOval(rect(x-rx,y-ry,2*rx,2*ry),pen(c,st,a,blur))
def dot(x,y,rr,c,st=0,a=1,blur=0):
    if rr>0:C.drawCircle(x,y,rr,pen(c,st,a,blur))
def line(x,y,x1,y1,c,st=4,a=1):
    C.drawLine(x,y,x1,y1,pen(c,st,a))
def lines(pts,c,w=5,a=1,close=False):
    if len(pts)<2:return
    path=sk.Path();path.moveTo(*pts[0])
    for pt in pts[1:]:path.lineTo(*pt)
    if close:path.close()
    C.drawPath(path,pen(c,w,a))
def poly(points,c,a=1):lines(points,c,0,a,True)
def arc(x,y,rr,start,ang,c,st=4,a=1):
    if rr>0:C.drawArc(rect(x-rr,y-rr,2*rr,2*rr),start,ang,False,pen(c,st,a))
def clipbox(x,y,w,h,rr=0):
    C.clipRRect(sk.RRect.MakeRectXY(rect(x,y,w,h),rr,rr),True)
def star(x,y,ro,c,n=8,ri=.46,ang=0,a=1):
    pts=[]
    for j in range(2*n):
        th=ang+j*pi/n
        rr=ro*(ri if j%2 else 1)
        pts.append((x+cos(th)*rr,y+sin(th)*rr))
    poly(pts,c,a)
def cross(x,y,w,c,a=1):
    line(x-w,y,x+w,y,c,2,a);line(x,y-w,x,y+w,c,2,a)
def arrow(x,y,X,Y,c,st=6,frac=1,head=23):
    q=atan2(Y-y,X-x)
    xx=linear(x,X,frac);yy=linear(y,Y,frac)
    line(x,y,xx,yy,c,st)
    for k in [-.52,.52]:line(xx,yy,xx-head*cos(q+k),yy-head*sin(q+k),c,st)
def crayon(x,y,w,frac=1,c=R,st=9):
    pts=[(x-w/2+w*j/80,y+8*sin(j*.091)-j*.13+.98*sin(j*.61)) for j in range(round(81*cl(frac)))]
    lines(pts,c,st)
    lines([(xx+10,yy+st*.64+3*sin(i*.24)) for i,(xx,yy) in enumerate(pts[3:-8])],c,st*.28,.83)
def ring(x,y,rx,ry,t,color=R,st=9,ang=0):
    if t<.01:return
    with tx(x,y,1,ang):
        a=[j*.065-1.42 for j in range(round(115*cl(t)))]
        lines([(cos(v)*(rx-2*v)+sin(4*v),sin(v)*(ry-v*1.35)+1.4*cos(7*v)) for v in a],color,st)
def wave(t,x,y,w,h,c,n=37,f=1):
    for j in range(n):
        xx=x+(j/(n-1)-.5)*w
        dh=h*(.12+.44*abs(sin(t*5.7+j*.39))+.44*abs(sin(t*9-j*1.18)))*(.3+.70*sin(pi*j/(n-1)))*cl(f)
        line(xx,y-dh/2,xx,y+dh/2,c,w/(n*2.15))
def pathd(a,b,c,dist=20,xx=1,st=3):
    x,y=a;X,Y=b;L=hypot(X-x,Y-y)
    for j in range(int(L*xx/dist)):
        q=j*dist/L;w=(j+.52)*dist/L
        line(linear(x,X,q),linear(y,Y,q),linear(x,X,w),linear(y,Y,w),c,st)
def pulse(x,y,rr,col,t,n=3):
    for j in range(n):
        k=(t*.71+j/n)%1
        dot(x,y,rr*(.28+.72*k),col,3,(1-k)*.9)
faces={k:sk.Typeface.MakeFromFile(v) for k,v in {'D':'head.ttf','B':'bold.ttf','M':'mid.ttf','I':'C:/Windows/Fonts/georgiai.ttf','S':'C:/Windows/Fonts/georgiab.ttf','C':'C:/Windows/Fonts/consolab.ttf'}.items()}
assert all(faces.values())
@lru_cache(maxsize=256)
def font(key,pt):
    f=sk.Font(faces[key],pt);f.setSubpixel(True);f.setEdging(sk.Font.Edging.kAntiAlias);f.setHinting(sk.FontHinting.kNone)
    return f
@lru_cache(maxsize=1000)
def measure(s,key,pt):
    b=sk.Rect(); adv=font(key,pt).measureText(s,bounds=b)
    return adv,b.width(),b.height(),b.centerX(),b.centerY()
def text(s,x,y,pt,col=K,key='B',maxw=982,align=.5,alpha=1,stroke=0,glow=0):
    if not s:return 0
    adv,w,h,mx,my=measure(s,key,pt)
    zoom=min(1.,maxw/max(w,1))
    with tx(x,y,zoom):
        xx=-mx+w*(.5-align)
        if glow:C.drawSimpleText(s,xx,-my,font(key,pt),pen(col,0,alpha*.6,glow))
        C.drawSimpleText(s,xx,-my,font(key,pt),pen(col,stroke,alpha))
    return w*zoom
def label(s,x,y,pt,c,k='C',maxw=850):
    text(s,x,y,pt,c,k,maxw)
def tape(x,y,w,h,col,seed=1,a=1):
    g=random.Random(seed)
    pts=[]
    for j in range(17):pts.append((x-w/2+g.uniform(-5,5),y-h/2+h*j/16))
    for j in range(16,-1,-1):pts.append((x+w/2+g.uniform(-5,5),y-h/2+h*j/16))
    poly(pts,col,a)
def tag(s,x,y,w,pt=43,bg=R,ink=P,rot=-4,z=1):
    if z<.005:return
    h=pt*1.57
    with tx(x,y,z,rot):
        tape(3,6,w,h,K,4,.21)
        tape(0,0,w,h,bg)
        text(s,0,-1,pt,ink,'B',w-26)
def flash(t,amount=.53,clr=0xfffff8e9):
    if t>=0 and t<.158:box(0,0,W,H,clr,a=amount*(1-t/.158)**2)
def sidewipe(t,side=1,c=R):
    if t<0 or t>.33:return
    x=(linear(-600,1700,eo(t/.33)) if side==1 else linear(1700,-600,eo(t/.33)))
    with tx(x,H/2,1,-14*side):
        box(-110,-1400,220,2800,c,a=.84);box(130,-1400,19,2800,c,a=.9)
# Prepared print cutouts are individual scene props.
images={}
def sheet(path,rects):
    im=sk.Image.open(path)
    for name,q in rects.items():images[name]=im.makeSubset(sk.IRect.MakeLTRB(*q))
sheet('story.png',{'friend1':(0,0,596,634),'friend2':(658,0,1254,634),'sofa':(0,805,628,1110),'eye':(633,764,1254,1132)})
sheet('subject.png',{'spy':(0,0,617,624),'brain':(625,53,1254,555),'hand':(0,794,628,1138),'mic':(748,620,1162,1254)})
sheet('rooms.png',{name:((j%2)*768+2,(j//2)*512+2,(j%2+1)*768-2,(j//2+1)*512-2) for j,name in enumerate(('building','renovation','kitchen','lounge'))})
sampling=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
for name in list(images):images[name]=images[name].withDefaultMipmaps()
def pic(name,x,y,w,h=None,rot=0,a=1,shadow=0):
    if w<=.1 or a<=0:return
    im=images[name] if isinstance(name,str) else name
    h=h if h is not None else w*im.height()/im.width()
    if h<=.05:return
    q=sk.Paint(AntiAlias=True);q.setAlphaf(cl(a))
    if shadow>0:q.setImageFilter(sk.ImageFilters.DropShadow(5,shadow,shadow*.74,shadow*.74,0x51080401))
    with tx(x,y,1,rot):
        C.drawImageRect(im,rect(-w/2,-h/2,w,h),sampling,q)
def photo(name,x,y,w,rot=0,txt='',taped=False):
    if w<2:return
    with tx(x,y,w/720,rot):
        h=608 if txt else 517
        box(-358,-h/2+16,722,h,K,2,0,.26,16)
        box(-360,-h/2,720,h,0xfffffbeb)
        pic(name,0,-h/2+256,676,462)
        if txt:text(txt,0,247,51,K,'I',662)
        if taped:
            with tx(-46,-h/2,1,-6):tape(0,0,221,58,0xffdbca95,17,.81)
def pointer(x,y,z=1,rot=-9,col=P):
    if z<=0:return
    with tx(x,y,z,rot):
        pts=[(1,1),(107,71),(67,81),(90,131),(60,143),(39,90),(3,122)]
        poly(pts,col);lines(pts,K,6,1,True)
def check(x,y,z,c=TE):
    lines([(x-29*z,y+1*z),(x-7*z,y+20*z),(x+34*z,y-22*z)],c,12*z)
def loupe(x,y,r0,col=K,ang=-.82):
    dot(x,y,r0,col,14)
    line(x+cos(ang)*r0,y-sin(ang)*r0,x+cos(ang)*r0*1.62,y-sin(ang)*r0*1.62,col,27)
def lens(x,y,R0,c,t):
    pulse(x,y,R0*1.4,c,t)
    for j in range(4):
        with tx(x,y,1,j*90):
            lines([(-R0,-R0*.72),(-R0,-R0),(-R0*.72,-R0)],c,6)
    cross(x,y,26,c,.95)
def tape_mark(x,y,w,c):
    with tx(x,y,1,-3):
        tape(0,0,w,64,c,3,.62)
# A paper stock and a halftone screen, evaluated once per palette.
palette={'cream':(243,236,215),'dark':(15,18,24),'blue':(33,62,185),'scarlet':(233,64,28)}
@lru_cache(maxsize=8)
def paper(name):
    col=palette[name]
    rng=np.random.default_rng(576)
    y,x=np.ogrid[:H,:W]
    rr=((x-W*.46)/782)**2+((y-H*.421)/1110)**2
    fade=1-.063*rr
    grain=rng.normal(0,3.8,(H,W)).astype('f')+cv2.resize(rng.standard_normal((H//4,W//4),dtype='f'),(W,H))*2
    tex=grain+cv2.resize(rng.standard_normal((45,28),dtype='f'),(W,H))*1.78
    if name=='dark':tex=grain*.60+5.8*np.exp(-rr*2.2)
    if name=='blue':tex=grain+19*np.exp(-rr*2.45)
    rgba=np.empty((H,W,4),np.uint8)
    for j in range(3):rgba[:,:,j]=np.clip(col[j]*fade+tex,0,255)
    rgba[:,:,3]=255
    return sk.Image.fromarray(rgba,sk.ColorType.kRGBA_8888_ColorType)
@lru_cache(maxsize=6)
def half(c):
    s=sk.Surface(835,835)
    d=s.getCanvas();d.clear(0)
    q=pen(c)
    for iy in range(54):
        for ix in range(54):
            rr=hypot((ix-26)/27,(iy-26)/27)
            if rr<.999:d.drawCircle(15.7*ix,15.7*iy,6.6*sqrt(1-rr),q)
    return s.makeImageSnapshot()
def halftone(x,y,w,c,rot=0,a=.45):pic(half(c),x,y,w,rot=rot,a=a)
def base(name,t,printmarks=True):
    C.drawImage(paper(name),0,0)
    c=K if name=='cream' else P
    if printmarks:
        for xx in (75,1005):
            for yy in (194,1689):
                cross(xx,yy,13,c,.27)
                dot(xx,yy,8,c,1,.26)
        k=int(t*18)
        rng=random.Random(k+78)
        for i in range(45):
            xx=rng.uniform(0,1080);yy=rng.uniform(0,1920)
            line(xx,yy,xx+rng.uniform(-2,2),yy+rng.uniform(-1,4),c,rng.uniform(1,3),.15)
def globe(x,y,sz,t,c=P):
    dot(x,y,sz,c,5)
    for j in range(5):oval(x,y,sz*abs(sin(t+j*pi/5)),sz,c,2.4,.75)
    for j in range(-2,3):
        v=j/2.9
        d=sz*sqrt(1-v*v)
        line(x-d,y+v*sz,x+d,y+v*sz,c,2.5,.9)
def concentric(x,y,d,t,c=R):
    with tx(x,y,1,t*5.8):
        for j in range(4):
            dot(0,0,d+j*27,c,2,.49-j*.081)
        for j in range(60):
            a=2*pi*j/60
            length=25 if j%5==0 else 8
            line((d+7)*cos(a),(d+7)*sin(a),(d+length)*cos(a),(d+length)*sin(a),c,3 if j%5==0 else 2,.8)
def edge(t,color,depth=1):
    if t>=.32 or t<0:return
    # paper mat sliding off the front plane
    top=H*cl(1-eo((t+.03)/.35))*depth
    if top<=0:return
    pts=[(0,-10),(W,-10)]+[(j*27,top-66*j/40+4*sin(11*j)+8*cos(j*2.3)) for j in range(40,-1,-1)]
    poly([(x,y+9) for x,y in pts],P);poly(pts,color)
@contextmanager
def stage(surface):
    global C
    prev=C if 'C' in globals() else None
    C=surface.getCanvas()
    try:yield C
    finally:C=prev
def png(im,name):
    d=im.encodeToData(sk.kPNG,96)
    Path(name).write_bytes(bytes(d))

# Type on signed strips of paper, anchored by the face or drawing above it.
def type_info(raw,live):
    key=raw[0] if raw[0] in '*^+~' else '.'
    v=raw[1:] if key!='.' else raw
    face,pt={'.':('B',77),'^':('D',122),'*':('D',125),'+':('I',104),'~':('D',125)}[key]
    if v=='YouTube' or v=='Google':face,pt='B',99
    if live and key in ('^','*'):pt=128
    adv,w,h,mx,my=measure(v,face,pt)
    return v,face,pt,key,h*min(1,850/w),min(w,850)
def titles(s,i):
    a,parts,b=s.cue(i)
    live=s.tone=='live'
    info=[type_info(q,live) for q in parts]
    # Avoid asking the viewer to chase text from cut to cut
    y=1143 if live else 1346
    if s.id=='question':y=1290
    if s.id=='feed' or s.id=='yesterday':y=1378
    if s.id=='eye' and i>=s.index(38.36):y=1255
    dark=s.tone in ('dark','blue','live')
    main=P if dark else K
    if len(parts)==2:
        q=eo((i-a[1]+3)/6)
        gap=36 if info[1][3] in ('*','~') else 23
        offsets=[-q*(info[1][4]+gap)/2,(info[0][4]+gap)/2]
    else:offsets=[0]
    for j,(start,(txt,face,pt,key,h,w),dy) in enumerate(zip(a,info,offsets)):
        age=i-start
        if age<0:continue
        hi=key in ('*','~')
        z=.86+.14*pop((age+1)/6) if key!='.' else .94+.06*pop((age+1)/6)
        z*=1+.018*cl(age/25)
        vis=eo((age+2)/4)
        rot=(-2.2 if hi else 0)+(-1.6 if hi else .7)*(1-eo(age/5))
        with tx(535+(-68 if j==0 else 68)*(1-eo((age+1)/5)),y+dy+36*(1-eo((age+1)/5)),z,rot):
            if hi:
                bg=R if key=='*' else B
                tape(5,8,w+61,h+32,K,5,.31*vis)
                tape(0,0,w+61,h+32,bg,1,vis)
                text(txt,0,-1,pt,P,face,850,alpha=vis)
            else:
                col=main
                if s.id=='today' and key=='+':col=Y
                if key=='+' and s.tone=='cream':col=B
                if dark:
                    text(txt,1,5,pt,K,face,850,alpha=.7*vis,stroke=6)
                    text(txt,0,9,pt,K,face,850,alpha=.39*vis)
                else:
                    text(txt,0,0,pt,P,face,850,alpha=.96*vis,stroke=12)
                text(txt,0,0,pt,col,face,850,alpha=vis)
                if key=='+' or (s.id in ('end','question') and txt=='РЕКЛАМА?'):
                    crayon(1,h/2+21,min(730,w+24),eo((age-2)/8),Y if s.tone=='blue' else R,6)
def corner_mark(t):
    for x,dx in [(85,1),(995,-1)]:
        for y,dy in [(300,1),(1560,-1)]:lines([(x+dx*104,y),(x,y),(x,y+dy*104)],P,4,.86)
    if t%.88<.65:dot(144,372,16,R)
    text('REC',230,372,43,P,'C')
    text(f'00:00:{int(t):02d}:{int(t*30)%30:02d}',812,1492,39,P,'C')
def live(s,i,fr):
    assert i+s.start<270 and fr is not None
    t=i/F
    cold=s.id=='cold'
    if cold:
        z=1.09+.13*r(t,0,.54)+.09*r(t,.73,1.35)+.052*t
        mono=cv2.cvtColor(fr,cv2.COLOR_BGRA2GRAY)
        img=cv2.cvtColor(mono,cv2.COLOR_GRAY2BGRA)
        img=cv2.addWeighted(fr,.17,img,.84,0)
        img[::5]=cv2.convertScaleAbs(img[::5],alpha=.85)
        px=493
    else:
        z=(1.03+.09*sm(t/2.26) if t<2.26 else 1.26-.1*r(t,2.26,3.2) if t<3.23 else 1.01+.12*u(t,3.23,5.39) if t<5.35 else 1.24+.11*r(t,5.35,6.73))
        px=430
        img=fr
    picture=sk.Image.fromarray(img,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType,copy=False)
    C.drawImageRect(picture,rect(px*(1-z),1040*(1-z),1080*z,1920*z),sampling)
    q=sk.Paint()
    q.setShader(sk.GradientShader.MakeLinear([(0,843),(0,1730)],[0,0x77070b1a,0x26070918],[0,.36,1]))
    C.drawRect(rect(0,843,W,H),q)
    if cold:
        corner_mark(t)
        tag("ПЕРВАЯ МЫСЛЬ",549,276,443,43,P,K,-3,.82+.18*p(t,0,.26))
        wave(t,501,1468,329,72,R,42)
        flash(t,.51)
    else:
        if t>5.3:
            j=eo((t-5.3)/.25)
            with tx(875,345,j,-10+4*t):
                dot(0,0,92,R);micicon(0,0,.81,P);line(-56,53,56,-53,K,18)
                line(-56,53,56,-53,P,9)
        flash(t,.31)
def micicon(x,y,z,c):
    with tx(x,y,z):
        box(-27,-72,54,94,c,28)
        arc(0,-5,50,0,180,c,9)
        line(-50,-22,-50,-4,c,9);line(50,-22,50,-4,c,9)
        line(0,46,0,67,c,9);line(-30,68,30,68,c,9)
def friends(t):
    base('cream',t)
    halftone(850,855,990,B,-23,.35);halftone(174,586,775,R,-28,.24)
    if t<2.28:
        # Opening circle wipes inward like an aperture.
        s=1-r(t,1.61,2.28)
        with tx(540,758-355*(1-s),(.32+.68*p(t,-.14,.55))*s,9-17*r(t,0,1.6)):
            dot(0,0,349,R)
            concentric(0,0,363,t,K)
            with tx(0,0,1,t*14):
                for i in range(10):
                    with tx(0,0,1,i*36):line(392,0,433+22*sin(t*5+i),0,R,8)
            text('?',0,-10,678,P,'S',574)
            pic('eye',-6,9,453*p(t,.58,.98),rot=-11+4*t,shadow=9)
    if t>=1.55:
        z=1+.08*sm((t-1.6)/4)
        with tx(540,844,z,0):
            q=p(t,1.55,2.07);k=p(t,1.94,2.45)
            dot(-54,-50,415*r(t,1.61,2.19),B)
            for j in range(7):
                ang=-pi*.87+.34*j
                line(-90+cos(ang)*426,-39+sin(ang)*426,-90+cos(ang)*(463+sin(j+t*3)*20),-39+sin(ang)*(463+sin(j+t*3)*20),B,6,r(t,1.9,2.5))
            pic('friend1',-883+q*605,45+75*(1-q)+6*sin(3*t),560,rot=-5+5*q+1.5*sin(3*t),shadow=9)
            pic('friend2',836-579*k,30+93*(1-k)+9*cos(t*3),540,rot=8-8*k+1.1*cos(t*2),shadow=9)
            for i in range(3):
                dot(-76+i*47,-197-i*39,(7+4*i)*p(t,2.62+.1*i,2.82+.1*i),P)
            vv=p(t,2.96,3.49)
            with tx(0,-369+45*(1-vv),vv,-6+1.8*(t-3)):
                if vv>.002:
                    oval(0,0,324,159,K,a=.3,blur=14)
                    oval(0,-9,324,159,P)
                    pic('sofa',0,-8,472,shadow=7)
            if t>4.22:ring(2,-380,315,159,r(t,4.2,4.81),R,7,-4)
    if t<.24:flash(t,.91)
# UI rendered in the rotating phone's local plane.
def phone(x,y,w,angle,yaw,pitch,drawscreen):
    if w<2:return
    q=w/560
    with tx(x,y,q,angle):
        ya=radians(yaw);pii=radians(pitch)
        # Homography from a true planar projection at focal distance 2180
        C.concat(sk.Matrix.MakeAll(cos(ya),sin(ya)*sin(pii),0,0,cos(pii),0,-sin(ya)/2180,cos(ya)*sin(pii)/2180,1))
        dx=-32*sin(ya);dy=29*sin(pii)+5
        box(-267+dx,-529+dy,563,1100,K,86,0,.28,24)
        for j in (1,.84,.58,.28,0):
            box(-280+dx*j,-550+dy*j,560,1100,0xff444344 if j==1 else 0xffbbb8b1 if j in (.84,.28) else 0xff777675,86)
        box(-278,-548,556,1096,K,84)
        box(-274,-544,548,1088,0xff46464a,80,2)
        box(-286,-329,8,90,0xff62636b,5);box(-286,-202,8,90,0xff85868d,5)
        box(278,-234,8,135,0xff66646a,5)
        with tx():
            clipbox(-257,-528,514,1056,69)
            box(-259,-530,518,1060,P)
            drawscreen()
            box(-259,-531,520,81,P)
            text('9:41',-158,-486,24,K,'B')
            box(-79,-513,158,43,K,29)
            dot(55,-491,7,0xff343443)
            for j in range(4):box(121+j*8,-478-j*4,5,7+4*j,K,1)
            box(167,-493,46,22,K,6,3)
            box(171,-489,33,14,K,3)
            box(215,-487,4,10,K,2)
            box(-88,498,176,9,K,7)
def adpage(t,shift=0):
    box(-260,-540,521,1080,P)
    with tx(0,-shift):
        for j in [-1,0,1]:
            with tx(0,j*646):
                box(-229,-318,458,598,wh,27)
                dot(-184,-266,24,R if j==0 else B)
                if j==0:
                    text('Реклама',-141,-264,29,K,'B',300,0)
                    box(-208,-205,416,288,0xffe6dfce,11)
                    pic('sofa',0,-52,375)
                    text('Диван для дома',-202,137,40,K,'B',412,0)
                    box(-207,187,414,66,B,12)
                    text('Подробнее',-5,220,29,wh,'B',343)
                    arrow(143,221,173,221,wh,3,1,10)
                else:
                    box(-143,-277,229,18,0xff4b4c52,9)
                    pic('building' if j<0 else 'kitchen',0,-45,417)
                    for k in range(3):box(-198,144+36*k,369-k*47,13,0xffd0cfc7,6)
                for k in range(3):dot(149+13*k,-266,3.5,K)
def feed(t):
    base('blue',t)
    halftone(264,810,1400,P,-12,.34)
    for k in range(4):
        rr=225+((t*148+130*k)%520)
        dot(540,752,rr,P,3,cl((740-rr)/580)*.4)
    enter=p(t,-.075,.54);zoom=u(t,1.37,2.15)
    shift=-639*(1-u(t,.75,1.65))
    phone(540,719+694*(1-enter)-115*zoom,(478+121*zoom)*enter,17*(1-enter)-8+12*zoom,58*(1-enter)-18+26*zoom,11-16*zoom,lambda:adpage(t,shift))
    if t>=1.63:
        ring(528,550,257,129,r(t,1.63,2.13),R,9,1)
        with tx(856,344,p(t,1.72,2.06),11):
            star(0,0,114,Y,15,.78);text('!',0,-3,130,K,'D')
    if t<.29:sidewipe(t)
def searchbar(x,y,w,textval,ang=0):
    with tx(x,y,w/894,ang):
        box(-441,-72,892,164,K,85,0,.2,9)
        box(-447,-82,894,164,wh,85);box(-447,-82,894,164,K,85,5)
        dot(-357,-7,26,K,6);line(-337,12,-316,35,K,7)
        if textval:text(textval,-273,1,54,K,'M',599,0)
        sz=measure(textval,'M',54)[0] if textval else 0
        line(-264+min(595,sz),-31,-264+min(595,sz),31,B,4)
        dot(366,0,53,B);arrow(337,0,393,0,P,5,1,19)
def search(t):
    base('cream',t)
    halftone(532,719,1330,B,25,.22)
    with tx(540,767,1+.07*u(t,.1,2.5),-5+4*u(t,.12,2.3)):
        pic('sofa',0,-135,667,rot=-4+6*u(t,0,2.2),shadow=13)
        v='диван'[:int(5*r(t,.32,1.28))]
        searchbar(-518*(1-r(t,-.03,.46)),138,871,v)
        if t>1.45:
            j=r(t,1.45,1.81)
            line(-350,-218,-350+j*714,-218+492*j,R,27)
            l=r(t,1.59,1.94)
            line(377,-246,377-l*753,-246+l*503,R,21)
    if t<.18:flash(t)
def suspect(t):
    base('dark',t);halftone(529,775,1230,R,26,.76)
    if t<1.86:
        with tx(526,765,1-.94*ei((t-1.24)/.55),-4+6*sin(1.7*t)):
            concentric(0,0,331,t,P)
            pic('brain',0,0,(555+55*t)*p(t,-.09,.41),shadow=17)
            if t>.35:
                star(215,-211,120*p(t,.4,.65),R,13,.72,t/3)
                text('!',216,-209,125*max(.01,p(t,.43,.69)),P,'D')
    if t>1.24:
        q=p(t,1.24,1.83)
        with tx(540,779,q,-6+u(t,1.6,3.5)*8):
            dot(-40,-20,370,R)
            for j in range(5):arc(-224,20,150+(j*24+t*100)%120,-41,74,P,5,.8)
            pic('mic',-264,67,302,rot=-8,shadow=11)
            pic('spy',144,20,677,rot=-3,shadow=12)
            wave(t,-86,280,745,125,Y,67)
            if t>2.38:
                tag('ЗАПИСЬ',-267,-261,280,49,P,K,-9,p(t,2.38,2.63))
                dot(-448,-236,21,R if t%.5<.37 else P)
    flash(t-1.28,.48)
def eye(t):
    base('dark',t)
    with tx(540,773,1+.08*t+.53*u(t,2.8,4.83),-4+5*sin(t*.65)):
        for j in range(46):
            a=pi*j/23+.08*t
            x,y=cos(a),sin(a);length=504+32*sin(j*4+t*3)
            line(x*285,y*285,x*length,y*length,R if j%4 else P,4,.83*eo(2*t))
        dot(0,0,275,B)
        pic('eye',0,0,732*p(t,-.12,.52),shadow=18)
        if t>.46:
            rr=107+17*cos(3*t)
            lens(-7,1,rr,R,t)
            if t>1.23:
                with tx(-5,0,1):
                    for j in range(3):arc(0,0,115+j*15,120*j+t*62,71,R,4)
        if t>2.95:
            dot(-11,0,108*r(t,2.95,3.45),K)
            pic('sofa',-10,0,173*p(t,3.13,3.56))
    if 3.9<t<4.2:flash(t-3.9,.45,R)

def calendar(x,y,z,rot,t,n):
    if z<.005:return
    with tx(x,y,z,rot):
        box(-276,-251,600,598,K,18,0,.24,21)
        for j in [3,2,1,0]:
            box(-291-j*4,-298+j*8,582,579,0xfffffbef,18)
            box(-291-j*4,-298+j*8,582,579,K,18,4)
        box(-291,-298,582,125,R,15)
        box(-291,-228,582,65,R)
        for x0 in [-198,-130,130,198]:
            dot(x0,-240,17,K)
            box(x0-10,-330,20,99,K,10)
            box(x0-4,-321,6,79,P,5,0,.7)
        with tx():
            clipbox(-287,-161,574,436,8)
            j=9*r(t,0,.89)
            vv=floor(j)
            for k in range(-1,2):
                yy=38+(j-vv+k)*424
                text(str(n+9-vv+k).zfill(2),0,yy,324,K,'D',547)
        if t>.8:ring(0,51,222,184,r(t,.81,1.3),R,11,-11)
def video_card(y,t,z=1,rot=0):
    if z<.005:return
    with tx(540,y,z,rot):
        box(-433,-280,904,638,K,15,0,.39,18)
        box(-452,-318,904,636,K,14)
        with tx():
            clipbox(-438,-306,876,491,8)
            pic('building',0,-82,896+85*u(t,0,2.4))
            box(-450,-311,900,520,K,a=.14)
            box(-78,-126,156,109,0xffff1f1f,28)
            poly([(-14,-101),(-14,-41),(36,-71)],wh)
            q=r(t,.26,2.15)
            line(-421,148,420,148,P,7,.65)
            line(-421,148,-421+841*q,148,R,9)
            dot(-421+841*q,148,11,R)
        text('ОБЗОР КВАРТИРЫ',-414,249,58,P,'D',635,0)
        text('HD',362,251,35,P,'C')
        box(321,219,83,62,P,9,3)
        tape_mark(-64,-321,255,0xffd5bf89)
def youtube(t):
    base('cream',t)
    halftone(830,492,1124,B,16,.4)
    halftone(202,1088,761,R,-27,.25)
    if t<2.1:calendar(540-1150*ei((t-1.6)/.49),760,1.04+.095*sm(t/2),-12+8*r(t,0,.74),t,7)
    if t>1.46:
        z=r(t,1.48,2.06)
        with tx(1001*(1-z),0):
            video_card(771,t-1.56,1+.095*r(t,1.86,4.4),6-10*u(t,1.48,4.7))
            if t<3.12:
                a=u(t,1.81,2.4)
                pointer(884-328*a+490*ei((t-2.6)/.43),1045-306*a,1.1-.18*exp(-((t-2.45)/.09)**2))
            if t>2.42:
                tag('ОБЗОР',293,467,248,53,B,P,-8,p(t,2.42,2.79))
    edge(t,K)
def ruler(x,y,w,rot):
    with tx(x,y,1,rot):
        box(6,7,w,108,K,a=.25,blur=8)
        box(0,0,w,108,Y)
        for j in range(0,int(w),14):
            line(j,0,j,46 if j%70==0 else 20,K,3)
            if j%70==0:text(str(j//70),j,78,27,K,'C')
def renovate(t):
    base('cream',t)
    for x in range(10,1080,63):line(x,255,x,1550,B,1,.115)
    for y in range(255,1545,63):line(10,y,1068,y,B,1,.115)
    dot(490,751,388,B)
    photo('renovation',540+982*(1-r(t,-.06,.39)),681-12*t,886+23*t,4-t*3.1,'',True)
    with tx(0,0):
        ruler(-15-980*(1-eo((t-.97)/.52)),938,993,4.95)
        searchbar(528,1041+255*(1-eo((t-.36)/.47)),902,'стоимость ремонта'[:int(18*seg(t,.59,1.73))],-2)
    if t>1.57:
        with tx(846,479,p(t,1.57,1.95),12-5*t):
            star(0,0,144,R,23,.85)
            text('₽',0,-5,172,P,'B')
    if t>2.12:
        with tx(-140+432*r(t,2.12,2.66),530+55*u(t,2.15,3.2),1,-7):
            pic('hand',-88,0,493,shadow=9)
def interiors(t):
    base('blue',t)
    halftone(520,734,1420,P,25,.5)
    for k in range(4):dot(540,730,353+k*59,P,2,.19)
    for j,(asset,ang,at) in enumerate([('renovation',-7,-.18),('kitchen',9,.92),('lounge',-3,1.76)]):
        if t<at:continue
        q=p(t,at,at+.52)
        with tx(540+1180*(1-q),735-129*(1-q),.83+.17*q+.026*(t-at),ang+17*(1-q)-1.9*(t-at)):
            photo(asset,0,0,855,0)
    if .45<t<2.81:
        d=((t-.46)%1)
        with tx(1015-190*sin(cl(d/.94)*pi),984-60*sin(7*t),-1,13,1):
            pic('hand',0,0,515,shadow=6)
    for j in range(3):dot(486+j*54,1145,13 if j==int(min(2,t*1.12)) else 8,Y if j==int(min(2,t*1.12)) else P)
    flash(t);flash(t-1.8,.26)
def badge(x,y,w,s,c=R,ink=P):
    dot(x+6,y+5,w,K,a=.24)
    dot(x,y,w,c);text(s,x,y,1.18*w,ink,'D',1.72*w)
def three(t):
    base('cream',t)
    halftone(670,758,1316,B,-10,.30)
    for j in range(4):dot(540,738,270+60*j,K,2,.23)
    q=u(t,.15,1.63);zz=u(t,2.9,3.7)
    for j,(name,x,y,ang) in enumerate([('building',317,601,-13),('renovation',755,623,10),('lounge',532,955,1)]):
        a=u(t,.3+.15*j,1.27+.15*j)
        ang=ang*q+(j-1)*3+sin(t*3+j)*2
        xx=linear(540,x,a)+38*q*sin(j+2*t)
        yy=linear(728,y,a)+14*cos(3*t+j)
        w=780-340*a-67*zz
        with tx(xx,yy,1,ang):
            photo(name,0,0,w)
            if t>.75+j*.24:
                k=p(t,.75+j*.24,1.03+j*.24);badge(-.4*w,-w*.301,56*k,str(j+1),B if j!=2 else R)
    if t>1.77:
        ax=eo((t-1.77)/.39)
        for x,y in [(91,832),(956,982),(582,339)]:
            with tx(x,y,ax,-13+3*sin(t)):text('?',0,0,141,R,'S')
def chip(x,y,z,t):
    if z<.01:return
    with tx(x,y,z,4*sin(2*t)):
        for j in range(4):
            with tx(0,0,1,j*90):
                for i in range(-3,4):
                    ln=182+15*cos(t*3+j*2+i)
                    line(127,i*34,ln,i*34,P,12)
                    dot(ln,i*34,4,R)
        box(-139,-134,280,280,B,25)
        box(-145,-145,287,282,P,25)
        box(-135,-135,268,262,0xff131f33,18)
        for k in range(3):dot(0,0,55+k*23,L,2,.47)
        for k in range(3):
            with tx(0,0,1,t*30+k*60):oval(0,0,110,43,TE,4)
        star(0,0,45,R,8,.35,t)
def beam(x,y,X,Y,t):
    if t<0:return
    q=r(t,0,.5)
    xx=linear(x,X,q);yy=linear(y,Y,q)
    line(x,y,xx,yy,B,8,.7);line(x,y,xx,yy,L,2,.9)
    for j in range(3):
        q=(t*.88+j/3)%1
        xi=linear(x,xx,q);yi=linear(y,yy,q)
        dot(xi,yi,16,TE,a=.4,blur=8);dot(xi,yi,7,TE)
def system(t):
    base('dark',t)
    with tx(540,756,1,-17+3.9*t):
        for j in range(17):
            line(-724,-619+j*77,723,-619+j*77,L,1,.13)
            line(-619+j*77,-610,-619+j*77,610,L,1,.13)
    for j in range(3):dot(540,788,249+j*115,L,2,.25)
    if t<4.64:
        q=u(t,3.42,4.58)
        with tx(540,777,1-.94*q,12*q):
            for j,(name,x,y) in enumerate([('building',-328,-235),('renovation',318,-242),('lounge',5,310)]):
                xx=x+22*cos(t*2+j);yy=y+24*sin(2.4*t+j)
                beam(xx,yy,0,0,t-.4-.4*j)
                photo(name,xx,yy,248+98*(1-r(t,0,1)),4*cos(t+j))
            chip(0,-29,p(t,.18,.7)*.91,t)
            for k in range(3):
                if t>=1.55+k*.24:
                    th=2.16*k+t*.7;dot(201*cos(th),-25+201*sin(th),10,TE)
            if t>2.36:
                with tx(301,149,p(t,2.36,2.75),5):
                    dot(0,0,52,TE);check(0,0,1,K)
    if t>3.64:
        # Connect the points into the outline of a home, draw walls before the furniture arrives.
        with tx(540,794,.7+.3*r(t,3.63,4.36),0):
            v=r(t,3.65,4.76)
            house=[(-399,-67),(0,-403),(399,-67),(334,-67),(334,305),(-334,305),(-334,-67),(-399,-67)]
            for j,(a,b) in enumerate(zip(house[:-1],house[1:])):
                fr=cl(v*7-j)
                if fr>0:line(*a,linear(a[0],b[0],fr),linear(a[1],b[1],fr),P,13)
            if t>4.29:
                line(-280,222,280,222,L,3,r(t,4.3,4.8))
                vv=p(t,4.46,4.97)
                pic('sofa',0,69+120*(1-vv),560*vv,shadow=12)
                for k,ang in enumerate([-.7,-2.16,-1.47]):
                    star(238*cos(ang),181*sin(ang)-10,(28+12*sin(4*t+k))*p(t,4.86+k*.13,5.25+k*.13),Y,4,.3,t)
def google_word(x,y,size,t):
    txs='Google'
    cols=[0xff4285f4,0xffeb4335,0xfffbbc05,0xff4285f4,0xff34a853,0xffea4335]
    wd=[measure(ss,'B',size)[0]-size*.055 for ss in txs]
    with tx(x-sum(wd)*.5,y):
        for j,cc in enumerate(txs):
            q=p(t,-.08+j*.049,.26+j*.049)
            if q>0:
                with tx(sum(wd[:j])+wd[j]*.5,91*(1-q),q):
                    C.drawSimpleText(cc,-wd[j]*.5,.32*size,font('B',size),pen(cols[j]))
def google(t):
    base('cream',t)
    halftone(724,852,1305,B,16,.22)
    step=u(t,.9,1.76)
    google_word(540,689-289*step,167-48*step,t)
    if t<1.36:
        searchbar(540,894-280*step,835*(1-r(t,1.05,1.4)),'')
    for j,(at,txt,st) in enumerate([(1.31,'Обзор квартиры','building'),(3.35,'Стоимость ремонта','renovation'),(4.96,'Идеи интерьера','lounge')]):
        v=p(t,at,at+.48)
        if v<.01:continue
        with tx(543+(1-v)*(724 if j%2==0 else -724),635+205*j,.97+v*.03,(-1)**j*2*(1-v)):
            box(-438,-76,873,179,K,23,0,.22,10)
            box(-443,-88,886,177,wh,22)
            with tx():
                clipbox(-427,-71,206,142,12)
                pic(st,-324,-1,214)
            text(txt,-184,-10,47,K,'B',528,0)
            line(-180,47,-180+511*r(t,at+.14,at+.73),47,B,6)
            if j==0:
                dot(-324,0,36,R);poly([(-333,-17),(-333,17),(-305,0)],wh)
            if t>at+.57:
                dot(379,0,33*p(t,at+.57,at+.83),B)
                check(379,0,.53*r(t,at+.56,at+.86),P)
    if t>1.06:
        xx=828+46*sin(t*4)
        yy=707+200*u(t,3.17,3.78)+205*u(t,4.8,5.32)
        pointer(xx,yy,1.05-.24*exp(-((t-5.45)/.14)**2))
    edge(t,K)
def ads(t):
    base('dark',t)
    halftone(508,773,1324,B,-19,.98)
    pulse(540,755,590,TE,t)
    for j in range(3):
        th=j*2*pi/3-1.35+.63*t
        q=u(t,.23,1.3)
        xx,yy=540+385*cos(th)*(1-q),747+317*sin(th)*(1-q)
        beam(xx,yy,540,750,t)
        photo(['building','renovation','lounge'][j],xx,yy,277*(1-q),degrees(th)+81)
    chip(540,750,1-r(t,.63,1.26),t)
    v=p(t,.79,1.42)
    if v>0:
        with tx(540,766,v,-7+3*t):
            box(-368,-262,736,524,P,25)
            box(-354,-248,708,496,K,19,3)
            pic('sofa',0,38,592)
            tag('РЕКЛАМА',-173,-194,293,49,R,P,-6)
            star(291,185,92,Y,13,.83,t)
            check(291,185,1.16,K)

def yesterday(t):
    base('cream',t)
    halftone(155,782,1325,B,16,.22)
    if t<1.83:
        # Examine the advertisement through a moving glass, then flip back one day.
        v=u(t,1.3,1.81)
        with tx(540-1020*v,755,1.0+.12*t,-4+7*t):
            dot(0,0,328,B)
            pic('eye',0,0,640,shadow=9)
            x=linear(-159,52,r(t,0,.81));y=-40+40*sin(3*t)
            with tx():
                C.clipPath(sk.Path().addCircle(x,y,139),True)
                pic('eye',-x*.7,-y*.9,1128)
            loupe(x,y,149,K)
            dot(x,y,137,P,5,.82)
    if t>1.16:
        q=p(t,1.16,1.86)
        with tx(960*(1-q),0):
            with tx(602,713,1,7-12*r(t,1.7,4.75)):
                for j in range(3,-1,-1):
                    box(-345-6*j,-397+7*j,689,838,P,18)
                    box(-345-6*j,-397+7*j,689,838,K,18,3)
                box(-347,-408,693,140,R,14)
                box(-347,-337,693,81,R)
                for k in (-238,-153,153,238):
                    dot(k,-355,19,K);box(k-12,-437,24,94,K,10)
                text('ВЧЕРА',0,-326,68,P,'D')
                with tx():
                    clipbox(-329,-243,655,660,12)
                    sh=-(1-u(t,1.85,2.77))*675+u(t,4.71,5.63)*671+65*r(t,5.62,7.44)
                    with tx(0,81,1.14):
                        adpage(t,sh)
            if t>3.78:
                with tx(-230+493*eo((t-3.78)/.7),973-443*u(t,4.63,5.45)+80*sin(t*3),1,-16+12*sin(t)):
                    pic('hand',-66,0,580,shadow=10)
            if t>5.54:
                with tx(811,974,p(t,5.54,5.87),-6):
                    dot(0,0,121,K)
                    pic('eye',0,0,183)
                    line(-69,68,71,-72,R,16)
    flash(t,.51)
def today(t):
    base('blue',t)
    halftone(598,775,1400,P,-15,.31)
    q=u(t,2.56,3.8)
    if t<3.86:
        with tx(540,756,1-.75*q,-7*q):
            dot(0,4,375,P)
            pic('friend1',-244+40*sin(t)*.5,91+66*(1-r(t,0,.5)),495,rot=3+sin(t*3)*2,shadow=11)
            pic('friend2',267-10*cos(t),98+210*(1-r(t,.26,.81)),503,rot=-4+cos(t*3)*2,shadow=10)
            for i in range(3):dot(-111+27*i,-133-47*i,(11+i*4)*p(t,.49+.08*i,.78+.08*i),K)
            with tx(0,-259,p(t,.71,1.09),-4+sin(t*2)*4):
                oval(0,0,254,128,K)
                pic('sofa',0,0,382)
            if t>.91:tag('СЕГОДНЯ',24,302,345,54,R,P,3,p(t,.91,1.24))
    # Two independent pieces of paper line up on the same object.
    if t>2.65:
        k=r(t,2.65,3.52)
        with tx(540,758,.86+.18*u(t,3.4,5.9),0):
            for j in (-1,1):
                ang=j*(13-13*u(t,3.42,4.68))
                y=j*(721*(1-k)+239*(1-u(t,4.12,4.84)))
                with tx(j*(450*(1-k)+104*(1-u(t,3.55,4.81))),y,1,ang):
                    box(-330,-185,688,395,K,17,0,.34,12)
                    box(-345,-196,690,392,P,15)
                    pic('sofa',0,39,478)
                    text('РАЗГОВОР' if j<0 else 'РЕКЛАМА',0,-128,39,K,'B')
            if t>4.67:
                h=p(t,4.67,5.05)
                ring(0,18,399,233,r(t,4.67,5.15),Y,9,-9)
                star(288,-185,128*h,R,15,.79,t/4)
                text('!',288,-184,137*h,P,'B')
                for k in range(8):
                    ang=k*pi/4
                    with tx(0,0,1,degrees(ang)):
                        line(438,0,438+73*h,0,P,5)
    flash(t,.6)
def mic(t):
    base('cream',t)
    halftone(454,774,1501,R,28,.26)
    if t<3.85:
        # Conveyor belt: browsing signals coalesce into an ad.
        with tx(540-1190*ei((t-3.29)/.58),744,1,-7+6*r(t,0,2.9)):
            box(-880,-116,1759,250,K,35)
            for k in range(32):
                x=(k*62+250*t)%1984-990
                for yy in (-96,98):box(x,yy,27,17,P,3)
            for j in range(4):
                xx=(j*237+249*t)%954-953
                pic(('kitchen','renovation','building','lounge')[j],xx,0,212)
            chip(-84,0,1.21,t)
            if t>.68:
                q=p(t,.65,1.37)
                with tx(265*q,5,q,4+3*sin(t)):
                    box(-198,-226,416,476,K,18,0,.31,12)
                    box(-208,-236,416,472,wh,18)
                    text('Реклама',-168,-168,39,K,'M',310,0)
                    pic('sofa',0,-7,371)
                    box(-177,104,354,85,B,11)
                    text('Подробнее',0,147,37,P,'B')
            if t>1.96:
                v=r(t,1.96,2.6)
                pointer(481-158*v,409-272*v,1.23)
            if t<.69:wave(t,0,300,455,65,K,37)
    if t>3.13:
        q=r(t,3.13,3.74)
        with tx(550+930*(1-q),775,.9+.14*r(t,3.61,5.34),-8+4.4*sin(t*1.6)):
            dot(0,0,380,R)
            for j in range(3):
                arc(0,-25,248+(j*34+t*108)%112,-41,82,P,6)
                arc(0,-25,248+(j*34+t*108)%112,139,82,P,6)
            pic('mic',0,0,429,rot=6,shadow=11)
            if t>4.9:
                ring(0,0,388,382,r(t,4.9,5.41),K,27,-22)
                v=r(t,5.24,5.63)
                line(-277,264,-277+566*v,264-529*v,P,48)
                line(-277,264,-277+566*v,264-529*v,K,31)
    edge(t,B)
def cart(x,y,z,c):
    if z<.01:return
    with tx(x,y,z):
        lines([(-98,-70),(-69,-70),(-39,53),(78,53)],c,14)
        lines([(-59,-39),(96,-39),(76,15),(-46,15)],c,14)
        dot(-22,87,14,c);dot(67,87,14,c)
def predict(t):
    base('dark',t)
    halftone(534,763,1227,B,16,.72)
    # A model of orbiting signal nodes. The projection preserves scale and depth order.
    z=u(t,2.79,4.1)
    if t<4.2:
        with tx(540-890*ei((t-3.3)/.93),752,1+.11*sm(t/4)):
            def xyz(j,ang):
                ang+=.47*t
                x=423*cos(ang); y=411*sin(ang)
                X=x*cos(j)-.51*y*sin(j);Y=x*sin(j)+.51*y*cos(j)
                h=sin(ang)*342
                k=1350/(1350-h)
                return X*k,Y*k,k
            for front in (False,True):
                for j in range(3):
                    a=-pi-.47*t if not front else -.47*t
                    pts=[xyz(j*1.05-.41,a+pi*k/70)[:2] for k in range(71)]
                    lines(pts,L,2,.56 if front else .33)
                    for k in range(6):
                        ang=pi*k/3+t*.9+j
                        x1,y1,q=xyz(j*1.05-.41,ang)
                        if (q>=1)==front:dot(x1,y1,8*q,TE if j else Y)
                if not front:
                    m=u(t,.44,1.29)
                    chip(0,0,1.18*(1-m),t)
                    if m>.02:pic('brain',0,0,443*m,shadow=11)
            if t>1.28:
                q=seg(t,1.28,2.27)
                box(-294,-219+q*403,588,5,TE,a=1-q*.84)
            if t>1.84:
                q=p(t,1.84,2.4)
                with tx(178,140,q,-7):
                    dot(0,0,141,R);cart(0,0,.89,P)
    if t>3.28:
        e=r(t,3.28,4.0)
        with tx(533+1273*(1-e),780,1,-5+4*u(t,3.4,7.31)):
            # An advert is marked on the time line before the thought arrives.
            arrow(-460,0,466,0,P,5,1,31)
            for j in range(18):
                x=-424+48*j
                line(x,4,x,24 if j%3==0 else 15,P,3,.77)
            v=u(t,4.06,6.31)
            xx=linear(-278,258,v)
            dot(xx,0,26,TE,a=.43,blur=14)
            dot(xx,0,14,TE)
            line(-279,0,xx,0,TE,8)
            line(-279,-4,-279,-121,R,5)
            dot(-279,0,16,R)
            with tx(-255,-246,1,1):
                box(-202,-137,409,272,P,12)
                pic('sofa',0,-12,339)
                text('РЕКЛАМА',0,87,36,K,'B')
            if t>4.84:
                v=p(t,4.84,5.49)
                with tx(220,210,v,6):
                    pic('brain',0,0,349)
                    if t>5.65:tag('МЫСЛЬ',6,108,264,44,B,P,-4,p(t,5.65,5.99))
            if t>5.2:
                line(258,0,258,94*r(t,5.2,5.57),P,4)
                dot(258,0,14,TE)
            if t>6.00:
                ring(-259,-246,232,174,r(t,6.02,6.54),Y,7,-4)
                arc(255,0,58,-90,360*eo((t-6.12)/.51),TE,4)
    if t<.26:flash(t,.62)
def question(t):
    base('cream',t)
    halftone(512,749,1397,B,25,.33)
    with tx(540,759,.93+.098*u(t,0,3.67),-7+10*u(t,0,5.49)):
        q=p(t,-.12,.47)
        with tx(0,0,q):
            dot(0,0,361,B)
            for j in range(19):
                a=j*2*pi/19+.29*t
                x,y=cos(a),sin(a)
                line(388*x,388*y,(411+23*cos(t*5+j))*x,(411+23*cos(t*5+j))*y,B,6)
        kk=u(t,2.58,3.55)
        if kk<1:
            with tx(0,-28,1-kk,7-8*t/4):
                pic('friend1',-187,121,417,rot=3,shadow=10)
                pic('friend2',204,118,418,rot=-4,shadow=12)
                if t>.33:
                    with tx(-118,-177,p(t,.32,.72),-4):
                        box(-181,-88,365,176,P,79)
                        poly([(-90,76),(-133,133),(-9,69)],P)
                        for j in range(3):
                            dot(-67+63*j,-3-11*sin(8*t-j),20,R)
                if t>1.01:
                    with tx(154,-94,p(t,1.01,1.43),7):
                        box(-131,-71,262,142,Y,61)
                        poly([(84,61),(110,105),(34,58)],Y)
                        text('?',0,-3,112,K,'S')
        if kk>.01:
            with tx(0,-32,kk,-11+7*kk):
                text('?',0,-45,603,P,'S',589)
                with tx(30,155,1,1):
                    pic('sofa',0,0,474,rot=1,shadow=13)
                    ring(0,7,256,134,r(t,3.39,3.88),Y,9,-4)
            if t>3.55:
                star(281,-206,p(t,3.55,3.95)*114,R,13,.75,.49*t)
                text('!',281,-207,125*p(t,3.55,3.95),P,'D')
    if t>3.72:
        # Prompt stylised as an empty comment field
        with tx(540,1531,p(t,3.72,4.09),0):
            box(-298,-46,596,96,K,49)
            text('Твой ответ',-231,0,39,P,'M',364,0)
            if sin(t*9)>0:line(15,-24,15,24,P,3)
            dot(244,2,35,R)
            arrow(226,2,262,2,P,4,1,13)
    edge(t,K)

