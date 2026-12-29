from edit import *
import numpy as np, skia as sk, cv2, random, os
from math import *
from contextlib import contextmanager
from functools import lru_cache
os.chdir(base)
cv2.setNumThreads(3)
W,H=1080,1920
K=0xff0a071b;R=0xffff5369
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
faces={k:sk.Typeface.MakeFromFile(v) for k,v in {'D':'../scene9/head.ttf','B':'../scene9/bold.ttf','M':'../scene9/mid.ttf','I':'C:/Windows/Fonts/georgiai.ttf','S':'C:/Windows/Fonts/georgiab.ttf','C':'C:/Windows/Fonts/consolab.ttf'}.items()}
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
@contextmanager
def stage(surface):
    global C
    prev=C if 'C' in globals() else None
    C=surface.getCanvas()
    try:yield C
    finally:C=prev
images={}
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



# Live footage and compositing. All positions are in the 1080 x 1920 delivery space.
ink=0xff121523
off=0xfff5f2ea
blue=0xff133bfd
cyan=0xff9ec8ff
verm=0xffff663e
salmon=0xffff966b
mint=0xff81ffcd
pale=0xffdaeeff
faces.update({k:sk.Typeface.MakeFromFile('C:/Windows/Fonts/'+v+'.ttf') for k,v in {'A':'arialbd','L':'segoeuil','N':'segoeui','E':'segoeuib','T':'timesi','Z':'georgiaz','F':'georgia','U':'ARIALNB'}.items()})
assert all(faces.values())
art=sk.Image.open('cutouts.png')
for key,(x,y,w,h) in {'srv':(4,166,616,318),'pc':(627,73,612,470),'de':(0,636,599,595),'ru':(628,648,626,583)}.items():
    images[key]=art.makeSubset(sk.IRect.MakeXYWH(x,y,w,h)).withDefaultMipmaps()
actor_code="""
uniform shader src;
uniform shader msk;
uniform float4 lens;
uniform float4 lights;
uniform float4 pal;
float3 look(float2 uv){return src.eval(uv).rgb;}
half4 main(float2 p){
    float2 off=p-float2(540.,lens.y);
    float2 uv=off/lens.x+float2(lens.z,700.);
    float a=msk.eval(uv*.5).r;
    float3 col=look(uv);
    if(lens.w>.00002){
        for(int i=1;i<=5;i++){
            float2 d=off*lens.w*(float(i)/5.);
            col+=look(uv+d)+look(uv-d);
        }
        col*=1./11.;
    }
    float2 q=p/float2(1080.,1920.);
    float2 v=(q-.5)*float2(1.34,1.58);
    float dist=dot(v,v);
    float3 c=(col-.28)*1.045+.28;
    float luma=dot(c,float3(.215,.71,.075));
    c=mix(luma.xxx,c,.91);
    float3 bg=mix(luma.xxx,c,.70)*float3(.71,.81,.94)+float3(.001,.013,.024);
    float face=1.-smoothstep(.15,.83,length((uv-float2(537.,701.))/float2(533.,552.)));
    float3 fg=c*float3(1.028,1.028,1.057)+float3(.004,.012,.021);
    fg+=face*float3(.022,.018,.016);
    fg*=1.+face*.041;
    float m=max(smoothstep(.03,.94,a),smoothstep(1020.,1450.,uv.y));
    c=mix(bg*lights.x,fg,m);
    c*=1.-.39*smoothstep(.2,1.15,dist);
    c*=1.-.55*smoothstep(.69,1.02,q.y);
    float chest=1.-smoothstep(.038,.188,abs(q.y-.635));
    c*=1.-chest*lights.y;
    c+=lights.z*float3(.025,.107,.32)*(1.-m)*exp(-6.*dot(v,v));
    c=mix(c,float3(1.,.992,.98),lights.w*(.14+.86*m));
    c+=pal.x*float3(.65,.23,.09)*exp(-distance(q,float2(pal.y,.55))*3.);
    return half4(c,1.);
}"""
def camera(s,i):
    t=i/30;d=s.d;name=s.id
    z,x,y=1.09,540,650
    blur,fl,lit,shade,tint,flare=0,0,1,.28,0,0
    if name=='ask':
        z=1.355-.31*r(t,0,.53)+.057*u(t,.35,1.57)+.232*r(t,1.58,1.96)+.058*u(t,2.2,d)
        fl=.71*(1-r(t,0,.153))
        blur=.028*(1-r(t,0,.23))+.014*exp(-((t-1.65)/.094)**2)
        flare=.67*exp(-((t-.97)/.348)**2)
        tint=.52*u(t,.35,.92)
        y=682-90*u(t,1.6,2.25)
    if name=='vpn':
        z=1.015+.05*u(t,0,1.33)+.281*r(t,1.23,1.57)
        x=541+13*u(t,.5,1.52)
        y=711-115*r(t,1.22,1.61)
        tint=.95*(1-u(t,1.18,1.38))
        lit=.75
        blur=.026*exp(-((t-1.32)/.083)**2)
    if name=='only':
        z=1.18+.1*t-.245*r(t,.81,1.19);y=617+75*r(t,.84,1.14)
        tint=.51
    if name=='what':
        if t<1.133:
            z=1.49-.221*r(t,0,.6);y=582+40*r(t,0,.5);x=561
        else:
            z=1.027+.073*u(t,1.13,2.67)+.129*r(t,2.46,2.88)
            y=663-46*u(t,2.43,2.84);x=544
    if name=='example':
        z=1.033+.07*u(t,0,d)+.205*r(t,1.42,1.8)
        x=536-18*u(t,1,1.63);y=684-67*u(t,1.42,1.8)
    if name=='remote':
        z=1.367-.297*r(t,0,.73)+.087*u(t,.83,2.14)
        x=544;y=616+51*u(t,0,.88)
    if name=='home':
        z=1.047+.066*t+.152*r(t,1.1,1.45)
        x=524;y=673-77*u(t,.7,1.44)
    if name=='return':
        z=1.312-.249*r(t,0,.83)+.057*u(t,.8,1.93)+.207*r(t,2.08,2.47)
        y=599+77*u(t,0,.63)-76*u(t,2.08,2.53)
        flare=.39*exp(-((t-1.63)/.32)**2)
    if name=='view':
        z=1.037+.121*u(t,0,1.18)+.213*r(t,1.17,1.51)
        y=672-82*u(t,1,1.59)
    if name=='help':
        z=1.296-.25*r(t,0,.85)+.096*u(t,.89,2.47)+.213*r(t,2.59,2.98)
        x=542+22*u(t,.88,2.94);y=619+62*r(t,0,.86)-90*u(t,2.61,3.10)
        tint=.64
    if name=='send':
        z=1.052+.046*u(t,.05,1.22)+.078*r(t,1.52,1.83)
        tint=.47; shade=.32; y=635
    if name=='close':
        z=1.09+.078*u(t,0,1.2)+.184*r(t,1.13,1.46)-.044*u(t,1.54,d)
        y=633-44*r(t,1.08,1.48)
        tint=.77
    if name in ['only','what','example','remote','home','view']:
        e=u(t,d-.198,d+.022)
        blur+=.03*e
        z+=.115*e
    z=max(z,(1920-y)/1220+.003,540/(540-abs(540-x))+.004)
    return (z,y,x,blur),(lit,shade,tint,fl),(flare,.05,0,0)

