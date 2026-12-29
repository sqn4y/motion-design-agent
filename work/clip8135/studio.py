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
    if fx=='out':scale=1+.31*(1-b)
    if fx=='subtle':yy=18*(1-b)
    if fx=='tilt':yy=62*(1-b);scale=1-.12*(1-b)
    with tx(x,y+yy,scale,-7*(1-b) if fx=='tilt' else 0):
        filltext(txt,0,0,pt,col,face,mw,.44+.56*b,10*(1-b) if b<.95 else 0,dark,glow,tracking)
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
def edge(y,fill,seed=5):
    rnd=random.Random(seed)
    pts=[(-20,1980),(-20,y)]
    for j in range(0,1106,6):
        pts.append((j,y-58*sin(.004*j+seed)-.155*j+rnd.uniform(-10,10)+6*sin(j*.056)))
    poly(pts+[(1105,1980)],fill)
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


for key,(x,y,w,h) in {'snow':(24,72,636,530),'books':(710,24,477,620),'brain':(25,683,607,549),'pc':(686,668,530,575)}.items():
    images[key]=art.makeSubset(sk.IRect.MakeXYWH(x,y,w,h)).withDefaultMipmaps()
mint=0xff4cfab4
green=0xff007853
deep=0xff080d1a
ice=0xffabe1ff
def camera(s,i):
    assert s.id=='intro' and i<150
    t=i/30
    z=1.44-.252*r(t,0,.54)+.095*u(t,.50,1.31)-.254*r(t,1.41,1.87)+.079*u(t,1.9,2.7)+.245*r(t,2.72,3.15)-.205*r(t,3.86,4.32)+.146*u(t,4.68,5)
    x=483+47*r(t,1.24,1.67)-38*r(t,2.8,3.17)+14*r(t,3.82,4.24)
    y=557+139*r(t,1.4,1.79)-142*r(t,2.72,3.22)+38*r(t,3.92,4.38)
    z=max(z,(1920-y)/1220+.003,540/(540-abs(540-x))+.004)
    b=.028*(1-r(t,0,.18))+.018*exp(-((t-1.48)/.12)**2)+.034*u(t,4.83,5)
    return (z,y,x,b),(.76,.19,.61,.6*(1-r(t,0,.103))),(0.,.04,0,0)
def rosette(x,y,R,c=wh,ang=0):
    with tx(x,y,R/100,ang):
        for j in range(6):
            with tx(0,0,1,j*60):
                a=sk.Path()
                a.moveTo(-26,-15)
                a.lineTo(-26,-53.5)
                a.cubicTo(-26,-106,53,-106,53,-53.5)
                a.lineTo(53,0)
                a.lineTo(0,30)
                C.drawPath(a,pen(c,8))
def behind(s,i,mask):
    t=i/30
    if t<1.38 or t>2.96:return
    z,yy,xx,_=camera(s,i)[0]
    q=p(t,1.38,1.82);end=u(t,2.59,2.97)
    with tx():
        C.saveLayer(rect(0,0,1080,1000),None)
        with tx(638,350+157*(1-q)-426*end,q*(1-end*.3),-10*(1-q)):
            rings(0,12,440,t,wh,.83,4)
            dot(0,0,258,blue,0,.35,70)
            arc(0,0,241,-90,360*cl((t-1.4)/1.31),mint,11)
            filltext('5',0,-2,551,wh,'A',384,1-end,5*(1-q) if q<1 else 0,True,21)
        m=sk.Image.fromarray(mask,colorType=sk.ColorType.kAlpha_8_ColorType)
        pa=sk.Paint(BlendMode=sk.BlendMode.kDstOut)
        C.drawImageRect(m,rect(540-xx*z,yy-700*z,1080*z,1920*z),sk.SamplingOptions(sk.FilterMode.kLinear),pa)
        C.restore()
def captions(s,i):
    t=i/30
    if t<1.43:
        word('Сейчас' if t<1.1 else 'Сейчас я',532,1183,0,t,134,'A',wh,817,'out',True,15,-7)
    elif t<2.71:
        word('на' if t<1.73 else 'на 5',540,1170,1.42,t,83,'N',wh,730,'up',True,5,-3)
        word('СЕКУНД',535,1290,2.035,t,152,'A',mint,811,'out',True,14,-7)
    elif t<3.93:
        word('тебя',528,1150,2.72,t,95,'N',wh,714,'up',True,6,-3)
        word('превращу',535,1276,3.055,t,153,'A',wh,813,'hit',True,14,-7)
    else:
        with tx(529,1236,1+.38*(1-r(t,3.89,4.2))):
            filltext('в',-396,3,101,wh,'N',73,1,0,True)
            dot(-256,0,89,mint,0,.36,35)
            rosette(-256,0,97,mint,72*r(t,3.9,4.47))
            filltext('ChatGPT',133,0,152,wh,'A',575,1,0,True,10,-7)
def title(txt,y,pt=119,c=ink,face='A',w=865,x=540,alpha=1,glow=0):
    filltext(txt,x,y,pt,c,face,w,alpha,0,False,glow,-round(pt*.039))
def appear(txt,y,at,t,pt=116,c=ink,face='A',w=848,style='up',x=540,glow=0):
    word(txt,x,y,at,t,pt,face,c,w,style,False,glow,-round(pt*.04))
