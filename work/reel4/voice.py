import sys,subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from synth import *
def write(x,name):
    wavfile.write(name+'.wav',S,np.int16(np.clip(x,-1,1)*32766))
def dub():
    src=np.fromfile('raw.f32','f')
    # Shape the low end and lift consonants before voice levelling.
    src=filt(src,72,'high',2)
    src=src-.123*filt(src,[168,342],'band')+.168*filt(src,[2050,4840],'band')
    src=filt(src,15800,order=3)
    y=np.zeros(T*N,'f')
    for s in sections:
        for j,a,b,count in s.ranges:
            x=src[a*T:b*T].copy()
            tm=np.arange(len(x))/S
            x*=fade(tm,.006,.02)
            if s.id=='help':
                dist=tm[-1]-tm
                k=soft((dist-.212)/.033)
                x=filt(x,1850,order=4)*(1-k)+x*k
                x*=soft((dist-.196)/.023)
            if a==F(118.90):
                x*=soft((119.683-a/30-tm)/.045)
            if b-a!=count:
                # The leading and trailing room tone protect the consonants during WSOLA.
                x=np.pad(x,(3200,4800))
                cmd=['ffmpeg','-hide_banner','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af','atempo=%.8f'%((b-a)/count),'-f','f32le','-']
                x=np.frombuffer(sp.check_output(cmd,input=np.asarray(x,'f').tobytes()),'f')
                q=round(3200*count/(b-a))
                x=np.pad(x[q:q+T*count],(0,max(0,q+T*count-len(x))))
                x*=fade(np.arange(len(x))/S,.004,.008)
            y[(s.start+j)*T:(s.start+j+count)*T]=x
    q=envelope(y,99); fast=envelope(y,18)
    adj=np.clip((-25-q)*.71,-8,6)-np.clip((fast+20)*.4,0,4)
    adj-=np.clip((-43-fast)*.58,0,12)
    y*=db(smooth(adj,len(y)))
    sib=envelope(filt(y,5520,'high'),17)
    y-=smooth(np.clip((sib+37)*.029,0,.4),len(y))*filt(y,5650,'high',order=1)
    y=norm(y,-17.35)
    y=.95*np.tanh(y/.95)
    return y
if __name__=='__main__':
    y=dub()
    print(vol(y))
    write(y,'speech')