def filltext(txt,x,y,pt,col=wh,face='A',mw=900,a=1,softness=0,shadow=True,halo=0,tracking=0):
    if not txt or a<=0:return
    adv,w,h,mx,my=measure(txt,face,pt)
    kerning=tracking
    width=w+kerning*(len(txt)-1)
    with tx(x,y,min(1,mw/max(width,1))):
        def draw(yy,c,op,b):
            px=-mx-kerning*(len(txt)-1)*.5
            f=font(face,pt)
            pn=pen(c,0,op,b)
            if kerning:
                for ch in txt:
                    C.drawSimpleText(ch,px,yy-my,f,pn)
                    px+=measure(ch,face,pt)[0]+kerning
            else:C.drawSimpleText(txt,px,yy-my,f,pn)
        if shadow:
            draw(6,0xff000003,a*.9,10+softness)
            draw(3,0xff000006,a*.79,3.7+softness)
        if halo:draw(0,col,a*.55,halo+softness)
        draw(0,col,a,softness)
def word(txt,x,y,at,t,pt,face='A',col=wh,mw=896,fx='up',dark=True,glow=0,tracking=-2):
    if t<at-.0001:return
    dt=t-at+.033
    b=r(dt,0,.182)
    scale=1.
    yy=0
    if fx=='up':yy=48*(1-b)
    if fx=='hit':scale=.64+.36*pop(dt/.214)
    if fx=='out':scale=1+.44*(1-b)
    if fx=='subtle':yy=18*(1-b)
    if fx=='tilt':yy=62*(1-b);scale=1-.12*(1-b)
    with tx(x,y+yy,scale,-7*(1-b) if fx=='tilt' else 0):
        filltext(txt,0,0,pt,col,face,mw,.44+.56*b,10*(1-b) if b<.95 else 0,dark,glow,tracking)
def claude(x,y,rad,angle=0,col=verm,a=1):
    # Irregular radial pen strokes.
    with tx(x,y,rad/100,angle):
        for j,(reach,thick) in enumerate([(93,11),(97,14),(83,14),(87,12),(104,14),(89,16),(105,10),(91,15),(96,13),(88,13),(101,14),(87,16),(96,12),(91,12),(101,13),(88,12),(91,15),(87,12),(97,10),(86,12),(96,16),(91,13)]):
            with tx(0,0,1,j*360/22+3.1*sin(j*4)):
                poly([(-13,-12),(reach-4,-thick/2),(reach,thick*.28),(reach-4,thick*.57),(-6,13)],col,a)
def cursor(x,y,z=1,ang=-9,black=True):
    with tx(x,y,z,ang):
        pts=[(0,0),(3,81),(24,63),(39,96),(55,88),(39,56),(67,53)]
        lines(pts,wh if black else ink,8,1,True);poly(pts,ink if black else wh)
