from cut import *
import numpy as np, cv2
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops,ImageEnhance
from functools import lru_cache
import random,os
from math import sin,cos,pi,exp,sqrt
cv2.setNumThreads(3)
W,H=1080,1920
cx=535
mint='#47ffce'
coral='#ff605e'
blue='#616ffe'
ice='#b9daff'
white='#fffefa'
def clamp(q):return max(0,min(1,q))
def ease(x):return 1-(1-clamp(x))**3
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def pop(x):
    x=clamp(x)-1
    return 1+2.35*x**3+1.35*x*x
def blank(w,h):return Image.new('RGBA',(w,h),(0,0,0,0))
@lru_cache(maxsize=220)
def font(size,b=840,style='M'):
    if style in ('M','I'):
        f=ImageFont.truetype(str(root/('Mont'+('I' if style=='I' else '')+'.ttf')),size)
        f.set_variation_by_axes([b])
    else:f=ImageFont.truetype('C:/Windows/Fonts/'+style+'.ttf',size)
    return f
def textpic(s,size,c=white,b=840,style='M',spacing=0,maxw=960,stroke=0):
    f=font(size,b,style)
    advances=[f.getlength(ch) for ch in s]
    if not spacing:
        w=f.getlength(s)
    else:w=sum(advances)+spacing*(len(s)-1)
    im=blank(round(w+size*2),3*size)
    d=ImageDraw.Draw(im)
    if not spacing:d.text((size,size),s,font=f,fill=c,stroke_width=stroke,stroke_fill='#0c0d15')
    else:
        x=size
        for ch,dw in zip(s,advances):
            d.text((round(x),size),ch,font=f,fill=c,stroke_width=stroke,stroke_fill='#0c0d15')
            x+=dw+spacing
    im=im.crop(im.getbbox())
    if im.width>maxw:
        im=im.resize((int(maxw),max(1,round(im.height*maxw/im.width))),Image.Resampling.LANCZOS)
    return im
def place(im,src,x,y,scale=1,opacity=1,angle=0,anchor=.5):
    if opacity<.01 or scale<.005:return
    if abs(scale-1)>.001:src=src.resize((max(1,round(src.width*scale)),max(1,round(src.height*scale))),Image.Resampling.BICUBIC)
    if abs(angle)>.1:src=src.rotate(angle,Image.Resampling.BICUBIC,expand=1)
    pos=(round(x-src.width*anchor),round(y-src.height/2))
    if src.mode=='RGBA':
        if im.mode=='RGBA':
            if opacity<.999:
                src=src.copy()
                src.putalpha(src.getchannel(3).point(lambda i:int(i*opacity)))
            im.alpha_composite(src,pos)
        else:
            mask=src.getchannel(3)
            if opacity<.999:mask=mask.point(lambda i:int(i*opacity))
            im.paste(src,pos,mask)
    else:im.paste(src,pos)
def label(im,s,x,y,size,c=white,b=750,style='M',spacing=0,maxw=960,anchor=.5):
    place(im,textpic(s,size,c,b,style,spacing,maxw),x,y,anchor=anchor)
def rounded(im,box,r,fill,outline=None,width=1):
    ImageDraw.Draw(im).rounded_rectangle(tuple(round(i) for i in box),radius=r,fill=fill,outline=outline,width=width)
def halo(mask,radius,color,opacity):
    a=Image.new('RGBA',mask.size,color)
    a.putalpha(mask.filter(ImageFilter.GaussianBlur(radius)).point(lambda i:min(255,round(i*opacity))))
    return a
@lru_cache(maxsize=180)
def caption(s,group):
    kind=s[0] if s[0] in ('*','!','^','+') else ''
    body=s[len(kind):]
    big=group in ('hero','final')
    italic=kind=='+' or (big and kind in ('!','*'))
    sz={'*':112,'!':110,'^':103,'+':103,'':77}[kind]
    if big:sz=int(sz*1.14)
    color={'*':mint,'+':mint,'!':coral,'':white,'^':white}[kind]
    img=textpic(body,sz,color,900 if kind in ('*','!','^') else 805 if kind else 795,'I' if italic else 'M',-3 if sz>=100 else -2,902 if big else 860)
    w,h=img.size
    out=blank(w+152,h+152)
    mask=Image.new('L',out.size)
    mask.paste(img.getchannel(3),(76,76))
    out.alpha_composite(halo(mask,18,'#000514',2.55),(0,7))
    out.alpha_composite(halo(mask,5,'#010317',2.9),(1,7))
    if kind in ('*','!','+'):
        out.alpha_composite(halo(mask,25,color,.63))
        out.alpha_composite(halo(mask,8,color,.31))
    elif kind=='^':
        out.alpha_composite(halo(mask,15,'#e1ebff',.31))
    out.alpha_composite(img,(76,76))
    return out,h
def linepath(im,points,c,w,frac=1):
    n=max(1,int(len(points)*clamp(frac)))
    if n<2:return
    ImageDraw.Draw(im).line(points[:n],c,width=w,joint='curve')
