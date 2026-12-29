from timeline import *
import numpy as np, skia as sk, cv2, random, os
from math import *
from contextlib import contextmanager
from functools import lru_cache
os.chdir(root)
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

album=sk.Image.open('album.png')
for j,key in enumerate(['VPS','Berlin','Earth','Desk']):
    x,y=j%2*627+4,j//2*627+4
    images[key]=album.makeSubset(sk.IRect.MakeXYWH(x,y,619,619)).withDefaultMipmaps()
pink=0xffff93f5; rose=0xffff26cf; sky=0xff87ecff; blue=0xff3d91ff; pale=0xffe6e5ff; lilac=0xffcfbaff; mist=0xffa8aed2
shadow=0xff060317; dblue=0xff100c31; azure=0xff3f5bff; violet=0xffb459ff; mint=0xff3bebc3; peach=0xffff875f
linear_sample=sk.SamplingOptions(sk.FilterMode.kLinear)
wall=sk.RuntimeEffect.MakeForShader("""
uniform float4 lights;
uniform float4 pal;
float pool(float2 d,float2 c,float2 w){
    float2 q=(d-c)/w;
    return exp(-dot(q,q));
}
float noise(float2 p){return fract(52.982*fract(dot(p,float2(.06711056,.00583715))))-.5;}
half4 main(float2 p) {
    float2 d=p/float2(1080.,1920.);
    float2 e=d+float2(0.,-.10*lights.w);
    float m=pool(e,float2(.42,.430),float2(.58,.42));
    float l=pool(e,float2(.02,.53),float2(.47,.32));
    float r=pool(e,float2(.97,.54),float2(.44,.33));
    float a=pool(e,float2(.485,.26),float2(.38,.25));
    float b=pool(e,float2(.39,.50),float2(.33,.31));
    float3 col=float3(.019,.011,.058)+float3(.127,.072,.237)*m;
    col+=mix(float3(.490,.033,.516),float3(.61,.158,.275),pal.x)*l*lights.x;
    col+=mix(float3(.069,.315,.548),float3(.161,.11,.5),pal.y)*r*lights.y;
    col+=mix(float3(.309,.145,.515),float3(.490,.239,.312),pal.x)*a*lights.z;
    col+=float3(.245,.266,.27)*b*(lights.x+lights.y)*.47;
    float grain=noise(floor(p*.87))*.023+noise(floor(p*.39))*.012+noise(floor(p*.154))*.006;
    col=col*(1.+grain*1.35)+grain*.41;
    col*=.99-.29*smoothstep(.72,1.14,length((d-.5)*float2(1.34,1.72)));
    return half4(col,1.);
}""")
actor_code="""
uniform shader src;
uniform shader msk;
uniform float4 lens;
uniform float4 lights;
uniform float4 pal;
float mask(float2 uv){return msk.eval(uv*.5).r;}
half4 main(float2 p) {
    float2 q=(p-float2(lens.z,lens.x))/lens.y;
    float w=538./lens.y;
    float nx=max(abs(q.x)-282.,0.);
    q.x-=sign(q.x)*(max(w-495.,0.)*pow(min(1.,nx/max(w-282.,1.)),2.));
    float2 uv=q+float2(lens.w,440.);
    float a=mask(uv);
    float b=smoothstep(1065.,1225.,uv.y);
    float al=mix(smoothstep(.050,.945,a),1.,b);
    if(al<.001)return half4(0.);
    float3 pix=src.eval(uv).rgb;
    float2 d=(uv-float2(519.,731.))/float2(228.,326.);
    float face=exp(-dot(d,d)*.78);
    float luma=dot(pix,float3(.219,.684,.097));
    float3 c=mix(luma.xxx,pix,float3(.92,.90,.83));
    c=max(float3(0.),(c-.043)*1.116);
    c*=float3(.95,.90,.975)*(.695+.39*face+.064*lights.z);
    c+=float3(.018,.014,.049)*(1.-luma);
    float3 left=mix(float3(.91,.065,.97),float3(1.,.232,.52),pal.x);
    float3 right=mix(float3(.115,.649,1.),float3(.32,.23,1.),pal.y);
    float3 spill=mix(left*lights.x,right*lights.y,smoothstep(-.66,.44,d.x));
    float edg=1.-mask(uv+float2(d.x*7.,-6.));
    float edg2=1.-mask(uv+float2(d.x*31.,-23.));
    float edg3=1.-mask(uv+float2(d.x*64.,-37.));
    float k=(.38*edg+.19*edg2+.141*edg3)*(1.-b);
    float edgeLight=pow(abs((p.x-540.)/540.),2.)*.43;
    float rim=(.42+luma)*(.042+.486*(1.-face)+edgeLight);
    c=c*(1.-.40*rim)+spill*(.61*rim+k);
    c+=float3(.21,.158,.32)*lights.z*(1.-mask(uv-float2(0.,49.)))*(1.-b)*.62;
    c*=1.-.46*smoothstep(1360.,2010.,p.y);
    return half4(clamp(c,0.,1.)*al,al);
}"""
actor=sk.RuntimeEffect.MakeForShader(actor_code)
def shader(effect,uniforms,children={}):
    b=sk.RuntimeShaderBuilder(effect)
    for k,v in uniforms.items():b.setUniform(k,[float(x) for x in v])
    for k,v in children.items():b.setChild(k,v.makeShader(samplingOptions=linear_sample))
    ink=sk.Paint()
    ink.setShader(b.makeShader())
    C.drawRect(rect(0,0,W,H),ink)