def high(txt,x,y,t,at,pt=96,face='A',mw=842,bg=blue,col=wh,ang=-2,marker=False):
    if t<at-.001:return
    w=min(mw,measure(txt,face,pt)[1])
    h=measure(txt,face,pt)[2]*min(1,mw/measure(txt,face,pt)[1])+38
    dt=t-at+.035
    b=r(dt,0,.194)
    with tx(x,y+22*(1-b),.93+.07*p(dt,0,.24),ang):
        if marker:
            box(-w/2-17,-h/2,(w+34)*b,h,bg,1,0,.20)
            for k,yy in enumerate([-1,1]):
                xx=-w/2-18+(w+36)*b*k
                line(xx,-h/2,xx,h/2,bg,5)
                dot(xx,yy*h/2,11,bg)
        else:
            box(-w/2-24,-h/2,(w+48)*(.91+.09*b),h,bg,4,0,.43+.57*b)
        filltext(txt,0,0,pt,col,face,mw,(.39+.61*b),7*(1-b),False,0,-2.5)
def behind(s,i,mask):
    name=s.id;t=i/30
    if name!='vpn' or t<.41 or t>1.55:return
    z,yy,xx,_=camera(s,i)[0]
    q=r(t,.415,.68); end=u(t,1.23,1.56)
    with tx():
        C.saveLayer(rect(0,0,1080,795),None)
        with tx(540,335+223*(1-q)-290*end,1.21-.21*q,-5*(1-q)):
            filltext('VPN',0,0,462,wh,'A',982,1-end,8*(1-q),True,27,-28)
            if t>1.07:
                a=r(t,1.07,1.28)
                line(-489,127,-489+972*a,127-223*a,verm,38,1-end)
        m=sk.Image.fromarray(mask,colorType=sk.ColorType.kAlpha_8_ColorType)
        pa=sk.Paint(BlendMode=sk.BlendMode.kDstOut)
        C.drawImageRect(m,rect(540-xx*z,yy-700*z,1080*z,1920*z),sk.SamplingOptions(sk.FilterMode.kLinear),pa)
        C.restore()

