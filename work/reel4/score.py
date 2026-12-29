import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from voice import *
def space(x,k=.24):
    z=x.copy()
    for c in [0,1]:
        t=time(1.7)
        ir=gen.normal(size=len(t))*fade(t,.036,.25)*np.exp(-3.65*t)
        ir=filt(ir,[180,5350],'band')
        ir/=np.linalg.norm(ir)
        z[:,c]+=k*signal.fftconvolve(x[:,c],ir)[:len(x)]
    return z
@lru_cache(None)
def pluck(n):
    t=time(2.07)
    f=tone(n)
    v=wave(t,f,1.33*np.exp(-10*t)*wave(t,f*1.999))
    v+=wave(t,2.006*f,.2)*.34*np.exp(-4.4*t)+.21*wave(t,3.008*f)*np.exp(-7.3*t)
    v+=noise(t,[1430,4720])*.073*np.exp(-81*t)
    return (v+.53*wave(t,.997*f))*fade(t,.004,.26)*np.exp(-3.82*t)
@lru_cache(None)
def bass(n,d):
    t=time(d+.04)
    f=tone(n)
    phase=2*pi*f*t-3.1*np.exp(-99*t)
    x=np.sin(phase)+.44*np.sin(phase*2+.57)+.22*np.sin(phase*3)*np.exp(-4*t)
    return np.tanh(x*1.18)*fade(t,.007,.08)*np.exp(-1.27*t)
pi=np.pi
def beat():
    # 21 bars from the first server reveal to the final accent.
    entry=sec['server'].start/30
    finish=(sec['close'].start+sec['close'].index(243.46))/30
    beat=(finish-entry)/84
    bar=beat*4
    chords=[(30,[54,61,64,68],[73,80,76,75,73]), (26,[50,57,61,66],[76,73,69,68,73]),
            (33,[52,57,61,68],[76,80,83,81,76]), (28,[52,59,64,66],[71,68,76,75,71])]
    a=np.zeros((N*T,2));p=a.copy(); dr=a.copy();low=a.copy()
    k,s,h=drums()
    t=time(.38)
    clap=noise(t,[1100,6400])*fade(t,.002,.07)*np.exp(-24*t)
    for when in [.009,.025,.039]:clap+=noise(t,[900,4400])*.52*np.exp(-((t-when)/.006)**2)
    brush=noise(t,[6310,13300])*fade(t,.016,.06)*np.exp(-14*t)
    for i in range(-4,22):
        at=entry+bar*i
        r,ch,lead=chords[i%4 if i<21 else 0]
        if i==20:r,ch,lead=chords[3]
        if i==21:lead=[73]
        # Muted electric keys and an airy sustained fifth.
        for j,n in enumerate(ch):
            pan=(-1)**j*.47
            place(p,at-.48,stereo(instrument(n,'pad')*.32,pan))
            place(a,at+.013*j,stereo(pluck(n)*.42,pan))
            if i>=0 and i not in (7,10,16,20,21):
                place(a,at+beat*(2.501+.025*j),stereo(pluck(n)*.20,-pan))
        positions=((.009,.75,1.47,2.47,3.51),(0,.5,1.79,2,3.25),(.01,.49,1.47,2.48,3),(.48,1.,1.51,2.7,3.02))[i%4]
        for j,n in enumerate(lead):
            if (i<0 or i in [3,6,9,10,15,16,19,20]) and j>1:continue
            if (i in [4,5,12,13]):n-=12
            when=at+beat*positions[j]
            vel=[.68,.37,.45,.53,.42][j]
            place(a,when,stereo(pluck(n)*vel,gen.uniform(-.27,.27)))
            for rep in [1,2]:place(a,when+rep*beat*.75,stereo(pluck(n)*vel*.26**rep,.53*(-1)**rep))
        if i<0:continue
        kicks=([(0,1.12),(1.54,.8),(2.77,.68)],[(0,1.53),(1.78,.44),(2.49,1.1),(3.54,.43)],[(0,1.48),(2.01,.71),(3.48,.46)],[(0,1.68),(1.75,.71),(2.55,.93)])[i%4]
        if i in (4,8,14,20,21):kicks=[(0,2.16)]
        for j,(when,dur) in enumerate(kicks):
            pos=at+beat*when
            place(low,pos+.017,stereo(bass(r+(7 if j==3 else 0),beat*dur)))
            if i!=20:place(dr,pos,stereo(k*(1.55 if j==0 else .96)))
        if i in [4,14,20,21]:continue
        for n in ([2] if i in [0,1,7,8,9,16,17] else [1,3]):
            pos=at+n*beat+.009
            place(dr,pos,stereo(.63*s))
            place(dr,pos-.009,stereo(.27*clap,-.51))
            place(dr,pos+.006,stereo(.22*clap,.48))
        for j in range(8):
            if i%2==1 and j in [2,5]:continue
            pos=at+beat*(j/2+.033*(j%2))+gen.uniform(-.004,.003)
            place(dr,pos,stereo(h*gen.uniform(.114,.205),.23*np.sin(1.86*j)))
            if i%4==3 and j in [3,7]:place(dr,pos+beat*.24,stereo(.093*h,.41))
            if j in [1,5]:place(dr,pos,stereo(.108*brush,-.24))
    t=np.arange(len(a))/S
    duck=(1-.22*np.exp(-np.mod(t-entry,bar)*10))[:,None]
    keys=space(filt(norm(a,-30.7),[115,4310],'band'),.55)
    pads=norm(filt(p,[107,1020],'band'),-34)
    base=duck*(keys+pads)+norm(low,-32.6)+norm(dr,-32.5)
    intro=norm(filt(base,670),-29.4)
    evolve=soft((t-entry+.87)/.97)[:,None]
    # Drop out briefly before the definition and the comment.
    music=intro*(1-evolve)+base*evolve
    gain=1-.70*soft((t-5.31)/.36)*(1-soft((t-6.42)/.18))
    gain*=1-.56*soft((t-45.28)/.29)*(1-soft((t-46.79)/.26))
    gain*=.72+.28*soft(t/5.2)
    return norm(filt(music,31,'high'),-28.45)*(fade(t,.32,.82)*gain)[:,None]