def person(src,mask,lens,lights,pal):
    x=sk.Image.fromarray(src,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType,copy=False)
    m=sk.Image.fromarray(mask,sk.ColorType.kGray_8_ColorType,sk.AlphaType.kOpaque_AlphaType,copy=False)
    shader(actor,dict(lens=lens,lights=lights,pal=pal),dict(src=x,msk=m))
def grad(x,y,w,h,colors,rad=0,st=0,diagonal=0):
    q=pen(K,st)
    q.setShader(sk.GradientShader.MakeLinear([(x,y),(x+w*diagonal,y+h)],colors))
    C.drawRoundRect(rect(x,y,w,h),rad,rad,q)
def glow(x,y,rx,ry,c,a=.60):
    if a<.005 or min(rx,ry)<2:return
    q=pen(wh)
    q.setShader(sk.GradientShader.MakeRadial((0,0),100,[sat(c,a),sat(c,a*.39),sat(c,a*.088),sat(c,0)],[0,.44,.77,1]))
    with tx(x,y,rx/100,yz=ry/100):C.drawRect(rect(-100,-100,200,200),q)
def glass(x,y,w,h,rad=57,colors=None,shade=True):
    if shade:box(x,y+14,w,h,shadow,rad,a=.66,blur=20)
    if not colors:colors=[0xf51a1133,0xf0090721,0xf20d112b]
    grad(x,y,w,h,colors,rad,diagonal=.5)
    grad(x+1.5,y+1.5,w-3,h-3,[0x80e8dcff,0x231e0c52,0x4ab6c9ff],rad-1.5,st=2.2,diagonal=.4)
def burst(x,y,rr,c,t=0):
    with tx(x,y,rr/95,t*34):
        for j in range(12):
            with tx(0,0,1,j*30+6*sin(8*j)):
                poly([(-13,5),(-8,-88+5*cos(17*j)),(6,-93+8*sin(j*4)),(11,-12),(0,14)],c)
def skip(x,y,z,c):
    with tx(x,y,z,yz=abs(z)):
        for dx in [-26,0]:
            path=sk.Path()
            path.moveTo(dx,-15);path.quadTo(dx,-21,dx+5,-18)
            path.lineTo(dx+27,-3);path.quadTo(dx+31,0,dx+26,4)
            path.lineTo(dx+5,18);path.quadTo(dx,21,dx,15);path.close()
            C.drawPath(path,pen(c))
def controls(x,y,z,c=wh,on=True):
    with tx(x,y,z):
        skip(-112,0,-1,c);skip(112,0,1,c)
        if on:
            for j in [-1,1]:box(j*14-9,-27,18,54,c,4)
        else:poly([(-14,-26),(22,0),(-14,26)],c)
def signal(x,y,z,c):
    with tx(x,y,z):
        for rr in [36,24,12]:arc(0,18,rr,224,92,c,6)
        dot(0,18,4,c)
def sun(x,y,z,c):
    with tx(x,y,z):
        dot(0,0,13,c)
        for a in range(0,360,45):
            with tx(0,0,1,a):line(20,0,28,0,c,4.7)
def speaker(x,y,z,c,v):
    with tx(x,y,z):
        poly([(-26,-10),(-16,-10),(-2,-24),(-2,24),(-16,10),(-26,10)],c)
        for j in range(3):
            arc(-5,0,14+10*j,-45,90,c,4.4,cl((v-j*.27)*6))
def lock(x,y,z,c,op=0):
    with tx(x,y,z):
        box(-19,-3,38,28,c,6)
        with tx(-24*op,-4*op):
            arc(0,-7,12,180,180,c,5)
            line(12,-7,12,2+op*5,c,5);line(-12,-7,-12,1,c,5)
        dot(0,9,3.8,K);line(0,10,0,16,K,3)
def beat(t):return exp(-((t-5.5666667)%(120/144))*8.5)
def perspective(amount=1):
    C.concat(sk.Matrix.MakeAll(1,0,0,.056*amount,1,0,.000113*amount,0,1))