def captions(s,i):
    t=i/30
    ticks,k,ls,end=s.cue(i)
    a=[t1/30 for t1 in ticks]
    x=530
    y=1190
    def st(j,Y,sz=98,face='A',color=wh,fx='up',width=848,track=-3,glow=0,x0=x):
        word(ls[j],x0,Y,a[j],t,sz,face,color,width,fx,True,glow,track)
    def plate(j,Y,sz=101,ang=-2):
        high(ls[j],x,Y,t,a[j],sz,'A',785,blue,wh,ang)
    def phrase(j,Y,sz=103,color=wh,face='A',mw=825,fx='up',glow=0):
        m=max(q for q in range(j+1) if t>=a[q]-.001)
        word(' '.join(ls[:m+1]),x,Y,a[m],t,sz,face,color,mw,fx,True,glow,-3)
    if k=='intro':
        if t<a[1]:
            st(0,1164,152,'E',wh,'out',830,-5,18)
        elif t<a[2]:
            word('Как',348,1106,.358,t,73,'L',wh,286,'subtle',True,6,-3)
            word('РАБОТАТЬ',x,1207,a[1],t,146,'A',wh,768,'out',True,17,-8)
        else:
            q=r(t,a[2],a[2]+.22)
            word('Как работать',x,1118,a[2],t,72,'N',wh,714,'subtle',True,8,-2)
            with tx(x,1262,.86+.14*p(t,a[2]-.03,a[2]+.27)):
                filltext('с',-353,8,90,wh,'N',117,1,0,True,3)
                dot(-221,0,72,verm,0,.26,41)
                claude(-221,0,87,-76*(1-q)+t*5,0xffff814e)
                filltext('Claude',105,0,162,wh,'S',455,1,5*(1-q),True,8,-6)
    if k=='forbid':
        if t<a[2]:phrase(1,1190,110,wh,'A',830,'subtle',9)
        else:
            word('чтобы тебя',x,1122,a[2],t,75,'N',wh,640,'subtle')
            s1='не забанили?' if t>=a[3] else 'не'
            word(s1,x,1250,a[2],t,133,'A',wh,844,'hit',True,13,-6)
            if t>a[3]:
                l=r(t,a[3],a[3]+.21)
                with tx(525,1325,1,-1.7):
                    poly([(-375,1),(-180+144*(1-l),-6),(-375+l*760,-12),(-374+763*l,2),(-375,18)],verm,l)
    if k=='vpn':
        st(0,1177,117,'A',wh,'up',797,-5,9)
    if k=='neg':
        st(0,1161,87,'L',wh,'subtle')
        st(1,1277,126,'A',salmon,'out',819,-6,16)
    if k=='only':
        if t<a[2]:phrase(1,1185,104,wh,'A',849,'up',8)
        else:word('ТОЛЬКО',x,1185,a[2],t,176,'A',wh,820,'out',True,23,-9)
    if k=='q':
        if t<a[1]:st(0,1175,107,'N',wh,'out',870,-5,6)
        else:
            st(0,1134,72,'N',wh,'up')
            st(1,1260,158,'I',cyan,'tilt',842,-5,13)
    if k=='lower':
        if len(ls)==3:
            if t<a[1]:st(0,1170,98,'A',wh,'up')
            else:
                st(0,1134,74,'N',wh,'up')
                if t<a[2]:st(1,1244,103,'A',wh,'up')
                else:
                    word(ls[1]+' '+ls[2],x,1244,a[2],t,96,'A',wh,874,'subtle',True,5,-3)
        elif len(ls)==2:
            if s.id=='help':
                st(0,1154,83,'N',wh,'subtle')
                st(1,1264,117,'A',wh,'up',796,-5,11)
            elif s.id=='home':
                if t<a[1]:st(0,1186,103,'N',wh,'up')
                else:st(1,1186,114,'A',wh,'up',861,-4,9)
            else:phrase(1,1183,108,wh,'A',819,'subtle',7)
        else:st(0,1212,107,'A',wh,'hit')
    if k=='big':
        st(0,1133,82,'N',wh,'subtle',796,-3,6)
        if s.id=='view':
            plate(1,1256,108,1)
        else:
            st(1,1252,136,'A',wh,'out',855,-6,16)
    if k=='aside':
        st(0,1182,130,'I',wh,'tilt',776,-6,9)
    if k=='blue':
        st(0,1138,84,'N',wh,'subtle',789,-3,7)
        plate(1,1291,164,-3.3)
    if k=='use':
        if t<a[1]:st(0,1192,100,'A',wh,'subtle',822,-4,8)
        else:
            st(1,1127,79,'N',wh,'subtle')
            if t>=a[2]:
                with tx(x,1268,.84+.16*p(t,a[2]-.03,a[2]+.18)):
                    claude(-252,0,80,74*r(t,a[2],a[2]+.5),0xffff7847)
                    filltext('Claude',94,0,152,wh,'S',451,1,0,True,5,-5)
    if k=='brand':st(0,1176,121,'S',wh,'out',854,-6,9)
    if k=='warm':
        if t<a[2]:phrase(1,1178,98,wh,'A',840,'subtle',6)
        else:
            word('Если тебе нужна',x,1115,a[2],t,75,'N',wh,736,'subtle')
            st(2,1245,157,'I',cyan,'tilt',863,-6,19)
    if k=='send':
        if t<a[2]:phrase(1,1157,94,wh,'A',811,'up',7)
        else:st(2,1127,84,'A',wh,'up',867,-3,4)
    if k=='final':
        if t<a[2]:phrase(1,1177,98,wh,'A',771,'up',11)
        else:
            word('и мы всё тебе',x,1111,a[2],t,78,'N',wh,810,'subtle',True,5,-3)
            st(2,1241,138,'A',wh,'hit',843,-7,14)
            z=r(t,a[2]+.035,a[2]+.38)
            path=[(146+j*763/45,1342-15*sin(j*pi/51)-j*.36) for j in range(int(46*z))]
            lines(path,0xff608fff,15)
            if t>a[2]+.39:line(863,1318,907,1319,0xff608fff,12)
    if s.id=='send':
        q=p(t,.54,.886);end1=u(t,2.38,2.65);small=u(t,1.65,1.92)
        if t>.54 and end1<1:
            with tx(535,1345+(1-q)*243+small*53+end1*91,q*(1-end1*.74-small*.19)):
                alpha=1-end1
                box(-426,-99,852,198,0xff000008,117,0,.4*alpha,25)
                box(-420,-102,840,178,wh,91,0,alpha)
                txt='VPS'[:sum(t>=j for j in [1.072,1.195,1.32])]
                if txt:
                    text(txt,-341,-12,94,ink,'A',352,0,alpha)
                else:text('Комментарий…',-346,-16,57,0xff969ba6,'N',504,0,alpha)
                if txt and t<1.589:line(-316+measure(txt,'A',94)[0],-61,-316+measure(txt,'A',94)[0],31,blue,6)
                with tx(323,-13,1-.16*exp(-((t-1.566)/.05)**2)):
                    dot(0,0,68,blue if t<1.618 else 0xff0aab79,0,alpha)
                    if t<1.618:
                        line(0,31,0,-34,wh,10,alpha)
                        lines([(-31,-3),(0,-34),(31,-3)],wh,10,alpha)
                    else:lines([(-30,-6),(-8,19),(33,-23)],wh,10,alpha)

def edge(y,fill,seed=5):
    rnd=random.Random(seed)
    pts=[(-20,1980),(-20,y)]
    for j in range(0,1106,6):
        pts.append((j,y-58*sin(.004*j+seed)-.155*j+rnd.uniform(-10,10)+6*sin(j*.056)))
    poly(pts+[(1105,1980)],fill)
def finish(s,i):
    t=i/30
    left=s.n-i
    if s.id in ['only','home','example'] and left<=5:
        edge(2040-1170*(1-left/6)**2,off,13)
    if s.id in ['server','de','ru'] and i<4:

        box(0,0,1080,1920,off,0,0,.69*(1-r(t,0,.134)))
    if s.id in ['what','remote','return','help','view','close','example','home'] and i<4:
        box(0,0,1080,1920,0xffd5e5ff,0,0,.18*(1-r(t,0,.14)))
    if s.id in ('split','ip','route','agent') and i<4:
        box(0,0,1080,1920,blue,0,0,.24*(1-r(t,0,.132)))

