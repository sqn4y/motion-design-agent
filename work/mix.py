from sound import *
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
def music(ver):
    N=length(ver)*T
    arr=np.zeros((N,2),np.float32)
    mel=arr.copy()
    beat=.6
    kick,snare,hat=drums()
    notes=[(40,[55,59,62,66]),(36,[55,59,62,64]),(33,[52,55,59,60]),(38,[54,57,62,64])]
    seq=[0,1,2,3,0,1,2,3,1,3,0,0,1,2,0,3]
    starts={s.id:start/F for start,s in spans(ver)}
    last=starts['end']
    offset=.8 if ver=='short' else .2
    for bar in range(-1,int(N/S/2.4)+2):
        a=offset+bar*beat*4
        if a>=last-.12:break
        base,ch=notes[seq[bar%len(seq)] if bar>=0 else 0]
        if a>=starts['use']-1.0:base,ch=notes[[1,3,0,2][int((a-starts['use']+1)/2.4)%4]]
        for k,n in enumerate(ch):
            place(mel,a-.2+k*.03,stereo(instrument(n,'pad')*.067,(-1)**k*.59))
        for j in ([0,2.5] if bar%2==0 else [0,1.75,3]):
            place(arr,a+j*beat,stereo(instrument(base if j!=3 else base+12,'bass')*(.47 if j==0 else .24)))
        # Syncopated electric piano and tucked sixteenth notes
        for k,n in enumerate(ch):
            place(mel,a+.009*k,stereo(instrument(n,'key')*(.25 if k==3 else .155),-.32+.2*k))
        for k,j in enumerate([.75,1.5,2.5,3.25,3.5]):
            if bar%4==3 and k>1:continue
            if (bar%8 in (2,3,6,7)) or (k in (1,3) and bar>=0):
                n=ch[[1,3,2,1,0][k]]+(12 if k==3 or (k==1 and bar%2==0) else 0)
                place(mel,a+beat*j,stereo(instrument(n,'plink')*[.12,.15,.115,.115,.105][k],(.6 if k%2 else -.46)))
        if bar<0:continue
        if a<starts['lesson']-1 and ver=='short':continue
        if a<6 and ver=='long':continue
        for j in ([0,1.5,2.75] if bar%4==2 else [0,2.5]):
            place(arr,a+beat*j,stereo(kick*.87))
        for j in [1,3]:
            place(arr,a+beat*j+.009,stereo(snare*.22,.09))
        for j in range(8):
            place(arr,a+j*.5*beat+.016*(j%2),stereo(hat*(.066 if j%2 else .036),gen.uniform(-.6,.6)))
    for k,n in enumerate([36,55,59,62,64,71]):
        place(mel,last+.018*k,stereo(instrument(n,'key')*.28,(-1)**k*.2))
        place(mel,last+.018*k,stereo(instrument(n,'pad')*.084,(-1)**k*.48))
    for k,n in enumerate([52,55,59,64]):
        place(mel,last+1.08+.012*k,stereo(instrument(n,'key')*.24,(-1)**k*.33))
    place(mel,last+3.46,stereo(instrument(40,'bass')*.54))
    place(mel,last+3.46,stereo(instrument(64,'key')*.28))
    for delay,amount in [(.031,.094),(.45,.24),(.9,.115),(1.35,.055)]:
        place(arr,delay,mel[:,::-1]*amount)
    arr+=mel
    tm=np.arange(N)/S
    env=np.ones(N)
    for start,s in spans(ver):
        for i,event in s.fx:
            if event in ('stop','final') or (s.id=='give' and event=='fall'):
                a=start/F+i/F
                env*=1-.88*soft((tm-a+.15)/.2)*soft((a+1.45-tm)/.42)
    env*=fade(tm,.15,.72)
    arr=norm(filt(arr,34,'high'),-28.8)
    return arr*env[:,None]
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
def build(ver):
    y=voice(ver)
    export(ver,y,'voice')
    m=music(ver)
    fx=np.zeros_like(m)
    rng=np.random.default_rng(995)
    for start,s in spans(ver):
        for fr0,ev in s.fx:
            off,x=sfx(ev)
            place(fx,(start+fr0)/F-off,stereo(x,rng.uniform(-.33,.33)))
    fx*=fade(np.arange(len(y))/S,.003,.33)[:,None]
    print(ver,'voice',vol(y),'music',vol(m),'fx',vol(fx))
    exp=stereo(y)+m+fx
    # Short lookahead limiter
    peak=ndimage.maximum_filter1d(np.max(abs(exp),axis=1),size=1101)
    gain=np.minimum(1,.83/np.maximum(peak,.01))
    gain=signal.sosfilt(signal.butter(1,105,fs=S,output='sos'),gain)
    export(ver,exp*gain[:,None],'mix')
if __name__=='__main__':
    for ver in versions:build(ver)