def foley(kind):
    t=time(1.47)
    a=t*0
    off=0
    if kind in ['air','riser','lift','swipe','paper','rip']:
        off,width={'air':(.164,.116),'riser':(.43,.29),'lift':(.57,.298),'swipe':(.19,.135),'paper':(.134,.097),'rip':(.29,.169)}[kind]
        p=(t-off)/width
        x=noise(t,[140,1280])+.25*noise(t,[2120,7930])
        if kind in ['paper','rip']:x=x*.50+noise(t,[1180,5830])*.65*(.4+.37*wave(t,39,9*wave(t,6))+.22*wave(t,89))
        if kind in ['swipe','air']:x+=1.34*wave(t,64,-12*np.exp(-14*(t-off+.14)))
        if kind in ['lift','riser']:x+=.65*wave(t,129,211*t*t)
        a+=x*.044*np.exp(-p*p*1.73)
    elif kind in ['chord','ping','send','finish','split']:
        notes={'chord':[73,78],'ping':[85,90],'send':[73,80,85],'split':[66,73],'finish':[54,61,66,73,80]}[kind]
        for j,n in enumerate(notes):
            f=tone(n)
            x=wave(t,f,.73*wave(t,f*2.0)*np.exp(-22*t))
            x=(x+.12*wave(t,f*3))*np.exp(-(3.5+j*.52)*t)*fade(t,.002,.22)
            place(a,j*(.048 if kind!='finish' else .073),x*.051)
        if kind in ['split','send']:a+=sfx('tap')[1][:len(t)]
        if kind=='finish':a+=sfx('low')[1][:len(t)]*.92
        if kind=='send':a+=wave(t,850,132*np.exp(-27*t))*.062*np.exp(-15*t)*fade(t,.002,.2)
    elif kind in ['drop','stamp','shutter']:
        a+=sfx('low')[1][:len(t)]*(1 if kind=='drop' else .73)
        if kind in ['stamp','shutter']:
            a+=sfx('snap')[1][:len(t)]*.88
            a+=noise(t,[280,4500])*.079*np.exp(-43*t)
            if kind=='shutter':
                place(a,.098,noise(t,[1600,7720])*.11*np.exp(-63*t))
                a+=wave(t,637,-11*np.exp(-31*t))*.027*np.exp(-10*t)
    elif kind in ['pop','zap','scan']:
        if kind=='pop':a+=wave(t,604,39*np.exp(-49*t))*.108*np.exp(-20*t)
        if kind=='zap':
            x=np.tanh(2.4*wave(t,101,-52*np.exp(-33*t)))
            a+=(x*.103+.054*noise(t,[300,5300]))*np.exp(-12*t)*np.sign(wave(t,46)+.34)
        if kind=='scan':
            a+=wave(t,473,1350*t*t)*.038*np.exp(-6*t)*fade(t,.01,.38)
            a+=noise(t,[1310,7400])*.022*np.exp(-8*t)
    elif kind=='three':
        for j in range(3):place(a,j*.13,sfx('tick')[1]*1.12)
    else:return sfx(kind)
    return off,a*fade(t,.001,.12)
def build():
    y=wavfile.read('speech.wav')[1].astype(float)/32768
    music=beat();fs=np.zeros_like(music)
    for s in sections:
        for i,k in s.fx:
            off,x=foley(k)
            assert np.max(abs(x))>.001,k
            if k in ['air','swipe','paper','rip','riser','lift']:x*=.76
            if k in ['tap','tick','keys','click']:x*=.83
            if k in ['zap','split']:x*=.79
            place(fs,(s.start+i)/30-off,stereo(x,gen.uniform(-.31,.31)))
    fs=space(fs,.22)*fade(np.arange(len(y))/S,.001,.46)[:,None]
    music*=(1.34-.50*smooth(np.clip((envelope(y,57)+38)/20,0,1),len(y)))[:,None]
    print('rms',vol(y),vol(music),vol(fs))
    write(fs,'fx'); write(music,'music')
    track=stereo(y)+music+fs
    pk=ndimage.maximum_filter1d(np.max(abs(track),axis=1),size=1101)
    g=signal.sosfilt(signal.butter(1,105,fs=S,output='sos'),np.minimum(1,.825/np.maximum(pk,.01)))
    write(track*g[:,None],'mix')
if __name__=='__main__':build()