def panel(t,end=False):
    # The control centre moves on a single projected plane
    h0=(1-r(t,.06,.94)) if not end else (1-r(t,-.12,.46))
    hide=u(t,4.87,5.62) if not end else u(t,3.54,4.19)
    y=594+1230*h0+1190*hide
    z=.99+.032*sin(t*1.14)-.26*h0-.23*hide
    with tx(552,y,z,1.0*sin(t)):
        perspective(1.40)
        for h in [-1,1]:
            x=221*h
            with tx(x,-191+(h+1)*h0*153):
                glass(-203,-196,406,396,69)
                if h==-1:
                    for j in range(4):
                        ox=-91+182*(j%2);oy=-89+178*(j//2)
                        k=u(t,.44+.1*j,.61+.1*j)
                        color=[0xff3f3552,0xff22c466,0xff167fff,0xff2280ff][j]
                        with tx(ox,oy,.896+.104*p(t,.45+j*.1,.69+j*.1)):
                            glow(0,0,124,124,color,(.28+.18*sin(t*4+j))*k)
                            dot(0,0,80,0xff463657);dot(0,0,80,color,a=k)
                            dot(0,0,78,pale,2,.19)
                            if j==0:
                                with tx(0,0,1.2,-4):
                                    poly([(-33,4),(-33,-3),(-10,-8),(-23,-34),(-15,-35),(7,-8),(29,-6),(36,-2),(36,2),(29,6),(7,8),(-15,35),(-23,34),(-10,8)],wh)
                                    line(-33,-11,-33,11,wh,6)
                            if j==1:
                                for k1 in range(2):
                                    for side in (-1,1):arc(0,0,28+k1*15,-48+(180 if side==-1 else 0),96,wh,6)
                                dot(0,0,10,wh);line(0,0,0,37,wh,6)
                            if j==2:signal(0,-1,1.52,wh)
                            if j==3:lines([(-25,24),(20,-24),(0,-44),(0,44),(20,24),(-25,-24)],wh,6)
                else:
                    dot(131,-127,42,wh,a=.15)
                    for rad in [12,20,28]:arc(131,-127,rad,124,292,pale,3)
                    poly([(131,-121),(117,-105),(145,-105)],pale)
                    if end:
                        pic('VPS',-116,-108,104)
                    else:
                        glow(-116,-108,100,100,peach,.35)
                        burst(-116,-108,47+sin(t*3)*4,peach,t*.7)
                    text('Claude' if not end else 'VPS',0,-20,58,wh,'B',326)
                    text('Anthropic' if not end else 'Настройка',0,40,36,mist,'M',310)
                    controls(0,120,1.04,on=t<4.64 or end)
        off=u(t,3.94,4.23) if not end else 0.
        v=u(t,.9,1.4)*(1-off)
        with tx(-222,110):
            glass(-203,-82,406,164,50)
            dot(-116,0,60,pale,a=.1)
            glow(-116,0,111,111,rose,.7*v)
            dot(-116,0,60,pink,a=v)
            if not end:lock(-116,0,1.38,wh if v<.4 else dblue,off)
            else:
                with tx(-116,0,1,40*t):
                    star(0,0,41,wh,8,.79);dot(0,0,15,dblue)
            text('VPN' if not end else 'Помощь',-34,-21,43,wh,'B',205,0)
            text(('Выкл.' if off>.51 or t<.9 else 'Вкл.') if not end else 'VPS',-34,30,31,mist,'M',205,0)
        for h in [-1,1]:
            x=336*h
            ht=434 if h==-1 else 564
            val= (.08+.79*u(t,1.52,2.77)-.64*u(t,4.32,4.97)) if h==-1 else (.76-.51*u(t,1.13,2.8)+.53*u(t,3.19,3.98)-.64*u(t,4.3,4.81))
            c=0xffff8af6 if h<0 else 0xffc7fdff
            if end:val=.28+.64*u(t,1+.29*h,2.8+.31*h)
            with tx(x,34 if h>0 else 228):
                glass(-87,0,174,ht,49,[0xf5130c39,0xf3130e49])
                yv=ht*(1-val)
                glow(0,(yv+ht)*.5,184,ht*.79,c,.27*val)
                with tx():
                    clipbox(-87,0,174,ht,49)
                    grad(-87,yv,174,ht-yv,[c,(0xffce44e2 if h==-1 else 0xff7acfff)])
                    box(-87,yv,174,4,wh,a=.45)
                ic=0xff471764 if val>.22 else pale
                if h<0:speaker(0,ht-78,1.29,ic,val)
                else:sun(0,ht-78,1.35,ic)
        if not end:
            p0=p(t,2.29,2.62);a0=u(t,2.29,2.43)*(1-u(t,3.05,3.31))
            if a0>.01:
                with tx(382,-6,.90*p0,-11):
                    glow(0,0,147,147,R,.7*a0)
                    dot(0,0,70,R,a=a0);line(-39,0,39,0,wh,15,a0)
def captions(s,i,y):
    a0,parts,b=s.cue(i)
    dt=i-a0[0]
    base=y+16*(1-eo(dt/5))
    n=len(parts)
    for j,(a,w) in enumerate(zip(a0,parts)):
        if i<a:continue
        txt=w.lstrip('*~!')
        k=w[0] if w[0] in '*~!' else ''
        c={'*':pink,'~':sky,'!':0xffff7787,'':wh}[k]
        pt=(100 if k else 85) if n==1 else (86 if j else 75)
        if len(txt)<8:pt+=13
        y1=base+(j-.5)*91 if n==2 else base
        zoom=.888+.112*pop((i-a+1)/6)
        a1=(.93+.07*eo((i-a)/2))*(1-.18*ei((i-b+3)/3))
        with tx(527,y1+12*(1-eo((i-a+1)/4)),zoom):
            if k:text(txt,0,0,pt,c,'B',920,alpha=.27*a1,glow=29)
            text(txt,1,6,pt,0xff030110,'B',920,alpha=.85*a1,stroke=10,glow=10)
            text(txt,0,0,pt,c,'B',920,alpha=a1)
def setup(s,i):
    g=(i+s.start)/30;t=i/30;name=s.id
    a=t/s.d; b=beat(g);hx=540
    y=886;z=.93; shade=.95;warm=0.;cool=0.;lift=0.
    if name in ('open','vpn'):
        k=r(g,.1,1.12)
        y=linear(580,818,k)+21*sin(t*1.2)-93*u(g,4.61,5.48)
        z=linear(1.17,.947,k)+.055*u(g,1.7,2.58)+.124*u(g,4.51,5.58)
        shade=.29+.5*k-.65*u(g,2.15,2.64)+.65*u(g,3.36,3.79)-.71*u(g,4.49,5.56)
        lift=.4;cool=.37
    if name in ['vps','berlin','local','link']:
        k=r(t,-.04,.46);drift=sin(t*1.53)
        y=932+drift*14-(1-k)*86
        z=.861+.062*(1-drift)+.057*(1-k)
        shade=(.58+.52*k+.09*sin(t*4.3))*(1-.63*u(t,s.d-.42,s.d))
        if name=='vps':
            z+=.053*u(t,1.5,1.8)-.066*u(t,3.8,4.27)
            shade+=.34*(1-u(t,.0,.38))+.2*u(t,1.66,1.9)
        if name=='berlin':warm=.84;cool=.95
        elif name=='local':warm=.19;cool=.91
        elif name=='link':cool=.21
    if name=='what':
        y=522-94*a;z=1.177+.133*a;shade=.42+.36*b;cool=.43
    if name=='rack':
        y=863+24*sin(2*t);z=.997-.094*u(t,1.5,3.36)+.039*a
        shade=.38+.25*u(t,.1,.94)+.41*u(t,2.52,3.52)
    if name=='help':
        y=806-93*u(t,3.57,4.06);z=1.001-.074*sin(t*1.09)
        shade=.60+.28*sin(t*2.35);lift=.3;cool=.41
    if name=='agent':
        y=917+sin(t*1.7)*17;z=.986-.091*u(t,.0,1.97)+.059*u(t,3.8,4.52)
        warm=u(t,4.2,4.74);cool=.61;shade=.62+.52*warm+.14*cos(t*3)
    if name=='use':
        y=656-89*a;z=1.054+.17*a;warm=.87;cool=.68;shade=.68
    if name=='ip':
        y=901+sin(t*1.94)*21;z=.921+.094*u(t,.84,2.52)-.105*u(t,2.76,3.49)+.082*u(t,5.63,6.65)
        cool=1-u(t,2.88,3.26);warm=.51*cool;shade=.64+.17*sin(t*2.7)
    if name=='cta':
        y=789-164*u(t,3.1,3.61)-93*u(t,4.4,5.14)
        z=1.025+.098*u(t,1.05,1.41)-.074*u(t,2.17,2.82)+.163*u(t,3.09,3.92)+.062*u(t,4.38,4.91)
        warm=.23;cool=.41;shade=.64+.28*sin(t*2.7)
    l=(.52+.48*shade+.14*b)
    lights=(l,l*.92,shade+.114*b,lift)
    pal=(warm,cool,0,0)
    return (y,z,hx,516),lights,pal
def compose(s,i,src,mask):
    g=(s.start+i)/F;t=i/F
    lens,lights,pal=setup(s,i)
    shader(wall,dict(lights=lights,pal=pal))
    if s.id in ('open','vpn'):panel(g)
    else:layers(s,i)
    if 'plane' in globals():C.drawImage(plane,0,0)
    else:person(src,mask,lens,lights,pal)
    y,z=lens[:2]
    base=min(1551,y+z*649+53)
    glow(540,base+12,692,232,K,.51)
    captions(s,i,base)
    if s.id=='cta' and i>s.n-11:box(0,0,W,H,0xff040111,a=u(i,s.n-11,s.n-1))


def glitter(t,rx=312,ry=312,n=45,seed=351):
    g=random.Random(seed)
    for k in range(n):
        xx=g.uniform(-rx,rx); yy=((g.uniform(-ry,ry)-t*g.uniform(6,23)+ry)%(2*ry))-ry
        q=sin(t*g.uniform(1.7,4.2)+k*28)**4
        c=g.choice([sky,pink,wh])
        dot(xx,yy,1+1.6*q,c,a=.25+.64*q)
        if q>.66 and k%3==0:
            glow(xx,yy,26,26,c,.46*q)
            star(xx,yy,10*q,c,4,.138,0,1.9*(q-.66))
def measurebar(t,d,col):
    progress=cl(t/d)
    box(-272,2,544,7,0xff686586,4)
    box(-272,2,544*progress,7,col,4)
    dot(-272+544*progress,5.5,9,col)
    for h in [-1,1]:
        moment=(int(t) if h==-1 else ceil(d-t))
        text(('' if h<0 else '−')+f'0:{moment:02d}',252*h,37,22,mist,'M',80)
    controls(0,59,.84)
def player(x,y,t,d,name,accent,picname=None):
    with tx(x,y):
        glass(-331,-112,662,226,39,[0xed191539,0xee0d0925,0xf2131231])
        text(name,0,-58,47,wh,'B',413)
        wave(t,-257,-61,56,46,accent,7)
        for k in (-1,0,1):dot(252+k*17,-60,5.6,pale)
        with tx(0,-11):measurebar(t,d,accent)
def lightpass(t,w=620,h=620):
    s=t%5.62
    if s>1.34:return
    with tx(linear(-w,w,s/1.34),0,1,16):
        for x,w0,a0 in [(0,125,.065),(-92,24,.052)]:box(x-w0*.5,-h,w0,2*h,wh,a=a0)
def projection(name,t,d,T):
    label,key,c={'vps':('VPS','VPS',sky),'berlin':('Германия','Berlin',pink),'local':('Мой компьютер','Desk',pink),'link':('Подключение','Earth',sky)}[name]
    b=beat(T)
    init=r(t,-.06,.39)
    last=u(t,d-.32,d) if name in ['vps','link'] else u(t,d-.18,d)
    h0=(1-init)
    y=434+sin(t*1.65)*10+58*h0+64*last
    x=553+sin(t*1.4)*14+(0 if name=='vps' else 493*h0)-(66 if name in ['vps','link'] else 260)*last
    z=.94+.016*b+.04*sin(t*1.43)-h0*.34-last*.28
    with tx(x,y,z,-4*h0+3*last):
        perspective(1.05-.46*sin(t*1.06))
        glow(0,-32,655,686,c,.49+.22*b)
        glow(-301,0,451,515,rose,.39)
        box(-319,-315,638,638,shadow,23,a=.75,blur=27)
        with tx():
            clipbox(-319,-319,638,638,18)
            pic(key,sin(1.2*t)*11,cos(.73*t)*11,688+37*sin(.8*t)+19*b)
            if name=='vps':
                glow(38,42,255,162,sky,.18*b)
                for j in range(3):
                    with tx(-27,-117+j*114,1,17):
                        xx=-99+199*((t*.96+j*.326)%1)
                        glow(xx,0,63,38,sky,.59)
                        dot(xx,0,4,wh,a=.86)
            if name=='berlin':
                glow(70,-137,177,177,peach,.32+.1*b)
                if t>=2.13:
                    with tx(58,37,p(t,2.13,2.54)):
                        pulse(0,2,72,wh,t,3)
                        dot(0,0,12,wh)
                        poly([(-23,-53),(23,-53),(0,-9)],wh)
                        dot(0,-63,28,wh);dot(0,-64,12,rose)
            if name=='local':
                with tx(-109,30,.82,-2):wave(t,-26,45,103,63,sky,21)
            if name=='link':route(t)
            glitter(t,310,310,43)
            box(-320,-320,640,640,shadow,a=.1*(1-b))
            lightpass(t+.28)
        box(-319,-319,638,638,pale,18,2.6,.68)
        player(0,458,t,d,label,c)
def route(t):
    a0=(190,-98);a1=(-50,-15)
    frac=u(t,.84,3.35)
    def pt(k):
        x=linear(a0[0],a1[0],k)
        return x,linear(a0[1],a1[1],k)-126*sin(k*pi)
    for j,(xx,yy) in enumerate([a0,a1]):
        k=p(t,.0+j*2.99,.37+j*3.0)
        if k<.04:continue
        c=[sky,pink][j]
        with tx(xx,yy,k):
            glow(0,0,100,100,c,.88)
            pulse(0,0,73,c,t,2)
            dot(0,0,16,wh);dot(0,0,9,c)
            with tx(-19*j,64):
                box(-95,-31,190,61,dblue,29,a=.90)
                text(['Россия','Германия'][j],0,0,32,c,'B',158)
    if frac>.006:
        pts=[pt(k/83*frac) for k in range(84)]
        lines(pts,0xff131142,12,.54);lines(pts,sky,6);lines(pts,wh,2)
        for segm in [frac,.5*frac]:
            xx,yy=pt(segm);glow(xx,yy,55,55,sky,.9);dot(xx,yy,7,wh)
def isobox(k,t,spread,hw=266,ht=85):
    color=[sky,lilac,pink][k]
    z=(k-1)*(88+spread*104)
    x=(1-k)*23*spread
    lean=.58+.16*sin(.96*t)
    a=hw*lean
    v=78
    with tx(x,z):
        # two shaded faces of the chassis, top plane and LED strips
        l=(-hw,-18);rr=(hw,-18);f=(hw-a,v-18);b=(-hw+a,-18-v)
        def low(p):return (p[0],p[1]+ht)
        poly([l,f,low(f),low(l)],0xff151237)
        poly([rr,f,low(f),low(rr)],0xff201c53)
        poly([l,b,rr,f],0xff3d276a)
        poly([l,b,rr,f],color,.29)
        for pts in [[l,f,rr,b],[l,f,low(f),low(l)],[f,rr,low(rr),low(f)]]:
            lines(pts,color,4,.77,True)
        for i in range(3):
            d=(i+1)*.25
            x0=linear(l[0],b[0],d);y0=linear(l[1],b[1],d)
            line(x0,y0,x0+hw*2-a,y0+v,pale,2,.48)
        for i in range(26):
            d=.08+.84*i/25
            xx=linear(f[0],rr[0],d);yy=linear(f[1],rr[1],d)
            line(xx,yy+12,xx,yy+61,shadow,3.33)
        w=f[0]-l[0]
        with tx(l[0],l[1]):
            C.concat(sk.Matrix.MakeAll(1,0,0,v/w,1,0,0,0,1))
            for j in range(3):
                x0=w-32-24*j
                dot(x0,34,6,wh if sin(14*t+j*5+k*8)>-.45 else violet)
            if spread>.12:
                text('VM 0'+str(k+1),32,35,34,color,'C',175,0,cl(1.5*spread))
            else:
                for j in range(2):box(22,22+16*j,w*.46,9,pale,4,a=.68)
            box(8,ht-16,w-18,8,color,3,a=.81)
            glow(w*.5,ht-16,w*.78,46,color,.36)
        glow(-hw,0,96,81,color,.46)
def stack(t,d,T):
    start=r(t,-.14,.42); out0=u(t,d-.33,d)
    split=p(t,2.77,3.9)
    b=beat(T)
    with tx(542-70*out0,443+(1-start)*320+9*sin(t*2.4),.89+.144*start+.02*b-.22*out0,.7*sin(t*2.29)):
        perspective(.36)
        glow(24,-89,587,542,violet,.47)
        glitter(t,384,324,74)
        for j in range(3):
            with tx(0,160,1,-7):
                oval(0,0,291+j*40+12*b,94+j*21,sky,2,(.34-j*.075)*(1-split))
        if split>.06:
            for x in [-196,-115,88,161]:
                line(x,-170,x,216,sky,1.5,.58)
                yy=(t*178+x*3)%344-172
                glow(x,yy,35,35,pink,.80);dot(x,yy,6,wh)
        for j in [2,1,0]:isobox(j,t,split)
        with tx(0,342+13*split):
            glass(-310,-56,620,112,44)
            wave(t,-244,1,52,43,pink,8)
            text('Сервер' if split<.48 else 'Виртуальные машины',34,0,42,wh,'B',451)
def qmark(t,T):
    for x,y,z,rot,j in [(197,386,228,-16,0),(811,364,303,18,.12),(545,231,173,-1,.21)]:
        k=p(t,j-.06,j+.24)*(1-u(t,.96+j,1.26+j))
        if k>.03:
            with tx(x,y+24*sin(4*t+j*21),k,rot):
                col=pink if j==0 else sky if j==.12 else pale
                glow(0,0,z,z,col,.5)
                text('?',0,0,z,col,'B',z,glow=21)
def layers(s,i):
    g=(i+s.start)/30;t=i/30;name=s.id
    if name in ['vps','berlin','local','link']:projection(name,t,s.d,g)
    if name=='what':qmark(t,g)
    if name=='rack':stack(t,s.d,g)
    if name=='help':panel(t,True)
    if name=='agent':intelligence(t,s.d,g)
    if name=='use':brand(t,g)
    if name=='ip':net(t,s.d,g)
    if name=='cta':reply(t,s.d,g)


def halo(t,amt,T):
    # Ribbon orbit projected in 3D
    v=beat(T)
    for k in range(10):
        pts=[]
        tilt=t*.63+k*.213
        size=1-.33*amt
        for j in range(123):
            ph=j*2*pi/122
            rr=((234+41*cos(ph*3+t*2+k*.29))*(size+.037*v)+k*5)
            x=rr*cos(ph);y=rr*sin(ph)
            a1=tilt+cos(t*2.7)*.21
            xn=x*cos(a1)-y*sin(a1)
            yn=x*sin(a1)+y*cos(a1)
            zn=355/(514+sin(ph+k*.38+t*1.52)*95)
            pts.append((xn*zn*1.21,yn*zn*1.21))
        col=[sky,pink,wh,violet,lilac][k%5] if amt<.63 else [peach,pink,wh,lilac,peach][k%5]
        lines(pts,col,1.9+k%3,.88-k*.043)
        xx,yy=pts[int((23*t+54*k)%122)]
        glow(xx,yy,58,58,col,.76)
        dot(xx,yy,5+k%2,col)
    glow(0,0,343,343,violet,.68)
    glow(0,0,211,211,peach if amt>.50 else blue,.76)
    if amt<.99:wave(t,0,0,173*(1-amt),133,wh,19,1-amt)
    if amt>.02:
        dot(0,0,145*amt,0xff21132d,a=.88)
        burst(0,0,(124+11*v)*amt,peach,t*.86+3.1*amt)
def intelligence(t,d,T):
    k=u(t,4.14,4.60);start=r(t,-.06,.39);end=u(t,d-.21,d)
    with tx(552,434-170*(1-start),.96+.031*sin(t*.99)-.31*(1-start)-.15*end,3.8*(start-1)):
        perspective(.87-.36*sin(t*1.4))
        glow(0,0,688,618,peach if k>.5 else sky,.4)
        glass(-321,-321,642,642,31,[0xff25123e,0xff040a2a,0xff150721])
        with tx():
            clipbox(-319,-319,638,638,30)
            glow(145,145,459,469,azure,.54-.4*k)
            glow(-208,106,407,470,rose,.59)
            glitter(t,311,311,75)
            halo(t,k,T)
            lightpass(t+.45)
        player(0,459,t,d,'Claude' if k>.5 else 'ИИ-агент',peach if k>.5 else sky)
def brand(t,T):
    with tx(536,312+22*sin(t*2.1),.86+.15*p(t,-.1,.42)+beat(T)*.02):
        glow(0,17,502,412,peach,.76)
        with tx(0,0,1.58):glitter(t,268,140,31)
        with tx(-224,4,.97+u(t,1.08,1.52)*.13):
            burst(0,0,97,peach,t*1.12+4*u(t,1.04,1.69))
        text('Claude',-87,2,130,wh,'S',472,0,glow=14)
        wave(t,0,164,481,51,pale,45)
def eyeicon(x,y,op,c):
    with tx(x,y,1.5):
        a=sk.Path()
        a.moveTo(-54,0)
        a.cubicTo(-24,-43,24,-43,54,0)
        a.cubicTo(24,43,-24,43,-54,0)
        C.drawPath(a,pen(c,7))
        dot(0,0,17,c);dot(5,-5,4,dblue)
        if op>.01:
            X=linear(-47,47,op);Y=linear(-46,46,op)
            line(-47,-46,X,Y,dblue,20)
            line(-47,-46,X,Y,R,9)
def device(x,y,z,c):
    with tx(x,y,z):
        box(-80,-57,160,103,c,12,8)
        wave(TT,0,-6,111,39,c,16)
        box(-102,55,204,12,c,6)
def servers(x,y,z,c,t):
    with tx(x,y,z):
        for j in range(3):
            y=(j-1)*49
            box(-76,y-19,152,38,c,7,5)
            line(-60,y,-22,y,c,4)
            for i in [0,1,2]:dot(22+16*i,y,4.5,c,a=.60+.37*sin(t*6+i*j))
def net(t,d,T):
    global TT
    TT=T
    k=u(t,2.81,3.34)
    focus=.92+.10*p(t,-.11,.41)-.07*u(t,d-.41,d)
    with tx(552,386,focus*.948,.76*sin(t)):
        perspective(1.02+.14*sin(t))
        with tx(0,-173):
            glass(-293,-95,586,190,57)
            glow(-175,0,194,163,peach,.49)
            burst(-190,0,61,peach,t*.82)
            text('Anthropic',-82,0,62,wh,'B',335,0)
        for side in (-1,1):
            area=(-1 if side<0 else 1);level=k if side>0 else 1-k
            accent=sky if side>0 else pink
            a0=u(t,.95,1.36) if side<0 else k
            xx=side*222;yy=161-(level-.5)*47+33*(1-a0)
            for j in range(21):
                rr=j/20;x=xx*rr;y=linear(-80,yy-160,rr)
                dot(x,y,3.35,accent,a=.19+.73*a0*level)
            phase=(t*1.53)%1
            X=xx*phase;Y=linear(-80,yy-160,phase)
            glow(X,Y,54,54,accent,.71*a0*level)
            dot(X,Y,7,wh,a=level*a0)
            with tx(xx,yy,.83+.17*level):
                glow(0,0,378,327,accent,.1+.49*level)
                glass(-198,-151,396,317,53)
                if side<0:device(0,-31,1,accent)
                else:servers(0,-28,.91,accent,t)
                text('IP',0,96,59,accent,'B',225,glow=13)
                if level<.99:box(-198,-151,396,317,dblue,53,a=.62*(1-level))
                if side==-1 and t>1.17:
                    xx0=p(t,1.17,1.53)
                    with tx(112,-103,.54*xx0):
                        dot(0,0,95,dblue)
                        eyeicon(0,0,u(t,1.56,2.18),wh)
                if side==1 and k>.1:
                    with tx(119,-105,.54*k):
                        dot(0,0,95,dblue)
                        eyeicon(0,0,0,wh)
        tt=min(1.,t/.38)
        with tx(0,426,tt):
            lab='Виртуальные машины' if k>=.48 else 'Мой компьютер'
            glass(-308,-55,616,110,43)
            text(lab,0,0,44,pale,'B',524)
def tickpath(x,y,t,z,c):
    with tx(x,y,z):
        k=cl(t*3)
        if k>.01:line(-43,1,linear(-43,-9,k),linear(1,32,k),c,14)
        k=cl((t-.33)*1.5)
        if k>.01:line(-9,32,linear(-9,49,k),linear(32,-36,k),c,14)
def reply(t,d,T):
    send=u(t,1.32,1.83);done=u(t,2.19,2.7)
    a0=r(t,-.08,.42)
    out0=u(t,3.10,3.56)
    with tx(549,448+(1-a0)*323-out0*732,(.83+.18*a0)*(1-.83*out0)):
        perspective(.89-.38*send)
        glow(0,-28,658,476,rose,.52)
        glow(191,0,565,479,blue,.58)
        with tx(0,-180):
            text('Комментарии',0,0,63,wh,'B',717,glow=12)
        with tx(0,22-21*send):
            width=856-342*send
            glass(-width*.5,-98,width,196,98)
            xx=width*.5-99
            with tx(xx,0,1-.21*sin(send*pi)):
                glow(0,0,131,129,sky,.31)
                dot(0,0,76,blue)
                if send<.58:arrow(0,37,0,-37,wh,11,1,37)
                else:tickpath(0,0,cl((send-.58)*2.5),.86,wh)
            if t<.51:
                text('Оставь комментарий',-width*.5+81,0,47,mist,'M',width-289,0)
            else:
                s='VPS'[:min(3,1+int((t-.51)/.194))]
                xx=-width*.5+64
                ww=text(s,xx,-2,95,wh,'B',width-286,0,glow=11)
                if t<1.38 and sin(t*17)<.68:line(xx+ww+16,-50,xx+ww+16,50,sky,6)
        if send>0:
            with tx(0,207,.84+done*.16):
                if t<2.32:
                    for j in range(3):dot((j-1)*54,12*sin(14*t+j*1.5),15,wh,a=send)
                else:
                    glass(-314,-60,628,120,54)
                    tickpath(-222,0,r(t,2.3,2.64),.55,mint)
                    text('Отправлено',25,0,49,pale,'B',410)
    if t>3.32:
        k=p(t,3.32,3.91)
        with tx(540,282,k):
            glow(0,0,390,371,sky,.68)
            pulse(0,0,302,sky,t,2)
            dot(0,0,126,0xff1a1548)
            arc(0,0,124,-90,359.99*u(t,3.34,4.81),sky,10)
            if t<4.64:
                with tx(0,0,1,t*70):
                    star(0,0,78,pale,9,.79)
                    dot(0,0,32,dblue)
            else:tickpath(0,0,u(t,4.62,4.93),1.25,wh)