# Mixed-media inserts. Geometric elements and text are drawn separately from the print cutouts.
paperFX=sk.RuntimeEffect.MakeForShader("""
uniform float4 a;
float hash(float2 p){return fract(52.982*fract(dot(p,float2(.06711056,.00583715))))-.5;}
half4 main(float2 p){
    float2 q=(p-float2(540.,920.))/float2(932.,1420.);
    float v=dot(q,q);
    float2 pg=p+floor(a.x*9.)*float2(11.,-87.);
    float n=hash(floor(pg*.72))*.059+hash(floor(pg*.195))*.035+hash(floor(p*.054))*.019;
    float2 line=sin(p*.081+sin(p.yx*.035))*.5+.5;
    float dotp=sin(.81*(p.x+p.y))*sin(.81*(p.y-p.x));
    float3 col=float3(.968,.958,.93)-v*.147+n+dotp*.013;
    if(a.y>.5) {
        float spot=exp(-5.*dot(q,q));
        col=mix(float3(.025,.027,.059),float3(.06,.17,.47),spot*a.z);
        col+=n*.76+dotp*.009;
        if(a.y>1.5)col=mix(float3(.046,.089,.784),float3(.158,.37,1.),spot)+n*.7;
    }
    return half4(col,1.);
}""")
def paper(t,mode=0,grid=0,bright=1):
    b=sk.RuntimeShaderBuilder(paperFX)
    b.setUniform('a',[float(t),float(mode),float(bright),0.])
    q=sk.Paint()
    q.setShader(b.makeShader())
    C.drawRect(rect(0,0,W,H),q)
    if grid>0:
        c=ink if not mode else wh
        for j in range(-18,20):
            l=(j*100+t*24)
            y=(j*100+t*13)
            line(l,0,l,1920,c,1,grid*.13)
            line(0,y,1080,y,c,1,grid*.13)
            if j%3==0:
                for k in range(-1,23,3):cross(l,k*100+t*13,9,c,grid*.32)
def reg(x,y,c,op=1):
    line(x-21,y,x+21,y,c,2,op);line(x,y-21,x,y+21,c,2,op)
    dot(x,y,13,c,2,op)
def rings(x,y,R,t,c,alpha=1,ct=5):
    for j in range(ct):
        k=(t*.33+j/ct)%1
        dot(x,y,R*k,c,2,alpha*(1-k))
def rule(x,y,radius,thick,ang,c,frac,alpha=1):
    with tx(x,y,1,ang):
        xx=radius
        line(-xx,0,-xx+xx*2*frac,0,c,thick,alpha)
def discs(x,y,R,t,col,gridcol):
    dot(x,y,R,col)
    with tx(x,y,1,13*t):
        for j in range(13):
            r1=R*(1.025+.021*j)
            arc(0,0,r1,35+j*6,130+j*7,gridcol,1.8,.46)
def cutserver(s,i,t,at):
    paper(t,0,.4)
    t2=at[-1] if len(at)>1 else 1.4
    jump=u(t,1.96,2.2); zoom=1+.09*t-.15*jump
    with tx(540,744+24*cos(1.7*t)-57*jump,zoom,-8+6*r(t,0,.92)+3.6*jump):
        rings(0,0,735,t*.61,blue,.48,6)
        disks=p(t,-.04,.46)
        discs(0,0,300*disks,t,blue,blue)
        for j in [-1,1]:
            pathd((-416,j*222),(416,j*222),ink,21,r(t,.03,.62),2)
            reg(-416,j*222,ink)
            reg(416,j*222,ink)
        x=689*(1-r(t,-.025,.48))
        with tx(x,116*(1-p(t,-.06,.53)),.76+.24*p(t,-.04,.61),14*(1-r(t,0,.62))):
            pic('srv',0,0,801,shadow=25)
            for k in range(4):
                if sin(t*26+k*1.73)>.04:dot(-282,-6+k*33,4,mint)
    if len(at)>1:
        word('виртуальный',540,1170,at[0],t,112,'A',ink,822,'out',False,0,-6)
        word('приватный',540,1294,at[1],t,134,'I',blue,740,'tilt',False,0,-6)
        if t>=at[2]:
            high('сервер',540,1432,t,at[2],115,'A',740,blue,ink,0,True)
            cursor(912-87*r(t,at[2],at[2]+.32),1584-128*r(t,at[2],at[2]+.32),.93)
    else:
        with tx(540,1259,1+.32*(1-r(t,2,2.22)),-4.2):
            box(-371,-168,742*r(t,1.96,2.17),336,blue)
            filltext('VPS',0,0,344,wh,'A',622,1,(1-r(t,2,2.14))*17,False,0,-21)
            for x in [-1,1]:
                for y in [-1,1]:box(x*371-8,y*168-8,16,16,blue)
        cursor(870+343*u(t,2.03,2.56),1383+246*u(t,2.03,2.56),1.1)