def one(s,i,baseY=1240,dark=True,accent=None):
    a,k,lines0,_=s.cue(i)
    t=i/30
    a=[f/30 for f in a]
    col=wh if dark else ink
    ac=accent or (mint if dark else blue)
    if len(a)==1:appear(lines0[0],baseY,a[0],t,128,col,'A',846,'hit',glow=8 if dark else 0)
    else:
        first=' '.join(l for l,st in zip(lines0[:-1],a[:-1]) if t>=st-.001)
        appear(first,baseY-52,a[0],t,86,col,'N',820,'subtle')
        appear(lines0[-1],baseY+62,a[-1],t,133,ac,'A',856,'out',glow=7 if dark else 0)
def tick(x,y,q,c=wh,w=10):
    if q<=0:return
    p=cl(q*2.7)
    line(x-30,y,x-30+p*21,y+p*22,c,w)
    if q>.37:
        l=cl((q-.37)/.63);line(x-9,y+22,x-9+l*43,y+22-l*48,c,w)
def crossmark(x,y,q,c=wh,w=10):
    if q>0:line(x-26,y-26,x-26+52*cl(2*q),y-26+52*cl(2*q),c,w)
    if q>.4:line(x+26,y-26,x+26-52*cl((q-.4)/.6),y-26+52*cl((q-.4)/.6),c,w)
def dotted(t,mode=1):
    paper(t,mode,.18,.57)
    for j in range(23):
        yy=(j*94+t*22)%2080-40
        for k in range(12):
            xx=(k*100+t*24)%1200-50
            dot(xx,yy,2.3,wh if mode else ink,0,.22)
def look(s,i,t,at,k):
    paper(t,1,.12,.17)
    q=r(t,-.024,.38);b=u(t,.59,1.01)
    rings(540,846,780,t*.71,mint,.68,5)
    with tx(540,817-129*b,(.45+.55*q)*(1-.28*b)):
        with tx(0,0,1,0,(.12+.88*q)*(1-.89*exp(-((t-.674)/.085)**2))):
            w=sk.Path();w.moveTo(-277,0);w.cubicTo(-90,-231,90,-231,277,0);w.cubicTo(90,231,-90,231,-277,0)
            C.drawPath(w,pen(off))
            with tx(-46+55*r(t,.01,.58)+70*b,21*b):
                dot(0,0,139,blue)
                for j in range(49):
                    with tx(0,0,1,360*j/49+t*13):line(66,0,126,0,ice,3,.6)
                dot(0,0,78,ink);dot(-30,-31,24,wh);dot(25,19,10,mint)
    if k=='look':
        appear('Смотри.',1182,0,t,140,wh,'I',804,'tilt',glow=13)
    else:
        with tx(540,1077+118*(1-b),.90+.10*b,-2.5):
            box(-443,-102,886,204,off,24)
            msg='Если я скажу тебе'
            v=msg[:min(len(msg),int(1+max(t-.72,0)*14))]
            wt=text(v,-388,0,87,ink,'A',734,0)
            if int(t*4)%3!=0:line(-375+wt,-44,-375+wt,44,blue,6)
            cursor(327+157*(1-b),67+87*(1-b),.89)

def artwork(s,i):
    a,k,ls,_=s.cue(i)
    assert s.id!='intro' and s.start>=150
    globals()['scene_'+s.id](s,i,i/30,[q/30 for q in a],k)
scene_look=look

def scene_winter(s,i,t,at,k):
    paper(t,0,.24)
    q=u(t,1.31,1.72)
    x=540
    with tx(x,895-183*q,1.05-.155*q+.045*t,-3.6+1.04*t):
        appear('Зимой',0-139,0,t,184,ink,'I',861,'out',0)
        appear('с неба',0,.47,t,116,ink,'N',807,'up',0)
        appear('падает',134,.81,t,126,ink,'A',570,'up',-116)
        if t>=.84:
            q1=r(t,.81,1.12)
            box(156,58,224*q1,149,blue,1,0,.16)
            for x1,j in [(155,-1),(155+224*q1,1)]:
                line(x1,58,x1,207,blue,6)
                dot(x1,132+j*76,13,blue)
            for j in range(3):dot(213+54*j,139+9*sin(7*t-j*1.22),13,blue,0,.6+.35*sin(t*9-j))
            cursor(454-86*r(t,.81,1.47),344-125*r(t,.8,1.37),.96,1)
    if k=='quiz':
        appear('Какое',1197,at[0],t,88,ink,'N',368,'up',365)
        high('слово',680,1197,t,at[1],94,'A',330,blue,wh,1.8)
        appear('ты представил?',1316,at[2],t,113,ink,'A',841)
    if k=='maybe':
        appear('Скорее всего,',1207,at[0],t,112,blue,'I',822,'out')
    for j in [-1,1]:
        reg(540+j*425,423,ink,.61);reg(540+j*425,1497,ink,.61)
def flakes(t,front=False):
    rnd=random.Random(741 if front else 19)
    for j in range(75 if front else 215):
        sz=rnd.random()
        radius=(2+sz*7) if front else (1+sz*4)
        x=(rnd.uniform(-80,1160)+sin(j+t*1.23)*41-t*46+70)%1220-70
        y=(rnd.uniform(-75,2010)+(180+170*sz)*t*(1 if front else .47)+50)%2020-50
        dot(x,y,radius,wh,0,.4+sz*.51,3.8 if front and sz>.81 else 0)
