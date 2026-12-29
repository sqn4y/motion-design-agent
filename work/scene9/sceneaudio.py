import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from timeline import *
import numpy as np,sys
from scipy import signal,ndimage
from scipy.io import wavfile
S=48000
T=1600
def time(d):return np.arange(int(d*S))/S
def db(x):return 10**(x/20)
def soft(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def fade(t,a,b):return soft(t/a)*soft((t[-1]-t)/b)
def tone(n):return 440*2**((n-69)/12)
def wave(t,f,phase=0):return np.sin(2*np.pi*f*t+phase)
def filt(a,f,typ='low',order=2):
    return signal.sosfilt(signal.butter(order,f,fs=S,btype=typ,output='sos'),a,axis=0)
def vol(x):return 20*np.log10(1e-8+np.sqrt(np.mean(x*x)))
def norm(x,d):return x*db(d-vol(x))
def stereo(x,p=0):return x[:,None]*np.array([np.sqrt(1-p),np.sqrt(1+p)])
def place(arr,at,x):
    i=round(at*S)
    a=max(i,0)
    b=min(i+len(x),len(arr))
    if b>a:arr[a:b]+=x[a-i:b-i]
def envelope(x,ms=50):
    size=S//100
    n=len(x)//size
    env=(x[:n*size].reshape(n,size)**2).mean(axis=1)
    return 10*np.log10(1e-10+ndimage.gaussian_filter1d(env,ms/10))
def smooth(env,n):
    return np.interp(np.arange(n),np.arange(len(env))*480+240,env)
from functools import lru_cache
gen=np.random.default_rng(8149)
def noise(t,f,kind='band'):
    x=filt(gen.normal(0,1,len(t)),f,kind)
    return x/np.std(x)
@lru_cache(None)
def instrument(n,kind):
    f=tone(n)
    if kind=='pad':
        t=time(3.62)
        # Slow detuned bowed bed
        y=sum((wave(t,f*(j+.002),.3*j)+.87*wave(t,f*(j-.003),.6*j))/j**1.8 for j in [1,2,3])
        y*=fade(t,.58,1.35)*(.85+.15*wave(t,.42,n))
    if kind=='bass':
        t=time(1.48)
        y=np.tanh(1.2*wave(t,f)+.42*wave(t,2*f)+.17*wave(t,3*f))
        y*=fade(t,.024,.4)*np.exp(-1.18*t)
    if kind=='key':
        t=time(2.4)
        y=(wave(t,f,1.23*np.exp(-8*t)*wave(t,f*2.008))+.22*wave(t,2.003*f)*np.exp(-5*t)+.18*wave(t,3.98*f)*np.exp(-7*t))
        y*=np.exp(-2.36*t)*fade(t,.006,.42)
    if kind=='plink':
        t=time(1.35)
        y=(wave(t,f)+.43*wave(t,f*2.01)*np.exp(-9*t)+.18*wave(t,3*f))*np.exp(-6*t)*fade(t,.002,.2)
    return y
def drums():
    t=time(.38)
    kick=(wave(t,53,-10*np.exp(-49*t)-2*np.exp(-15*t))+.14*noise(t,[1300,5200])*np.exp(-120*t))*np.exp(-12*t)*fade(t,.001,.1)
    snare=(noise(t,[1150,7200])*.43+wave(t,192,-5*np.exp(-70*t))*np.exp(-20*t))*np.exp(-19*t)*fade(t,.0015,.08)
    hh=noise(t,8600,'high')*np.exp(-49*t)*fade(t,.001,.1)
    return kick,snare,hh
def sfx(name):
    t=time(1.55)
    off=0
    a=t*0
    if name in ('air','reverse','wind','fall','page'):
        off={'air':.155,'reverse':.45,'wind':.31,'fall':.14,'page':.135}[name]
        d={'air':.105,'reverse':.213,'wind':.28,'fall':.19,'page':.092}[name]
        p=(t-off)/d
        x=noise(t,[170,1650])+.25*noise(t,[2500,7900])
        x*=np.exp(-p*p*1.7)
        a+=x*.034
        if name=='fall':a+=wave(t,53,-52*np.exp(-6*t))*.102*np.exp(-4*t)
        if name=='page':a+=noise(t,[780,6400])*.064*np.exp(-p*p*1.25)*(.5+.5*wave(t,29))
    if name in ('low','hit','final','stop','snap','ok'):
        a+=wave(t,57,-13*np.exp(-33*t))*(.21 if name!='ok' else .109)*np.exp(-6*t)
        a+=noise(t,[54,300])*.079*np.exp(-12*t)
        if name=='stop':a+=noise(t,[800,3650])*.072*np.exp(-28*t)
        if name=='final':a+=wave(t,tone(52))*.044*np.exp(-2.9*t)
    if name in ('snap','click','tick','tap','typing','keys','pen'):
        seq={'snap':[0,.042,.125],'click':[0,.049],'tick':[0],'tap':[0,.054],'typing':[0,.089,.2,.26,.4,.52,.62,.73],'keys':[0,.069,.17,.242,.33,.41,.49,.59],'pen':[0,.032,.067,.096,.133,.16,.189,.218]}[name]
        for j,p in enumerate(seq):
            r=gen.uniform(.8,1.3)
            x=noise(t,[1250,7200])*.54+wave(t,r*670)*.35+wave(t,r*410)*np.exp(-60*t)
            if name=='pen':x=noise(t,[1800,6800])*.44
            amp=.14 if name=='snap' else .096 if len(seq)<3 else .071
            place(a,p,x*np.exp(-t*(64 if name!='pen' else 41))*amp*fade(t,.0007,.1))
    if name in ('ok','shine'):
        for i,n in enumerate([76,83,88] if name=='shine' else [71,76]):
            place(a,.079*i,(wave(t,tone(n))+.19*wave(t,tone(n)*2.12))*np.exp(-t*(5+i))*.062*fade(t,.004,.3))
    return off,a*fade(t,.001,.15)

def voice():
    src=np.fromfile(root/'voice.f32',np.float32)
    y=np.zeros(T*N,np.float32)
    for s in scenes:
        for j,source,count in s.ranges:
            x=src[source*T:(source+count)*T].copy()
            tm=np.arange(len(x))/S
            x*=fade(tm,.010,.022)
            y[(s.start+j)*T:(s.start+j+count)*T]=x
    y[-int(.89*S):]=0
    q=envelope(y,80); fast=envelope(y,15)
    adj=np.clip((-26-q)*.62,-8,5)-np.clip((fast+19)*.37,0,4)
    adj-=np.clip((-43-fast)*.58,0,10)
    y*=db(smooth(adj,len(y)))
    y=norm(y,-17.5)
    y=.89*np.tanh(y/.89)
    return y
def save(arr,name):
    wavfile.write(root/f'{name}.wav',S,np.int16(np.clip(arr,-1,1)*32766))
if __name__=='__main__' and 'voice' in sys.argv:
    save(voice(),'take')
    sys.exit(0)
def score():
    nn=N*T
    b=.5625
    inst=np.zeros((nn,2),np.float32)
    perc=np.zeros_like(inst)
    chords=[(38,[53,57,60,64]),(34,[53,57,60,62]),(31,[53,57,58,62]),(33,[52,55,58,61]),(36,[52,55,60,62]),(41,[53,57,60,65])]
    cycle=[0,0,1,3,0,4,1,3,0,1,2,3,1,5,4,3,0,1,0,3]
    kit=drums()
    for i in range(40):
        a=i*4*b
        r,c=chords[cycle[i%len(cycle)]]
        for j,k in enumerate(c):
            place(inst,a-.18+j*.033,stereo(instrument(k,'pad')*.069,(-1)**j*.48))
        base=[(0,r,.63),(1.5,r+12,.28),(2.75,r+7,.39)] if i%2==0 else [(0,r,.64),(1.75,r+7,.29),(2.5,r+12,.34),(3.5,r+7,.19)]
        for kk,n,v in base:
            tt=time(.74)
            pluck=(wave(tt,tone(n),.42*np.exp(-56*tt))+ .46*wave(tt,2*tone(n))+.32*wave(tt,3*tone(n))*np.exp(-7*tt)+.22*wave(tt,4*tone(n))*np.exp(-22*tt))*fade(tt,.008,.23)*np.exp(-3.92*tt)
            place(perc,a+kk*b,stereo(pluck*v))
        for jj in (0,1.5,2.75):
            if (i%2 and jj==2.75) or (i%3==0 and jj==1.5):continue
            for j,k in enumerate(c):
                place(inst,a+jj*b+j*.012,stereo(instrument(k,'key')*(.136 if jj==0 else .078),.22*(-1)**j))
        for j,dt in enumerate([.5,1.25,1.5,2.25,3,3.5]):
            if i%4==0 and j<4:continue
            if (i%8 in (2,3,5) and j in [1,3]) or j in (0,2,4,5):
                k=c[[3,1,2,0,1,2][j]]+(12 if j in [0,2,4,5] else 0)
                plant=instrument(k,'plink')*(.103 if j%2==0 else .073)
                place(inst,a+b*dt,stereo(plant,.27*math.sin(j*6)))
        if i>=3:
            for j in [0,2.5] if i%4!=3 else [0,1.5,3.25]:
                place(perc,a+j*b,stereo(kit[0]*(.63 if j==0 else .43)))
            for j in (1,3):
                place(perc,a+j*b+.008,stereo(kit[1]*.157,-.2))
            for j in range(8):
                place(perc,a+j*b/2+(j%2)*.021,stereo(kit[2]*(.052 if j%2 else .029),-.47+.1*j))
                if j%2:
                    tt=time(.073)
                    wood=(wave(tt,814)+.29*wave(tt,1478))*np.exp(-tt*69)*fade(tt,.001,.02)
                    place(perc,a+j*b/2+.011,stereo(wood*(.06 if j%4==1 else .018),.34))
    for k in (38,53,57,64,69):
        place(inst,89.94,stereo(instrument(k,'key')*.26))
    for delay,w in [(.041,.1),(.28,.155),(.56,.075),(.844,.04)]:place(perc,delay,inst[:,::-1]*w)
    tt=np.arange(nn,dtype='f')/S
    env=np.ones(nn,dtype='f')
    for start,stop,drop in [(0,2.23,.52),(7.7,9,.94),(21.72,22.94,.7),(27.3,28.53,.91),(42.65,43.32,.56),(58.28,59.67,.66),(69.87,71.73,.46),(76.86,78,.91),(83.84,85.37,.78),(88.79,89.95,.62)]:
        env*=1-drop*soft((tt-start+.2)/.23)*soft((stop+.2-tt)/.28)
    return norm(filt(inst+perc,39,'high'),-28.35)*(env*fade(tt,.11,.73))[:,None]
def effect(name):
    if name in ['click','keys','tick','low','wind','hit','reverse','tap','typing','stop']:
        return sfx(name)
    if name in ['ding','unlock','connect','play','cash','final']:
        x=time(1.44);y=x*0
        notes={'ding':[81,86],'unlock':[69,76],'connect':[62,69,76],'play':[69,74],'cash':[88,93,100],'final':[62,69,74,81]}[name]
        for j,n in enumerate(notes):
            ff=tone(n)
            place(y,.061*j, (.071*wave(x,ff)+.018*wave(x,ff*2.013))*np.exp(-5.4*x)*fade(x,.002,.22))
        if name=='final':y+=sfx('final')[1][:len(x)]*.77
        if name in ('cash','unlock','play'):y+=sfx('click')[1][:len(x)]*.75
        return 0,y
    if name in ['turn','paper','page']:
        off,arr=sfx('page')
        grain=noise(arr,[450,7600])
        arr+=grain*np.exp(-((time(1.55)-.129)/.091)**2)*.016
        return off,arr*.85
    if name=='swipe':return sfx('air')
    t=time(1.55)
    off=0
    if name=='impact':
        a=sfx('hit')[1]+sfx('click')[1]*.71
        a+=.082*wave(t,62,-6*np.exp(-32*t))*np.exp(-4*t)
    elif name in ['pull','zip','scan','spring','pop']:
        q={'pull':.45,'zip':.28,'scan':.6,'spring':.34,'pop':.135}[name]
        k=t/q
        a=wave(t,144 if name=='spring' else 315,2*np.pi*q*(212*k*k+65*np.exp(-12*k)))*np.exp(-k*3.25)*.087
        if name in ['pull','zip','scan']:
            off=q*.74
            a=(noise(t,[390,3850])*.041+wave(t,190,2*np.pi*q*251*k*k)*.022)*np.exp(-17*(k-.72)**2)
    elif name=='radio':
        a=noise(t,[900,5400])*.045*np.exp(-6*t)*(.69+.26*wave(t,17.4))
        a+=wave(t,1885,8*wave(t,9))*.012*np.exp(-8*t)
    elif name=='shutter':
        a=sfx('snap')[1]*1.3
        a+=.038*noise(t,[540,2800])*np.exp(-((t-.094)/.077)**2)
    elif name=='scratch':
        a=sfx('pen')[1]*1.21+wave(t,103,7*np.exp(-22*t))*.062*np.exp(-8*t)
    else:raise KeyError(name)
    return off,a*fade(t,.002,.21)
def build():
    y=voice()
    save(y,'take')
    music=score()
    fs=np.zeros_like(music)
    for s in scenes:
        for i,name in s.fx:
            a,w=effect(name)
            place(fs,(s.start+i)/F-a,stereo(w,gen.uniform(-.27,.27)))
    def reduce_gaps(v):
        return smooth(np.clip((envelope(v,85)+34)/18,0,1),len(v))
    music*=(1.16-.24*reduce_gaps(y))[:,None]
    fs*=fade(np.arange(len(y))/S,.002,.42)[:,None]
    print('rms',vol(y),vol(music),vol(fs))
    save(fs,'foley');save(music,'music')
    track=stereo(y)+music+fs
    pk=ndimage.maximum_filter1d(np.max(abs(track),axis=1),size=1101)
    g=signal.sosfilt(signal.butter(1,105,fs=S,output='sos'),np.minimum(1,.824/np.maximum(pk,.01)))
    save(track*g[:,None],'mix')
if __name__=='__main__':build()