def mach(x,y,z,theta,angle,num,opened,t,lit=1):
    # Project the six faces of a rack in a parallel camera.
    with tx(x,y,z):
        w,d,h=608,322,83
        def at(X,Y,Z=0):
            return ((X*cos(theta)-Y*sin(theta)),(X*sin(theta)+Y*cos(theta))*sin(angle)-Z*cos(angle))
        front=[at(-w/2,d/2,h/2),at(w/2,d/2,h/2),at(w/2,d/2,-h/2),at(-w/2,d/2,-h/2)]
        top=[at(-w/2,-d/2,h/2),at(w/2,-d/2,h/2),front[1],front[0]]
        side=[top[0],front[0],front[-1],at(-w/2,-d/2,-h/2)] if theta<0 else [top[1],front[1],front[2],at(w/2,-d/2,-h/2)]
        def panel(pts,c):
            poly(pts,c);lines(pts,0xffb7d4ff,2,.87,True)
        panel(top,[0xff2044da,0xff253aa3,0xff1d2b63][num])
        for yy in range(-150,159,18):lines([at(-302,yy,42),at(302,yy,42)],pale,1.3,.24)
        for xx in range(-290,299,23):lines([at(xx,-160,42),at(xx,160,42)],cyan,1,.29)
        panel(side,0xff122567);panel(front,0xff090e22)
        with tx(*at(0,d/2),1,0):
            C.concat(sk.Matrix.MakeAll(cos(theta),0,0,sin(theta)*sin(angle),cos(angle),0,0,0,1))
            for j in range(24):
                line(-267+j*11,-17,-267+j*11,17,0xff6694ff,4,.87)
            for j in range(3):
                lit=mint if sin(t*19+num*5+j*3)>.02 else 0xff254583
                dot(262-j*18,0,5,lit)
                dot(262-j*18,0,9,lit,0,.62,9)
            text('VM 0'+str(num+1),119,-1,42,wh,'C',163,.5,opened)
def split(s,i,t,at):
    paper(t,1,.62)
    open1=u(t,.75,1.86)
    with tx(540,772-89*open1+34*sin(t*1.1),1.22-.232*r(t,0,.78)+.07*u(t,1.48,3.04)):
        for j in range(5):oval(0,40,358+66*j,134+31*j,cyan,2,.36-j*.055)
        angle=.36+.14*r(t,.86,2.1)
        theta=-.57+.91*u(t,-.6,3.8)
        if open1>.02:
            for x1 in [-204,204]:
                for y1 in [-95,95]:
                    X=x1*cos(theta)-y1*sin(theta);Y=(x1*sin(theta)+y1*cos(theta))*sin(angle)
                    pathd((X,Y-260*open1),(X,Y+260*open1),mint,21,1,3)
        for j in [2,1,0]:
            off1=p(t,.82+.125*j,1.68+.125*j)
            h=(j-1)*(83*cos(angle)+206*off1)
            mach(0,h,1,theta,angle,j,r(t,1.31+j*.19,1.56+j*.19),t)
    if len(at)==3 and i<s.c[1][0][0]:
        word('который' if t<at[1] else 'который был',540,1212,at[0],t,89,'N',wh,830,'subtle',True,6,-3)
        word('разделён',540,1345,at[2],t,140,'A',wh,871,'out',True,14,-7)
    else:
        word('на несколько',540,1247,at[0],t,84,'N',wh,814,'up',True,6,-2)
        word('виртуальных',540,1366,at[1],t,120,'A',wh,844,'up',True,12,-5)
        word('машин.',540,1480,at[2],t,129,'I',cyan,796,'tilt',True,8,-5)
def country(s,i,t,at):
    de=s.id=='de'
    col=verm if de else blue
    paper(t,0,.12)
    speed=r(t,0,.5)
    z=1.16-.17*speed+.09*t
    with tx(540,970,z,1.4-2.7*speed):
        rings(0,-45,905,t,col,.39,6)
        dot(-25,-39,407*p(t,-.086,.49),col)
        for j in [-1,1]:
            reg(j*425,-393,ink,.68)
            reg(j*425,423,ink,.68)
        pathd((-479,0),(479,0),wh,19,.98,2.7)
        pathd((0,-473),(0,477),wh,19,.99,2.7)
        scale=1+.09*t
        with tx(0,0,scale):
            imgw=1109 if de else 1081
            imh=imgw*images[s.id].height()/images[s.id].width()
            with tx(0,0,1,1.65):
                pic(s.id,-43+74*t,490-imh*.5+560*(1-r(t,0,.42)),imgw)
    edge(1460,off,3)
    # Flying label and print registration marks.
    with tx(535+175*(1-speed),476+23*t,1,-4+1.23*t):
        word('где-то',-142,-147,at[0],t,102,'T',ink,625,'tilt',False,0,-3)
        high('в Германии.' if de else 'в России,',0,4,t,at[1],126,'A',803,ink,wh,0)
    with tx(222+88*t,1406,1,-10):
        if t>=at[1]:
            q=p(t,at[1],at[1]+.186)
            with tx(0,0,q):
                box(-95,-48,190,96,wh,0,0,1)
                for j,color in enumerate([0xff161616,0xffdc2026,0xffffbf2a] if de else [wh,0xff063df1,0xffea3723]):
                    box(-82,-35+j*24,164,24,color)
                box(-95,-48,190,96,ink,0,2)

def earthXY(lon,lat):
    return (27*(lon-25.5),-27*180/pi*log(tan(pi/4+lat*pi/360)/tan(pi/4+54.2*pi/360)))
de=earthXY(13.4,52.52)
ru=earthXY(37.61,55.75)
@lru_cache(None)
def physmap():
    data=json.load(open(base/'land.geojson','r',encoding='utf8'))
    path=sk.Path()
    for feature in data['features']:
        g=feature['geometry']
        for poly0 in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
            for coords in poly0:
                if not any(-30<x<80 and 19<y<79 for x,y in coords):continue
                pts=np.array([earthXY(a,min(86,b)) for a,b in coords],dtype='f')
                pts=cv2.approxPolyDP(pts,.41,True).reshape(-1,2)
                path.addPoly([sk.Point(float(x),float(y)) for x,y in pts],True)
    return path