def scene_snow(s,i,t,at,k):
    paper(t,2,0)
    flakes(t)
    z=1.05+.042*t+.25*(1-r(t,0,.48))
    with tx(540,1152+224*(1-r(t,0,.46)),z):
        dot(0,-65,426,ice)
        pic('snow',0,-16,1132,rot=-2+t,shadow=18)
    edge(1676,off)
    appear('СНЕГ',464,0,t,344,wh,'A',883,'out',glow=14)
    if t>=.49:
        high('Поздравляю!',540,1358,t,.5,110,'I',824,mint,ink,-4.5)
    flakes(t,True)
def mesh(x,y,scale,t,strength=1,angle=0):
    with tx(x,y,scale,angle):
        rnd=random.Random(671)
        pts=[]
        for j in range(92):
            f=rnd.random()*2*pi
            rad=sqrt(rnd.random())
            theta=.29*t
            xx=cos(f)*rad*375+11*cos(t*2.7+j)
            yy=sin(f)*rad*302+20*sin(t+j)
            pts.append((xx,yy))
        for j,(xx,yy) in enumerate(pts):
            for h,(xp,yp) in enumerate(pts[j+1:]):
                dist=hypot(xx-xp,yy-yp)
                if dist<153:
                    line(xx,yy,xp,yp,0xff85cdff,2,cl(1-dist/165)*strength)
                    if (j+h)%8==0:
                        k=(t*.84+h*.135)%1
                        dot(linear(xx,xp,k),linear(yy,yp,k),3,mint,0,strength)
            pulse=(sin(t*3.1+j*.74)+1)*.5
            dot(xx,yy,5+5*pulse,wh if j%3 else mint,0,strength*(.41+.56*pulse))
            if pulse>.8:dot(xx,yy,11,mint,0,strength*.54,9)
def scene_thought(s,i,t,at,k):
    dotted(t)
    a=u(t,1.67,2.88)
    q=r(t,-.06,.53)
    with tx(540,786-20*t,(1.24-.31*q+.025*t),-6+2.6*t):
        rings(0,0,689,t*.63,cyan,.52,6)
        dot(0,0,339,blue,0,.78*(1-a))
        pic('brain',0,-15,738,a=1-a,shadow=14)
        if a<1:
            for j in range(6):
                xx=cos(j*1.73)*224
                yy=sin(j*1.73)*160-68
                b=r(t,j*.243+.21,j*.243+.44)
                dot(xx,yy,15*b,mint,7*(1-a))
                dot(xx,yy,41*b,blue,3,.63*(1-a))
                if j:line(xx,yy,cos((j-1)*1.73)*224,sin((j-1)*1.73)*160-68,blue,5,b*(1-a))
        mesh(0,0,.96+.17*a,t,a,8*t)
        if 0<a<1:
            line(-376,381-772*a,376,381-772*a,mint,6)
    one(s,i)
def scene_books(s,i,t,at,k):
    paper(t,0,.23)
    q=u(t,1.8,2.52)
    with tx(540,752+72*q,1.23-.39*r(t,0,.74)+.05*t-.24*q,-6+4*min(t,2.2)):
        rings(0,0,742,t,blue,.51)
        discs(0,6,346,t,blue,blue)
        for j in range(5):
            f=(j*.2+t*.58)%1
            ang=(j%2*2-1)
            with tx(ang*(154+571*f),-81-615*f+401*f*f,1-.6*f,ang*(17+110*f)):
                box(-135,-100,270,200,ink,0,0,.21,15)
                box(-135,-100,270,200,wh)
                for v in range(10):line(-103,-67+v*15,86+14*sin(v),-67+v*15,ink,2,.61)
        pic('books',-766*(1-r(t,-.06,.44)),-7+13*sin(3*t),494,shadow=26)
    if t>=1.94:
        with tx(540,398,1,2.5):
            n=int(1000000000*r(t,1.97,2.86))
            st0=f'{n:,}'.replace(',',' ')
            box(-441,-59,882,118,blue)
            title(st0,0,98,wh,'C',801,0)
    if k=='pages':
        appear('миллиарды',1223,at[0],t,133,ink,'A',849,'out')
        appear('страниц' if t<at[2] else 'страниц книг,',1346,at[1],t,119,blue,'I')
    else:one(s,i,1290,False)

def finish(s,i):
    left=s.n-i
    if s.id in ['look','thought','turn','learn','sure'] and left<=5:
        edge(2125-1475*(1-left/6)**2,off,13)
    if s.id in ['winter','books','predict','patterns','truth'] and i<4:
        box(0,0,W,H,off,a=.63*(1-r(i,0,4)))
    if s.id in ['guess','count','snow','training','build','end'] and i<4:
        box(0,0,W,H,wh,a=.42*(1-r(i,0,4)))
    if s.id=='intro' and left<4:
        box(0,0,W,H,blue,a=.21*u(i,146,150))

def newspaper(x,y,z,rot,t):
    with tx(x,y,z,rot):
        box(-347,-427,694,881,ink,0,0,.26,33)
        box(-350,-441,700,880,0xfffcfbf4)
        line(-310,-397,310,-397,ink,3)
        title('НАУКА',-327,112,ink,'S',572,0)
        line(-310,-246,310,-246,ink,6)
        line(-310,-233,310,-233,ink,2)
        box(-309,-199,384,305,ink)
        pic('brain',-115,-45,302)
        for j in range(3):
            y1=-191 if j==2 else 139
            for b in range(int((399-y1)/18)):
                w=172+8*cos(b*2.9+j)
                if b%6==5:w*=.66
                line(-307+j*210,y1+18*b,-307+j*210+w,y1+18*b,ink,6,.86)
        box(-304,112,375,5,blue)
        for j in range(2):box(104,9+18*j,174*r(t,.17,.57),12,blue,0,0,.38)
