import sys
sys.path.insert(0,'.')
from make import *
s=by['open']
src=cv2.cvtColor(cv2.resize(cv2.imread('mask/open045.jpg'),(1080,1920)),cv2.COLOR_BGR2BGRA)
mask=cv2.imread('mask/open045.png',0)
t=time.time()
def tick(st):
    global t
    print(st,round(time.time()-t,4))
    t=time.time()
for k in range(4):
    x=sk.Image.fromarray(src,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType,copy=False)
    tick('x')
    if k==1 or k==3:
        a=cv2.cvtColor(mask,cv2.COLOR_GRAY2BGRA);m=sk.Image.fromarray(a,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType,copy=False)
    elif k==2:m=sk.Image.fromarray(mask,sk.ColorType.kAlpha_8_ColorType,sk.AlphaType.kPremul_AlphaType,copy=False)
    else:m=sk.Image.fromarray(mask,sk.ColorType.kGray_8_ColorType,sk.AlphaType.kOpaque_AlphaType,copy=False)
    tick('m')
    from gpu import gpu
    x=x.makeTextureImage(gpu)
    tick('texX')
    m=m.makeTextureImage(gpu)
    tick('texM')
    ln,l,p=d.setup(s,45)
    with d.stage(surface) as cv:
        cv.clear(d.K)
        b=sk.RuntimeShaderBuilder(d.actor)
        for key,v in dict(lens=ln,lights=l,pal=p).items():b.setUniform(key,[float(x0) for x0 in v])
        tick('uni')
        for key,v in dict(src=x,msk=m).items():
            sh=v.makeShader(samplingOptions=d.linear_sample)
            tick('shade '+key)
            b.setChild(key,sh);tick('child '+key)
        ink=sk.Paint()
        ink.setShader(b.makeShader())
        tick('make')
        cv.drawRect(d.rect(0,0,1080,1920),ink)
    tick('shader')
    outimg=getarray(surface.makeImageSnapshot());tick('out')