def geo(t):
    path=physmap()
    C.drawPath(path,pen(ink,15,.36,9))
    C.drawPath(path,pen(0xffe6e5db))
    C.drawPath(path,pen(0xff4056ae,1.8))
    # Small printed graticule and dots.
    C.save()
    C.clipPath(path,True)
    q=sk.Paint()
    q.setShader(sk.RuntimeShaderBuilder(dots).makeShader())
    C.drawRect(rect(-1790,-1960,3580,3930),q)
    for lon in range(-20,75,5):
        x,_=earthXY(lon,54)
        line(x,-1760,x,1760,0xff435087,1.4,.28)
    for lat in range(20,83,5):
        _,y=earthXY(25,lat)
        line(-1770,y,1770,y,0xff435087,1.4,.28)
    C.restore()
dots=sk.RuntimeEffect.MakeForShader("""
half4 main(float2 p){
    float s=sin(p.x*.716)*sin(p.y*.716);
    float d=.18*smoothstep(.55,.97,s);
    return half4(.12*d,.16*d,.25*d,d);
}""")
def citypin(pos,tx1,t0,t,c,pc=False):
    a=p(t,t0-.08,t0+.38)
    if a<.02:return
    with tx(*pos,a,15):
        rings(0,0,131,t-t0,c,.76,3)
        dot(0,0,28,c,0,.54,20)
        dot(0,0,18,wh,10)
        dot(0,0,15,c)
        if pc:
            pic('pc',4,-146+6*sin(3*t),235,shadow=9)
            x=43;y=-175+6*sin(3*t)
            for k in range(2):arc(x,y,14+k*11,-157,126,wh,4)
            dot(x,y,4,wh)
        else:
            pic('srv',0,-128+7*sin(3*t),272,shadow=11)
        w=measure(tx1,'A',51)[1]+47
        box(-w*.5,38,w,77,ink,3)
        filltext(tx1,0,76,51,wh,'A',360,1,0,False,0,-1)
def route(s,i,t,at):
    paper(t,2,1.0)
    q=u(t,.1,1.46);end=u(t,2.88,3.8)
    z=1.86-.93*q+.47*end
    rot=-15
    with tx(540-271*(1-q)+371*end,876+297*(1-q)-167*end,z,rot):
        geo(t)
        start=ru; finish=de
        frac=cl((t-.97)/1.07)
        frac=sm(frac)
        def arch(q):
            a,b=start;c,d=finish
            return linear(a,c,q),linear(b,d,q)-179*sin(pi*q)
        n=100
        for j in range(0,n,3):
            lines([arch(j/n),arch((j+1.4)/n)],ink,3,.43)
        points=[arch(k/n) for k in range(round(frac*n)+1)]
        lines(points,wh,21,.93)
        lines(points,verm,13)
        for j in range(3):
            h=((t*.72+j/3)%1)
            if h<frac:
                dot(*arch(h),11,ink)
                dot(*arch(h),6,wh)
        if 0<frac<1:
            u0=arch(frac);u1=arch(frac+.006)
            with tx(*u0,1,degrees(atan2(u1[1]-u0[1],u1[0]-u0[0]))):
                poly([(44,0),(-24,22),(-11,0),(-24,-22)],verm)
        citypin(ru,'Россия',-.06,t,blue,True)
        citypin(de,'Германия',1.22,t,verm)
    with tx(530,1337):
        if i<s.c[1][0][0]:
            high('ты можешь' if t<at[1] else 'ты можешь виртуально',0,-60,t,at[0],76,'A',835,ink,wh,-1)
            high('подключаться',0,62,t,at[2],115,'A',822,blue,wh,1.2)
        elif i<s.c[2][0][0]:
            high('к своей' if t<at[1] else 'к своей виртуальной',0,-60,t,at[0],83,'A',840,ink,wh,-1)
            high('машине',0,64,t,at[2],118,'A',745,blue,wh,1.2)
        else:
            high('в Германии',0,0,t,at[0],121,'A',821,ink,wh,-2)
def artwork(s,i):
    a,k,line,b=s.cue(i)
    functions={'server':cutserver,'split':split,'de':country,'ru':country,'route':route}
    if s.id=='agent':func=ai
    elif s.id=='ip':func=address
    else:func=functions[s.id]
    func(s,i,i/30,[q/30 for q in a])