def bubble(x,y,w,txt,side=1,z=1,bg=blue,fg=wh,pt=72):
    if z<.01:return
    with tx(x,y,z):
        box(-w/2,-80,w,160,ink,68,0,.14,18)
        box(-w/2,-88,w,160,bg,68)
        tip=w/2*side
        poly([(tip-106*side,46),(tip-9*side,84),(tip-28*side,-6)],bg)
        title(txt,-9,pt,fg,'N',w-103,0)
def crt(x,y,z,rot,t,content):
    with tx(x,y,z,rot):
        pic('pc',0,0,716,shadow=18)
        with tx(-9,-125):
            clipbox(-189,-137,378,276,24)
            box(-191,-141,382,282,deep)
            content()
            for j in range(41):line(-192,j*7-139,192,j*7-139,wh,1.8,.07)
            box(-195,(t*128)%310-154,390,19,wh,0,0,.025)
def scene_sources(s,i,t,at,k):
    paper(t,0,.28)
    if k=='news':
        newspaper(540,784,.86+.13*t,-7-60*(1-r(t,0,.35)),t)
        high('статей,',545,1278,t,0,132,'I',762,blue,wh,3)
    elif k=='chat':
        with tx(540,801,1.01+.12*(t-.9),-3.1):
            bubble(-120,-173,515,'Привет!',-1,p(t,.86,1.16),ink,wh)
            bubble(105,33,506,'Привет!',1,p(t,1.01,1.38),blue,wh)
            bubble(-218,223,236,'',-1,p(t,1.35,1.64),ink,wh)
            if t>1.4:
                for j in range(3):dot(-270+j*52,213+9*sin(10*t-j),12,mint)
        high('диалогов',540,1252,t,at[0],126,'I',758,blue,wh,-1.7)
    else:
        z=r(t,1.87,2.24)
        with tx(530,757,1.21-.25*z,3-5*z):
            discs(0,0,384*z,t,blue,blue)
            def content():
                for j,row in enumerate(['def hello():','  return "Привет"','','hello()']):
                    n=round((t-1.94)*42)-13*j
                    text(row[:max(0,n)],-148,-74+44*j,32,mint if j!=1 else ice,'C',317,0)
            crt(0,-6+504*(1-z),.98,0,t,content)
        one(s,i,1283,False)
def promptCard(t,mode=0):
    # The same sentence stays on screen as the lesson moves from guessing to correction.
    q=r(t,-.12,.51)
    w=1.05-.10*q+.014*t
    a=u(t,4.87,5.51)
    with tx(540,770,w,3.8*(1-q)-1.4+.22*t):
        box(-464,-339,928,692,ink,21,0,.38,23)
        box(-464,-362,928,692,off,24)
        for j,col in enumerate((verm,0xffffc84a,green)):dot(-398+j*45,-302,13,col)
        line(-464,-246,464,-246,ink,2,.28)
        title('Зимой с неба',-105,111,ink,'I',802,0)
        title('падает',41,114,ink,'A',641,0)
        if t<3.32:
            if t>1.09:
                for j in range(3):dot(-60+j*60,205+sin(t*9-j)*10,13,blue)
            pathd((-195,267),(195,267),blue,24,r(t,.03,.69),5)
        elif t<4.96:
            high('арбуз',0,213,t,3.32,116,'A',580,blue if t<4.056 else verm,wh,0)
            if t>=4.07:
                rule(0,216,203,13,-8,ink,r(t,4.07,4.34))
                with tx(309,214,1.65):crossmark(0,0,r(t,4.11,4.4),verm,11)
        else:
            high('снег',0,213,t,4.97,113,'A',538,mint,ink,-1)
            with tx(280,216,1.65):tick(0,0,r(t,5.11,5.41),green,11)
        if t<4.08:
            cursor(460-267*u(t,1.8,3.51),452-195*u(t,2.34,3.51),1.04-.18*exp(-((t-3.45)/.055)**2),-1)
def scene_guess(s,i,t,at,k):
    paper(t,2,.44)
    rings(540,800,1020,t,wh,.38)
    promptCard(t)
    one(s,i,1331,True,wh if k=='each' else mint)
def scene_wrong(s,i,t,at,k):
    paper(t,2,.44)
    rings(540,800,1020,t+sec['guess'].d,wh,.38)
    if k!='again':
        promptCard(t+sec['guess'].d)
        if k=='wrong':
            high('Ошибся',540,1313,t,0,144,'A',782,verm,wh,-2)
        else:one(s,i,1308)
    else:
        vals=[('Солнце','светит'),('Ветер','дует'),('Дождь','идёт')]
        for j in range(3):
            start=at[j]
            if t<start:continue
            with tx(540,515+j*239+115*(1-r(t,start-.02,start+.22)),.96+.04*p(t,start,start+.24),[-3,1.7,-1][j]):
                box(-421,-93,842,186,deep,13,0,.21,14)
                box(-421,-103,842,186,off,13)
                title(vals[j][0],-12,76,ink,'I',327,-202)
                title(vals[j][1],-12,82,green,'A',306,133)
                tick(327,-9,r(t,start+.074,start+.29),green,10)
        appear('Потом'+(' ещё' if t>=at[1] else '')+(' раз.' if t>=at[2] else ''),1324,at[0],t,120,wh,'A',799,'up')
