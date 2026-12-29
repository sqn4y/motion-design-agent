from cut import *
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
def voice(ver):
    src=np.fromfile(root/'voice.f32',np.float32)
    y=np.zeros(T*length(ver),np.float32)
    for start,s in spans(ver):
        for a,b,*_ in s.shots:
            i=s.src[a]*T
            x=src[i:i+(b-a)*T].copy()
            tm=np.arange(len(x))/S
            x*=fade(tm,.012,.022)
            y[(start+a)*T:(start+b)*T]=x
    # Compress strong syllables, lift quieter phrases, control room noise in gaps.
    q=envelope(y,82)
    fast=envelope(y,14)
    adj=np.clip((-27.5-q)*.62,-8,5)-np.clip((fast+20)*.4,0,4)
    adj-=np.clip((-43-fast)*.58,0,10)
    y*=db(smooth(adj,len(y)))
    y=norm(y,-17.5)
    y=.87*np.tanh(y/.87)
    return y
def export(ver,arr,name):
    wavfile.write(root/f'{ver}-{name}.wav',S,np.int16(np.clip(arr,-1,1)*32766))
if __name__=='__main__':
    for ver in versions:
        y=voice(ver)
        print(ver,vol(y))
        export(ver,y,'voice')

