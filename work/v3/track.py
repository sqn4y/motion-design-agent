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
            if s.id=="help":x[-9000:]=0
            tm=np.arange(len(x))/S
            x*=fade(tm,.010,.022)
            if s.id=="help":
                w=soft((tm[-1]-.256-tm)/.012)
                x=x*w+filt(x,1910,order=4)*(1-w)
                x*=soft((tm[-1]-.208-tm)/.022)
            y[(s.start+j)*T:(s.start+j+count)*T]=x
    y[-int(.51*S):]=0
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


@lru_cache(None)
def velvet(n):
    t=time(3.21)
    f=tone(n)
    key=0.
    for j in [1,2,3,4,5]:
        y=wave(t,f*j*(1+.00007*j*j),.65*(j-1))+.56*wave(t,f*j*(1+.00007*j*j-.0027),j*.11)
        key+=y*np.exp(-t*(1.9+.9*(j-1)))*[.58,.22,.11,.08,.08][j-1]
    key+=noise(t,[640,4600])*.041*np.exp(-41*t)
    key*=fade(t,.006,.56)
    return key
def brm(n,d,glide=0):
    t=time(d+.08)
    f=tone(n)
    gl=soft((t-d+.11)/.074)*glide
    pitch=f*2**(gl/12)+74*np.exp(-43*t)
    phase=np.cumsum(pitch)*(2*np.pi/S)
    x=np.sin(phase)+.29*np.sin(phase*2)+.18*np.sin(phase*3+.147)
    x=np.tanh(1.38*x)
    return x*np.exp(-t*.91)*fade(t,.008,.157)
def room(x,k=.24):
    out=x.copy()
    for c in [0,1]:
        t=time(1.9)
        re=gen.normal(size=len(t))*fade(t,.038,.29)*np.exp(-2.87*t)
        re=filt(re,[115,5460],'band')
        re*=k/np.linalg.norm(re)
        out[:,c]+=signal.fftconvolve(x[:,c],re)[:len(x)]
    return out
def score():
    start=by['vps'].start/F
    spb=60/144;bar=spb*4
    a=np.zeros((N*T,2),np.float32)
    lo=a.copy();dr=a.copy();mel=a.copy();pads=a.copy()
    chords=[
        (28,(52,59,64,67,71),(76,71,79,78,71)),
        (24,(48,55,59,64,67),(76,72,71,67,71)),
        (31,(50,55,59,62,69),(74,71,79,78,74)),
        (26,(50,57,62,66,69),(76,74,71,69,66))]
    kick,sn,hat=drums()
    t=time(.41)
    clap=noise(t,[820,8390])*fade(t,.001,.1)*(.46*np.exp(-18*t)+.18*np.exp(-9*t))
    for k in range(3):clap+=noise(t,[1300,6200])*.54*np.exp(-((t-.012*k-.007)/.004)**2)
    oh=noise(t,[6220,13700])*fade(t,.001,.1)*np.exp(-12*t)
    for i in range(-4,30):
        at=start+i*bar;root,ch,pattern=chords[i%4]
        if i==28:root,ch,pattern=chords[0]
        if i==29:continue
        bridge=i in [3,9,10,19,23,25,28]
        # Smooth harmonic bed and soft key attacks
        for j,n in enumerate(ch[:4]):
            pan=.61*(-1)**j
            place(pads,at-.443,stereo(instrument(n,'pad')*.33,pan))
            place(mel,at+.013*j,stereo(velvet(n)*(.58 if j<2 else .37),pan*.83))
            if i%4 in [0,3] and i<28:
                place(mel,at+spb*(2.477+.025*j),stereo(velvet(n)*.21,-pan))
        positions=[0,.75,1.51,2,3.54] if i%2==0 else [0,.5,1.5,2.52,3.]
        if i in [3,7,15,23,27]:
            positions=[.02,.52,1,1.78,2.5]
        for j,n in enumerate(pattern):
            if (i%8 in [4,5,6] or (i>19 and i<25)) and j>1:continue
            if (i<0 and j==2) or (i==28 and j>0):continue
            if i==-1 and j>2:continue
            when=at+positions[j]*spb
            pan=.29*np.sin(j*3.47+i*1.4)
            x=velvet(n)*(.65 if j%2==0 else .44)
            place(a,when,stereo(x,pan))
            place(a,when+spb*.75,stereo(x*.23,-.52))
            place(a,when+spb*1.5,stereo(x*.114,.55))
            if (j==0 and i%8 in [1,3,7]) or (i==28 and not j):
                place(a,when,stereo(instrument(n+12,'plink')*.24,-pan))
        if i<0:continue
        # Half-time drum and 808 pattern with small breaks under cuts
        kicks=[[(0,1.45),(1.54,.87),(3.25,.78)],[(0,1.9),(2.77,.67),(3.5,.51)],[(0,2.39),(2.48,1.22)],[(0,1.21),(1.47,.65),(2.77,.68),(3.52,.46)]][i%4]
        if bridge:kicks=[(0,1.41)]
        for j,(k,d) in enumerate(kicks):
            pos=at+spb*k
            f=root if j<2 else root+7
            place(lo,pos+.026,stereo(brm(f,d*spb,glide=7 if (i%4==3 and j==1) else 0)))
            if i not in [9,19,25]:
                place(dr,pos,stereo(kick*(1.33 if j==0 else 1.08)))
        if bridge:continue
        place(dr,at+spb*2,stereo(sn*.59))
        place(dr,at+spb*2+.006,stereo(clap*.49,.32))
        place(dr,at+spb*2-.005,stereo(clap*.27,-.55))
        for j in range(8):
            pos=at+spb*(j*.5+.026*(j%2))
            if i%2==0 and j in [3,6]:continue
            place(dr,pos,stereo(hat*(.156 if j%2 else .25)*gen.uniform(.77,1.06),np.sin(j*1.46)*.26))
            if (i%4 in [1,3] and j==7) or (i%8==6 and j==3):
                for v in range(1,3):place(dr,pos+spb*v/6,stereo(hat*(.174-v*.032),.32*v))
        if i%4==0:place(dr,at+3*spb,stereo(oh*.137,-.29))
    t=np.arange(len(lo))/S
    focus=.92+.13*soft((t-4.77)/.77)
    lead=room(filt(norm(a,-31.0)+norm(mel,-33),[123,4820],'band'),.48)
    lead=lead*focus[:,None]
    pad=norm(filt(pads,[108,1089],'band'),-34.4)
    horizon=lead+pad
    lowend=norm(lo,-33.5)+norm(dr,-32.2)
    duck=(1-.15*np.exp(-np.mod(t-start,bar)*11))[:,None]
    arr=horizon*duck+lowend
    arr=norm(filt(arr,31,'high'),-29.1)
    arr*=fade(t,.15,.78)[:,None]
    return arr