def scene_count(s,i,t,at,k):
    paper(t,1,.6,.87)
    step=cl(t/.89)
    with tx(540,815,1+.18*(1-r(t,0,.35)),0):
        for j in range(-4,5):
            n=int((1+2*step)*10**12*step)
            value=n if j==0 else (n+int((t*14+j*6)*27854131801))%9999999999999
            val=f'{value:013d}'
            txt0=val[0]+' '+' '.join(val[p:p+3] for p in (1,4,7,10))
            if j:
                filltext(txt0,0,99*j,91,ice,'C',848,(.40-.055*abs(j))*(1-.46*step),0,False,0,-1)
            else:
                box(-465,-57,930,114,blue)
                title(txt0,0,98,wh,'C',854,0)
    appear('И так',1299,at[0],t,82,wh,'N',560)
    appear('триллионы' if t<at[2] else 'триллионы раз.',1415,at[1],t,132,mint,'A',860,'hit')
def network(t,x,y,z,active=False):
    with tx(x,y,z):
        cols=[3,5,7,5,3]
        pos=[[(j-2)*184,0] for j in range(5)]
        nodes=[]
        for j,num in enumerate(cols):
            col=[]
            for n in range(num):
                col.append(((j-2)*181+12*cos(t*1.7+j),(n-(num-1)*.5)*93+14*sin(2*t+n*.6)))
            nodes.append(col)
        for j in range(4):
            q=r(t,.26*j-.15,.26*j+.4)
            for u1,pt in enumerate(nodes[j]):
                for v,pt2 in enumerate(nodes[j+1]):
                    li=1 if (v+u1)%3==0 else 0
                    end0=(linear(pt[0],pt2[0],q),linear(pt[1],pt2[1],q))
                    lines([pt,end0],ice if not li else mint,1.4+li,(.25+.28*li)*q)
                    if li and q>.94:
                        f=(t*1.33-j/5+v*.241)%1
                        dot(linear(pt[0],pt2[0],f),linear(pt[1],pt2[1],f),5.5,wh)
        for j,col in enumerate(nodes):
            for m,(xx,yy) in enumerate(col):
                q=p(t,.26*j-.23,.26*j+.15)
                c=mint if ((m==round(t*3+j)%len(col)) or active) else wh
                if c==mint:dot(xx,yy,37*q,c,0,.38,22)
                dot(xx,yy,25*q,ink)
                dot(xx,yy,21*q,c,3)
                dot(xx,yy,(9+sin(t*5+m+j)*3)*q,c)
def scene_training(s,i,t,at,k):
    dotted(t)
    with tx(540,815-31*t,.91+.079*t,-5+3*t):
        rings(0,0,670,t,cyan,.37)
        network(t,0,0,1)
    one(s,i,1300)
def scene_turn(s,i,t,at,k):
    paper(t,1,.14,.12)
    z=u(t,.98,1.4)
    for j in range(18):
        th=(j/18+t*.33)%1
        radius=60+950*th**2.5
        with tx(540,965,1,7*t+j*4):
            oval(0,0,radius,radius*(.73+.24*sin(t)),mint if j%3==0 else cyan,1.5+th,(.06+.17*z)*sin(th*pi))
    if k=='turn':
        appear('Но дальше',890,at[0],t,142,wh,'A',835,'out',glow=8)
        appear('происходит',1034,at[1],t,97,wh,'N')
    else:
        appear('самое',885,at[0],t,121,wh,'N',698,'up')
        appear('интересное.',1034,at[1],t,156,mint,'I',910,'out',glow=21)

def bird(x,y,z,theta,wing,c=ink):
    with tx(x,y,z,theta):
        w=sk.Path()
        w.moveTo(-55,-20*wing)
        w.cubicTo(-27,-34*wing,-16,-20*wing,0,-2)
        w.cubicTo(16,-23*wing,35,-34*wing,58,-23*wing)
        w.quadTo(24,-20*wing,5,7)
        w.lineTo(1,12)
        w.lineTo(-7,6)
        w.quadTo(-28,-19*wing,-55,-20*wing)
        C.drawPath(w,pen(c))
def scene_predict(s,i,t,at,k):
    paper(t,0,.24)
    a=u(t,1.71,2.52)
    with tx(540,656-12*t,1+.03*t,-2.5):
        dot(0,-38,244,blue)
        for j in range(10):
            arc(0,-38,261+14*j,47+j*6+28*t,153+7*j,blue,1.8,.55)
        for j in range(9):
            b=(j*411+192*t)%1340
            x=b-670
            y=sin(j*3.67)*193-87-53*sin(1.33*t+3.1*j)
            ac=wh if x*x+(y+38)**2<221**2 else ink
            bird(x,y,.58+.49*abs(sin(21.3*j)),5*sin(3*t+j),.4+.84*cos(9*t+j*1.94),ac)
        box(-398,145,796,147,ink,8)
        text('Птицы в небе',-358,214,74,off,'I',489,0)
        if a<.94:
            for j in range(3):dot(213+51*j,219+sin(7*t-j*1.2)*8,11,mint)
        else:title('летят',211,80,mint,'A',224,261)
        for j,val in enumerate(('плывут','летят','растут')):
            q=p(t,.41+.15*j,.67+.15*j)
            if q<=0:continue
            co=[ink,blue,ink][j];sel=(j==1)
            with tx((j-1)*286,397-(17*a if sel else -51*a),q*(1+.07*a if sel else 1-a*.97)*(1-.96*u(t,2.25,2.46) if sel else 1),[2,-2,4][j]):
                box(-131,-61,262,123,co,9,0,1-u(t,2.25,2.46) if sel else 1-a)
                title(val,0,68,wh,'A',225,0,1-u(t,2.25,2.46) if sel else 1-a)
        if t<2.31:
            cursor(412-356*r(t,.81,2.02),543-115*r(t,.89,2.03),(.94-.18*exp(-((t-2.03)/.064)**2))*(1-u(t,2.13,2.31)))
    one(s,i,1335,False)
