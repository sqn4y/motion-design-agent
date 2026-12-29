from pathlib import Path
import sys,time,subprocess as sp
sys.path.insert(0,str(Path(__file__).parent))
from timeline import *
import draw as d
import skia as sk
import numpy as np, cv2
from functools import lru_cache
import os,json
os.chdir(root)
cl=root/'shots';cl.mkdir(exist_ok=True)
@lru_cache(maxsize=2)
def first(s):
    buf=root/(s.id+'.bgra')
    if not buf.is_file() or buf.stat().st_size!=s.n*1920*1080*4:
        sp.run(ff+['-ss',str(s.map[0]/F),'-i',str(movie),'-frames:v',str(s.n),'-vf','fps=30,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=bgra','-an','-pix_fmt','bgra','-f','rawvideo',str(buf)],check=True)
    return np.memmap(buf,np.uint8,'r',shape=(s.n,1920,1080,4))
try:
    from gpu import surface
except Exception as error:
    print('Fallback to CPU',error,flush=True)
    surface=sk.Surface(1080,1920)
def frame(s,i):
    F0=i+s.start
    with d.stage(surface) as cv:
        cv.clear(d.K)
        if F0<270:
            assert s.id in ('cold','live')
            d.live(s,i,first(s)[i])
        else:
            assert s.id not in ('cold','live') and s.tone!='live'
            getattr(d,s.id)(i/F)
        d.titles(s,i)
        if s.id=='question' and i>s.n-12:
            d.box(0,0,1080,1920,d.K,a=d.sm((i-s.n+12)/11))
    return surface.makeImageSnapshot()
def getarray(im):
    return im.toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def proof(points,w=252,ncol=5,save='preview'):
    h=round(w*1920/1080)
    grid=np.zeros((h*((len(points)+ncol-1)//ncol),w*ncol,3),np.uint8)
    for j,(id,t) in enumerate(points):
        s=by[id]; i=min(s.n-1,max(0,round(t*30)))
        im=getarray(frame(s,i))
        x=j%ncol*w; y=j//ncol*h
        grid[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)[:,:,:3]
    cv2.imwrite(save+'.jpg',grid,[cv2.IMWRITE_JPEG_QUALITY,94])
ff=['ffmpeg','-hide_banner','-v','error','-y']
def render(s):
    start=time.time()
    print('start',s.id,s.n,flush=True)
    dst=cl/(s.id+'.mp4')
    enc=sp.Popen(ff+['-f','rawvideo','-pix_fmt','bgra','-video_size','1080x1920','-framerate','30','-i','-','-filter_threads','2','-vf','scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','16.4','-threads','5','-g','60','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','90000',str(dst)],stdin=sp.PIPE)
    try:
        for i in range(s.n):
            data=getarray(frame(s,i))
            enc.stdin.write(data.data)
    finally:
        enc.stdin.close();enc.wait()
    assert enc.returncode==0
    print(s.id,round(time.time()-start,1),flush=True)
def mux():
    out.mkdir(exist_ok=True)
    (out/'Субтитры').mkdir(exist_ok=True)
    (out/'Субтитры'/(title+'.srt')).write_bytes((root/'voice.srt').read_bytes())
    for s in scenes:
        file=cl/(s.id+'.mp4')
        probe=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(file)])
        assert int(probe)==s.n,(s.id,probe)
    concat=root/'all.txt'
    concat.write_text(''.join(f"file 'shots/{s.id}.mp4'\nduration {s.n/F:.6f}\n" for s in scenes),encoding='ascii')
    dst=out/(title+'.mp4')
    sp.run(ff+['-f','concat','-safe','0','-i',str(concat),'-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','90000','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title='+title+'?',str(dst)],check=True)
    print(N,dst.stat().st_size)
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='proof1':
            proof([('cold',1.72),('live',1.2),('live',4.04),('live',6.2),('friends',1.45),('friends',2.92),('friends',5.04),('feed',.6),('feed',2.5),('search',1.33),('search',2.12),('suspect',1),('suspect',2.93),('eye',2.58),('eye',4.35)],save=job)
        elif job=='mux':mux()
        elif job=='all':
            for s in scenes:render(s)
        else:render(by[job])

