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
pi=np.pi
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


def soundtrack():
    y=wavfile.read('speech.wav')[1].astype(float)/32768
    bed=wavfile.read('bed.wav')[1].astype('f')
    dry=wavfile.read('foley.wav')[1].astype('f')
    t=np.arange(len(y))/S
    music=np.pad(bed,((0,len(y)-len(bed)),(0,0)))
    # Smooth the level of the three instrumental sections. The two-beat rest stays silent.
    weights=np.interp(t,[0,8.35,8.7,10.58,10.92,12,25.9,26.24,45,57.4,59.6,61,67.5,68.2,69.1],[1.10,1.08,.44,.49,1.15,1.10,1.06,.794,.74,.72,1.8,2.4,2.4,.74,.53])
    music*=(weights*fade(t,.05,.79))[:,None]
    music=filt(music,38,'high')
    music=norm(music,-28.95)
    music*=(1.34-.45*smooth(np.clip((envelope(y,57)+38)/20,0,1),len(y)))[:,None]
    fs=np.zeros_like(music)
    def sample(a,b,peak):
        z=dry[round(a*S):round(b*S)]
        return z*db(peak)/np.max(np.abs(z))*fade(np.arange(len(z))/S,.005,.033)
    stock={'shutter':(.23,.57,.06,-14.5),'rip':(1.93,2.56,.23,-16),'paper':(5.56,6.17,.23,-17),'stamp':(14.55,15.56,.61,-14),'click':(7.67,8.09,.12,-19),'bell':(17.5,19.82,.11,-19)}
    for s in sections:
        for i,k in s.fx:
            now=(s.start+i)/30
            if (s.id,k) in [('snow','chord'),('truth','chord')]: k='bell'
            if k in stock:
                a,b,off,level=stock[k]
                place(fs,now-off,stereo(sample(a,b,level),gen.uniform(-.17,.17)))
            if k=='bell':continue
            off,x=foley(k)
            assert np.max(abs(x))>.001,k
            if k in ['air','swipe','paper','rip','riser','lift']:x*=.60
            if k in ['tap','tick','keys','click']:x*=.9
            if k in ['zap','split','shutter','stamp']:x*=.75
            place(fs,now-off,stereo(x,gen.uniform(-.27,.27)))
    fs=space(fs,.16)*fade(t,.001,.46)[:,None]
    print('rms',vol(y),vol(music),vol(fs))
    write(fs,'fx'); write(music,'music')
    track=stereo(y)+music+fs
    pk=ndimage.maximum_filter1d(np.max(abs(track),axis=1),size=1101)
    g=signal.sosfilt(signal.butter(1,105,fs=S,output='sos'),np.minimum(1,.82/np.maximum(pk,.01)))
    write(track*g[:,None],'mix')
if __name__=='__main__':soundtrack()