def effect(name):
    t=time(1.55)
    off=0
    if name in ['play','ding','ping','connect','final','shine','send','mute','split']:
        notes={'ding':[83,88],'ping':[88,95],'connect':[64,71,76],'play':[76,83],'final':[64,71,76,79],'shine':[76,83,91],'send':[71,76,83],'mute':[76,69,64],'split':[64,67,71]}[name]
        arr=np.zeros(len(t))
        for j,n in enumerate(notes):
            f=tone(n)
            y=(wave(t,f)+.173*wave(t,2.002*f,.21))*np.exp(-(6.23+.72*j)*t)*fade(t,.003,.29)
            place(arr,j*(.065 if name!='split' else .115),y*(.058 if name not in ['ping','ding'] else .044))
        if name in ['mute','play','send','split']:arr+=sfx('click')[1]*.92
        if name=='final':arr+=sfx('final')[1]*.78
        if name=='send':arr+=wave(t,860,111*np.exp(-29*t))*.059*np.exp(-16*t)*fade(t,.002,.25)
        return off,arr
    if name in ['lift','glide','pulse','pop']:
        q={'glide':.48,'lift':.67,'pulse':.42,'pop':.104}[name]
        k=t/q
        if name=='pop':
            arr=wave(t,435,14*np.exp(-56*t))*.121*np.exp(-k*2.7)
        elif name=='pulse':
            arr=wave(t,114,-9*np.exp(-25*t))*.114*np.exp(-7*t)
            place(arr,.20,arr.copy()*.54)
        else:
            off=q*.81
            arr=(.033*noise(t,[369,4400])+.021*wave(t,187,2*np.pi*144*q*k*k))*np.exp(-15*(k-.72)**2)
        return off,arr*fade(t,.002,.12)
    return sfx(name)
def mix():
    y=voice()
    save(y,'take')
    music=score()
    fs=np.zeros_like(music)
    for s in scenes:
        for i,name in s.fx:
            a,w=effect(name)
            assert np.max(np.abs(w))>.001,name
            if name in ['air','reverse','wind','glide','lift']:w*=db(-4.4)
            elif name in ['tick','click','tap','keys']:w*=db(-1.3)
            place(fs,(s.start+i)/F-a,stereo(w,gen.uniform(-.24,.24)))
    music*=(1.34-.42*smooth(np.clip((envelope(y,73)+34)/18,0,1),len(y)))[:,None]
    fs=room(fs,.185)*fade(np.arange(len(y))/S,.002,.42)[:,None]
    print('rms',vol(y),vol(music),vol(fs))
    save(fs,'foley');save(music,'music')
    track=stereo(y)+music+fs
    pk=ndimage.maximum_filter1d(np.max(abs(track),axis=1),size=1101)
    g=signal.sosfilt(signal.butter(1,105,fs=S,output='sos'),np.minimum(1,.824/np.maximum(pk,.01)))
    save(track*g[:,None],'mix')
if __name__=='__main__':mix()