def scene_learn(s,i,t,at,k):
    paper(t,1,.43,.63)
    z=u(t,.99,2.52)
    with tx(540,760,1+.28*z,6*t-6):
        rings(0,0,726,t,cyan,.61)
        mesh(0,0,1.07,t)
        # Tracking reticle scans along a moving diagonal through the neural pattern.
        cx=-183+348*u(t,.18,2.26);cy=-102+104*sin(t*4.28)
        with tx(cx,cy,1,-6*t):
            dot(0,0,109,blue,0,.19)
            dot(0,0,115,wh,6)
            dot(0,0,135,mint,2)
            line(85,85,191,191,wh,27)
            for j in range(4):
                with tx(0,0,1,j*90):line(107,0,149,0,mint,5)
            if z>.1:
                dot(0,0,20,mint,0,z,9)
                dot(0,0,9,wh,0,z)
    one(s,i,1324)
def scene_patterns(s,i,t,at,k):
    q=min(1.,t/4)
    if k=='words':
        paper(t,0,.33)
        with tx(543,803,1.11-.12*r(t,.03,.73),-3.5+2.99*t):
            vals=[('птица','летит'),('птицы','летят')]
            for j,(a,b) in enumerate(vals):
                yy=-154+j*255
                x=-180+(-1)**j*774*(1-r(t,j*.33-.09,j*.33+.28))
                title(a,yy,119,ink,'I',378,x)
                arrow(x+208,yy,x+295,yy,blue,6,r(t,.16+j*.25,.49+j*.25),18)
                high(b,246,yy,t,.23+j*.33,111,'A',317,blue,wh,0)
                rule(329,yy+97,56,11,-.8,verm,r(t,.65+j*.25,1.06+j*.25))
            for x1 in (-429,429):
                reg(x1,336,ink,.5);reg(x1,-382,ink,.5)
        one(s,i,1292,False)
    elif k=='math':
        paper(t,2,1)
        w=t-at[0]
        with tx(540,735,1+.07*w,0):
            a=(-307,-221);b=(-307,233);c=(298,233)
            poly([a,b,c],cyan,.19)
            for j,(X,Y) in enumerate([(a,b),(b,c),(a,c)]):
                v=r(w,j*.18-.05,j*.18+.43)
                line(*X,linear(X[0],Y[0],v),linear(X[1],Y[1],v),wh,9)
                dot(*X,15,mint)
            lines([(-307,180),(-254,180),(-254,233)],wh,5)
            for j,(num,x0,y0) in enumerate([('3',-369,8),('4',0,298),('5',40,-71)]):
                appear(num,y0,j*.15+.12,w,106,mint if j==2 else wh,'I',147,'hit',x0)
            appear('3² + 4² = 5²',-349,.52,w,98,wh,'I',792,'up',0)
        one(s,i,1312,True)
    else:
        dotted(t)
        dt=t-at[0]
        with tx(540,788,.83+.17*p(dt,0,.35),-5+2.4*dt):
            for j in range(3):
                y=-237+j*213
                caption=['Ввод','Условие','Результат'][j]
                if j==1:
                    pts=[(0,y-109),(252,y),(0,y+109),(-252,y)]
                    poly(pts,blue);lines(pts,ice,3,1,True)
                else:box(-228,y-74,456,148,wh,76)
                title(caption,y,69,wh if j==1 else ink,'A',373,0)
                if j!=2:
                    arrow(0,y+(105 if j else 75),0,y+(139 if j else 107),mint,5,1,13)
            lines([(252,-24),(364,-24),(364,-237),(228,-237)],mint,5)
            f=(dt*1.2)%1
            dot(364,-24-213*f,12,mint)
        appear('и даже'+(' принципы' if t>=at[1] else ''),1239,at[0],t,88,wh,'N',832)
        appear('программирования.',1356,at[2],t,109,mint,'A',885,'hit')