def swoop(im,x,y,w,c,pr):
    p=[(x+(k/80-.5)*w,y+17*(k/40-1)**2-14*k/80+1.4*sin(k*.18)) for k in range(81)]
    linepath(im,p,c,7,pr)
    linepath(im,[(u+12,v+6+2*sin(u*.024)) for u,v in p[2:-10]],c,3,pr)
def subtitles(im,s,i,art=None):
    parts,b=next((p,b) for p,b in s.sub if i<b)
    group='hero' if s.id in ['hook','intro'] else ('final' if s.id=='end' else 'normal')
    assets=[caption(v,group) for t,v in parts]
    y={'code':1298,'ask':1238,'explain':1275,'copy':1254,'clock':1240,'down':1145,'orbit':1150,'rec':1145,'keyboard':1160,'notebook':1115,'hall':1084,'student':1150}.get(art,1150)
    if group=='hero' and not art:y=1124
    if group=='final':y=1162
    gap=19
    if len(parts)==2:
        t=parts[1][0]
        u=ease((i-t+2)/4)
        offsets=[-u*(assets[1][1]+gap)/2,(assets[0][1]+gap)/2]
    else:offsets=[0]
    for j,((a,word),(img,h),off) in enumerate(zip(parts,assets,offsets)):
        age=i-a
        if age<0:continue
        emph=word.startswith(('*','^','!','+'))
        scale=1-(.24 if emph else .11)*(1-pop((age+1)/6))
        if group!='normal' or emph:scale*=1+min(.032,age*.00125)
        exit=1-clamp((i-b+2)/2)*.24
        rise=(1-ease((age+1)/5))*(42 if emph else 26)
        bias=(1-ease((age+1)/6))*(-68 if j==0 else 68) if group=='hero' else 0
        place(im,img,cx+bias,y+off+rise,scale,(.63 if age==0 else 1)*exit,angle=0)
        if ('ЗАКРЕПЛЕНИЕ' in word or 'закрепление' in word or ('ЗАДАНИЕ' in word and s.id=='intro') or 'вред себе' in word.lower()) and age>=3:
            swoop(im,cx,y+off+h/2+17,min(755,img.width-162),coral if art=='end' else mint,(age-3)/7)
        if art=='slash' and j==1:
            linepath(im,[(cx-410+9*m,y+off+25-m*.62+3*sin(m*.084)) for m in range(93)],coral,8,age/8)
def radial(w,h,x,y,rx,ry):
    return np.exp(-((np.arange(w,dtype=np.float32)[None,:]-x)/rx)**2-((np.arange(h,dtype=np.float32)[:,None]-y)/ry)**2)
def rgb_mask(f):
    m=np.repeat(np.uint8(np.clip(f,0,1)*255)[:,:,None],3,axis=2)
    return m
def vignette():
    yy=np.arange(H,dtype=np.float32)[:,None]
    return rgb_mask(.76+.24*radial(W,H,540,708,619,961)-.26*np.exp(-((yy-1177)/257)**2)-.08*(yy/H)**3)
vign=vignette()
def lut():
    vals=np.array([0,24,52,98,150,212,255])
    out=[[3,7,15],[19,21,30],[48,49,59],[104,104,111],[162,162,165],[225,223,221],[255,253,248]]
    return np.stack([np.interp(np.arange(256),vals,u) for u in np.array(out).T],axis=1).astype('uint8')[None,:,:]
grade=lut()
def speaker(frame,s,i):
    a,b,z1,z2,m=next(x for x in s.shots if i<x[1])
    q=(i-a)/max(1,b-a-1)
    if m=='hit':
        r=.58*ease(q*3.1)+.42*q
    elif m=='push':r=.32*ease(q*3)+.68*smooth(q)
    else:r=q*.48+.52*smooth(q)
    z=z1+(z2-z1)*r
    # Anchor eyes slightly above the upper third on closeups.
    aim=419 if s.id in ('hook','time','use','after','end') else 448
    x=(1-z)*aim
    y=(1-z)*1055
    scale=frame.shape[1]/1080
    M=np.array([[z/scale,0,x],[0,z/scale,y]],np.float32)
    if s.id in ('intro','hook','end','lesson','give'): mode=cv2.INTER_CUBIC
    else:mode=cv2.INTER_LINEAR
    fr=cv2.warpAffine(frame,M,(W,H),flags=mode,borderMode=cv2.BORDER_REPLICATE)
    fr=cv2.LUT(fr,grade)
    if any(a<=i<b and k=='rec' for a,b,k in s.art):
        mono=cv2.cvtColor(fr,cv2.COLOR_RGB2GRAY)
        fr=cv2.addWeighted(fr,.26,cv2.cvtColor(mono,cv2.COLOR_GRAY2RGB),.74,0)
        fr[::4]=cv2.convertScaleAbs(fr[::4],alpha=.91)
    return Image.fromarray(cv2.multiply(fr,vign,scale=1/255))

