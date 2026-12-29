import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from edit import *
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