def scene_request(s,i,t,at,k):
    paper(t,0,.14)
    a=r(t,.26,1.08);entry=r(t,1.09,1.57)
    with tx(538,825-145*entry,1.22-.26*a):
        rings(0,0,657,t*.65,green,.24*(1-.8*entry))
        with tx(-305*a,0):
            dot(0,0,111,ink)
            rosette(0,0,84,mint,-75*(1-a)+14*t)
        if a>.07:
            filltext('ChatGPT',111,1,132,ink,'A',534,a,11*(1-a),False,0,-6)
    with tx(539 if entry>.14 else -2000,969+42*(1-entry),entry):
        box(-426,-148,852,316,ink,65,0,.13,24)
        box(-430,-172,860,320,wh,64)
        box(-430,-172,860,320,0xffd5dae2,64,3)
        msg='Напиши приложение'
        msg2='с таймером на 5 секунд'
        n=round(max(0,t-1.42)*25)
        text(msg[:n],-379,-92,59,ink,'N',655,0)
        if n>len(msg):
            text(msg2[:n-len(msg)],-379,-13,59,ink,'N',692,0)
        line(-372,76,-321,76,ink,5);line(-347,50,-347,102,ink,5)
        with tx(347,66,1-.23*exp(-((t-3.1)/.054)**2)):
            dot(0,0,62,ink if t<3.12 else green)
            if t<3.12:arrow(0,27,0,-29,wh,8,1,34)
            else:tick(0,0,r(t,3.09,3.21))
        cursor(573-222*r(t,2.4,3.08),299-215*r(t,2.5,3.09),.85)
    if k=='ask':
        appear('И когда ты',1220,0,t,90,ink,'N')
        appear('просишь',1322,at[1],t,128,blue,'A')
    else:
        one(s,i,1304,False)
def timer(x,y,z,t):
    with tx(x,y,z):
        box(-324,-331,648,687,ink,72,0,.44,38)
        box(-324,-344,648,688,0xff151f39,76)
        box(-324,-344,648,688,0xff476073,76,3)
        dot(0,-38,216,0xff33415d,19)
        arc(0,-38,216,-90,359*(1-t/5),mint,21)
        ang=-pi/2+2*pi*(1-t/5)
        dot(216*cos(ang),-38+216*sin(ang),19,wh)
        title('00:0'+str(max(0,5-int(t))),-42,108,wh,'C',364,0)
        box(-118,219,236,87,mint,46)
        title('Пауза',260,47,ink,'A',180,0)
def codeWindow(dt,z=1):
    with tx(540,799,z,1.6-1.5*dt):
        box(-478,-368,956,773,ink,37,0,.46,22)
        box(-478,-394,956,776,deep,38)
        for j,c in enumerate([verm,0xffffd850,mint]):dot(-415+44*j,-329,12,c)
        text('timer.js',-7,-330,47,off,'C',311)
        line(-478,-266,478,-266,wh,1.8,.24)
        rows=[('let sec = 5;',ice),('const tick = () => {',wh),('  if (sec > 0) {',mint),('    sec = sec - 1',wh),('  }',mint),('}',wh),('setInterval(tick, 1000)',cyan)]
        for j,(row,c) in enumerate(rows):
            y=-195+j*82
            text(str(j+1),-403,y,35,0xff64778e,'C',57)
            n=max(0,round((dt-.297*j)*62))
            if n>0:
                x=-329+(len(row)-len(row.lstrip()))*25
                w=text(row[:n],x,y,51,c,'C',721,0)
                if n<len(row)+2:box(x+w+12,y-23,5,49,mint)
def scene_build(s,i,t,at,k):
    paper(t,2,.55)
    q=u(t,2.32,2.83)
    with tx(-1260*q,0):
        codeWindow(t,.94+.06*u(t,.1,2.2))
    if q>0:timer(540+1148*(1-q),762,1.03,max(t-2.49,0))
    one(s,i,1314)
def scene_tokens(s,i,t,at,k):
    paper(t,1,.41,.69)
    timer(540,619,.64+.14*(1-r(t,0,.36)),t+1.24)
    with tx(542,1033,.94+.06*t,-2):
        data=[('sec',-308,200),('=',-133,97),('sec',39,202),('−',209,99),('1',344,122)]
        for j,(c,x,w) in enumerate(data):
            delay=[.01,.31,.52,.78,1.36][j]
            b=p(t,delay-.05,delay+.21)
            if j<4:
                with tx(x,0,b):
                    box(-w/2,-72,w,144,blue if j%2==0 else wh,10)
                    title(c,0,92,wh if j%2==0 else ink,'C' if j%2==0 else 'A',w-27,0)
            else:
                box(x-w/2,-72,w,144,mint,10,3)
                title('1' if t>=1.36 else '?',0,91,ink if t>=1.36 else mint,'C',88,x)
                if b>0:
                    with tx(x,0,b):
                        box(-w/2,-72,w,144,mint,10)
                        title('1',0,91,ink,'C',88,0)
        cursor(388-25*r(t,.73,1.34),219-161*r(t,.74,1.38),.88,-9,False)
    one(s,i,1330)