def ai(s,i,t,at):
    paper(t,1,.28,.46)
    center=757
    opening=r(t,-.08,.54)
    ignition=u(t,.7,1.22)
    emerge=u(t,1.8,2.4)
    reveal=u(t,2.67,3.028)
    spin=22*t+70*emerge
    with tx(540,center+reveal*83,(.57+.43*opening)*(1-.18*reveal)):
        halo=(.45+.32*ignition)+.17*emerge
        dot(0,0,222,blue,0,halo*(1-emerge),119)
        dot(0,0,193,verm,0,halo*emerge,158)
        for k in range(3):
            rr=304+k*51+27*sin(t*2+k)
            arc(0,0,rr,k*209+spin,171+40*sin(t),wh,1.65,.24*(1-reveal))
            ang=radians(k*209+spin)
            dot(rr*cos(ang),rr*sin(ang),6,wh,0,.85*(1-reveal))
        # A rotating cage made of independently offset circular harmonics.
        q=np.linspace(0,2*pi,157)
        fadeout=1-u(t,2.28,2.85)
        if fadeout>0:
            with tx(0,0,1-.80*emerge,spin):
                for k in range(79):
                    phase=k/79*2*pi
                    b=phase+1.35*t
                    tilt=.39+.66*sin(phase+.42*t)
                    radius=(285+35*np.sin(q*3.0+2.01*t+phase)+37*np.cos(5*q-t)+11*sin(phase*3))
                    xx=radius*np.cos(q)
                    yy=radius*np.sin(q)*tilt
                    ax=xx*cos(b)-yy*sin(b)
                    ay=xx*sin(b)+yy*cos(b)
                    c1=wh if k%4==0 else (0xff5dceff if k%3 else 0xff99afff)
                    if k/79<emerge:c1=0xffffbb7e
                    path=sk.Path()
                    path.addPoly([sk.Point(float(x),float(y)) for x,y in zip(ax,ay)],False)
                    C.drawPath(path,pen(c1,1.63,(.22+.22*sin(k*.83)**2)*fadeout))
                    j=int((t*37+k*31)%156)
                    dot(float(ax[j]),float(ay[j]),2.8,c1,0,fadeout)
        if emerge<1:
            with tx(0,0,1-emerge):
                for j in range(19):
                    bar=(25+116*sin(pi*j/18))*(.2+.65*abs(cos(j*.6+t*7))+ .15*sin(t*4.6))
                    line((j-9)*11,-bar*.5,(j-9)*11,bar*.5,wh,5)
        if emerge>0:
            with tx(-323*reveal,0,1):
                dot(0,0,123*emerge,verm,0,.53,87)
                claude(0,0,emerge*(238-106*reveal),162+76*(1-emerge)+27*t,0xffff875c)
        if reveal>0:
            with tx(147,0,reveal):
                filltext('Claude',0,0,213,off,'S',619,1,7*(1-reveal),True,17,-8)
    if i<s.c[1][0][0]:
        word('развернуть' if t<at[1] else 'развернуть своего',540,1210,at[0],t,94,'N',wh,807,'subtle',True,6,-3)
        word('ИИ-агента.',540,1341,at[2],t,152,'A',wh,844,'out',True,16,-7)
    else:
        word('В нашем случае' if t<at[1] else 'В нашем случае это',540,1218,at[0],t,91,'N',wh,845,'up',True,7,-4)
def eye(t):
    blink=1-.91*exp(-((t-.302)/.062)**2)-.82*exp(-((t-2.064)/.07)**2)
    with tx(0,0,1,0,blink):
        q=sk.Path()
        q.moveTo(-145,0);q.cubicTo(-40,-117,40,-117,145,0);q.cubicTo(40,117,-40,117,-145,0)
        q.close()
        C.drawPath(q,pen(wh))
        with tx(38*sin(t*4)*(1-u(t,1.45,2)),2+10*u(t,.05,.97)):
            dot(0,0,71,blue)
            for k in range(38):
                with tx(0,0,1,k*(360/38)+t*9):line(40,0,65,0,cyan,3,.68)
            dot(0,0,42,ink)
            dot(-17,-18,14,wh)
            dot(15,9,6,wh)
def address(s,i,t,at):
    paper(t,1,.64,.59)
    step=u(t,.48,1.28)
    reveal=u(t,1.82,2.61)
    with tx(540,716-167*step,1.27-.42*step):
        word('Anthropic',0,-209,0,t,96,'S',wh,723,'subtle',True,7,-4)
        rings(0,0,460,t,cyan,.38,5)
        eye(t)
    for j in [1,0,2]:
        mid=j==1
        if not mid and t<1.78: continue
        x=540+(j-1)*309*reveal
        y=950+22*sin(t*2+j)*reveal
        op=step if mid else reveal
        v=cl((t-.57)/.54) if mid else cl((t-1.83-(.13 if j==2 else 0))/.49)
        pts=[(540+(x-540)*sm(h/60),645+(y-694)*h/60) for h in range(1+round(v*60))]
        lines(pts,0xff85b0ff,3,.87)
        q=((t*1.905+.31*j)%1)
        if pts and v>0:
            xx,yy=pts[int(q*(len(pts)-1))]
            dot(xx,yy,8,wh)
            dot(xx,yy,15,0xff5795ff,0,.6,9)
        if op>.01:
            with tx(x,y,op*(1.55-.56*reveal)):
                pic('srv',0,0,268,shadow=18)
                with tx(0,118,1,-2):
                    box(-58,-34,116,68,blue,3)
                    text('IP',0,0,51,wh,'A',98)
    if i<s.c[1][0][0]:
        word('Он будет' if t<at[1] else 'Он будет видеть лишь',540,1275,at[0],t,93,'A',wh,843,'up',True,7,-3)
    elif i<s.c[2][0][0]:
        word('IP-адреса',540,1290,at[0],t,143,'A',wh,856,'out',True,15,-5)
    else:
        word('твоих' if t<at[1] else 'твоих виртуальных',540,1240,at[0],t,93,'N',wh,836,'subtle',True,6,-3)
        word('машин.',540,1370,at[2],t,144,'I',cyan,804,'tilt',True,13,-4)