def milk(x,y,z,rot,t,night=True):
    with tx(x,y,z,rot):
        for j,cp in enumerate('молоко'):
            q=p(t,j*.083-.1,j*.083+.16) if night else 1
            if q<.01:continue
            th=.43+(j//2)*.48
            count=(not night and cp=='о')
            b=p(t,th,th+.22) if count else 0
            c=wh if night else ink
            with tx((j-2.5)*118,51*(1-q),q):
                if b:
                    with tx(0,0,b):
                        box(-56,-80,112,160,green,12)
                        line(0,82,0,133,green,4)
                        dot(0,151,35,green)
                        title(str(j//2+1),151,47,wh,'A',52,0)
                title(cp,0,166,wh if b>.45 else c,'A',107,0)
        if night:
            title('«',10,95,mint,'I',62,-393)
            title('»',10,95,mint,'I',62,388)
            appear('?',4,.52,t,108,mint,'I',65,'up',451)

def scene_sure(s,i,t,at,k):
    dotted(t)
    a=r(t,0,.37);b=u(t,.98,1.52)
    e=u(t,3.54,3.85);z=u(t,4.02,4.18)
    rings(540,761,1040,t,mint,.28,6)
    with tx(540,750-157*b,1.07-.15*a+.035*sin(2*t),-4.8+3*a+2*b):
        with tx(-18,-280,1,-2):
            box(-123,-37,246,74,mint,38)
            title('ПРИМЕР',0,42,ink,'A',185,0)
        text('Сколько букв «о» в слове',-16,-123,76,wh,'N',839)
        milk(-23,42,1,0,t)
    if t>=1.08:
        q=p(t,1.06,1.4)
        pulse(226,961,160,mint,t-.85)
        with tx(226,961,q,7*t):
            dot(0,0,80,ink)
            rosette(0,0,73,mint)
        with tx(619+17*z*sin(49*t)*exp(-6*max(0,t-4.12)),960,q*(1+.1*e-.06*z),-3+1.6*e-3*z):
            box(-291,-103,582,212,deep,49,0,.47,21)
            box(-289,-110,578,207,blue,49)
            if t<1.78:
                for j in range(3):dot(-56+56*j,-6+sin(t*12-j*1.6)*11,13,wh)
            else:
                ln='Точно две!'
                n=max(1,round((t-1.78)*15))
                text(ln[:n],-218,-8,95,wh,'A',441,0)
            if t>3.64:
                h=r(t,3.64,3.92)
                line(-231,47,230*h-231+230*h,47-11*h,verm,16)
            if t>=4.07:
                h=p(t,4.06,4.3)
                with tx(211,-100,1.84*h, -15):
                    dot(0,0,52,verm)
                    crossmark(0,0,r(t,4.05,4.29),ink,11)
                line(-224,20,linear(-224,224,r(t,4.08,4.22)),20-61*r(t,4.08,4.22),verm,18)
    one(s,i,1330,True,verm if k=='error' else mint)

def scene_truth(s,i,t,at,k):
    paper(t,0,.27)
    a=r(t,0,.36);b=u(t,1.5,2.1)
    with tx(540,544,1.37-.33*a+.054*t,3-4*a+.75*t):
        milk(0,0,1,0,t,False)
    with tx(543,961,1.04-.06*b):
        with tx(-212*b,0,1-.08*b,-4):
            dot(0,0,143,ink)
            title('2',0,236,wh,'A',160,0)
            if t>.26:
                with tx(100,-105,p(t,.26,.56)):
                    dot(0,0,55,verm)
                    crossmark(0,0,r(t,.29,.52),ink)
        if b>.04:
            with tx(206,0,p(t,1.72,2.14),4):
                dot(0,0,143,green)
                title('3',0,236,wh,'A',160,0)
                with tx(100,-105,p(t,1.92,2.24)):
                    dot(0,0,55,mint)
                    tick(0,0,r(t,1.98,2.2),ink)
            with tx(0,0,b):
                for yy in (-19,19):line(-43,yy,43,yy,ink,13)
                line(-26,61,-26+55*r(t,1.99,2.24),61-121*r(t,1.99,2.24),ink,13)
    if k=='seems':
        appear('Ведь',1215,0,t,76,ink,'N')
        appear('правдоподобный',1330,at[1],t,121,blue,'A',874,'hit')
        appear('ответ',1444,at[2],t,96,ink,'N')
    else:
        appear('и правильный',1281,at[0],t,118,green,'A',825,'hit')
        appear('ответ —',1405,at[1],t,104,ink,'N')

def scene_end(s,i,t,at,k):
    paper(t,2,.29,.97)
    q=u(t,.85,1.26)
    z=u(t,2.05,2.52)
    x=540+28*cos(t*2.7)*(1-q)
    y=790-206*q
    rings(540,815,1130,t*.84,wh,.53,7)
    for j in (-1,1):
        cx=x+j*(241+31*q+30*z)
        cy=y+35*j*cos(-3*t)
        b=r(t,0,.44)
        with tx(cx,cy,1.08-.17*b-.33*q+.036*sin(t*4+j),7*j+5*sin(2*t+j)):
            c=ink if j<0 else mint
            for m in range(5):arc(0,0,188+17*m,52*m+65*t*j,115,wh,2,.43)
            dot(0,0,155,c)
            title('2' if j<0 else '3',0,244,wh if j<0 else ink,'A',160,0)
    with tx(x,y,.91+.11*r(t,0,.47)+.25*p(t,.34,.61)+.15*z,-6+9*q):
        for yy in (-21,21):line(-48,yy,48,yy,wh,16)
        line(-29,67,30,-67,wh,16)
    if k=='two':
        appear('это',1130,at[0],t,103,wh,'I')
        appear('две',1291,at[1],t,197,mint,'A',760,'hit',glow=8)
    else:
        with tx(540,1111,1+.075*r(t,.98,2.08)-.11*u(t,2.42,3.42),-2+1.5*sin(t*2.5)):
            appear('совершенно',-169,at[0],t,121,wh,'I',748,'up',0)
            high('РАЗНЫЕ',0,18,t,at[1],198,'A',836,mint,ink,-1.7)
            appear('вещи.',222,at[2],t,171,wh,'I',611,'hit',0)
            if t>2.21:
                star(360,181,54*p(t,2.21,2.58),mint,9,.43,2*t)
                star(-375,228,40*p(t,2.25,2.54),wh,9,.43,-t)
        if t>=2.1:cursor(1060-217*r(t,2.07,2.52),1503-262*r(t,2.07,2.47),1.25-.25*exp(-((t-2.48)/.054)**2))
