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
from gpu import surface,mattes
render_layer=mattes(d.actor_code)
from capture import footage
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
        for i,src in enumerate(footage(s)):
            data=getarray(frame(s,i,src))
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
    sp.run(ff+['-f','concat','-safe','0','-i',str(concat),'-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','90000','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title='+title,str(dst)],check=True)
    print(N,dst.stat().st_size)


def frame(s,i,src=None):
    if src is None:
        i=min(s.n-1,int((i+2)/5)*5)
        src=cv2.cvtColor(cv2.imread('mask/'+s.id+f'{i:03}.jpg'),cv2.COLOR_BGR2BGRA)
        src=cv2.resize(src,(1080,1920))
    m=cv2.imread('mask/'+s.id+f'{i:03}.png',0)
    if s.id=='open' and i<5:
        knots=[
        [(0,76),(29,76),(74,83),(106,108),(132,108)],
        [(0,74),(30,73),(81,81),(107,110),(128,108)],
        [(0,87),(38,85),(84,94),(105,117),(132,110)],
        [(0,115),(43,113),(85,128),(104,146),(130,145)],
        [(0,177),(15,157),(55,152),(100,163),(132,167)]]
        a=np.zeros_like(m)
        pts=np.array(knots[i]+[(151,260),(0,260)],'i')+[0,360]
        cv2.fillPoly(a,[pts.astype('i')],255)
        m=np.maximum(m,cv2.GaussianBlur(a,(0,0),2+max(0,i-1)*1.57))
    d.plane=render_layer(src,m,*d.setup(s,i))
    with d.stage(surface) as cv:
        cv.clear(d.K)
        d.compose(s,i,src,m)
    return surface.makeImageSnapshot()
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='proof1':
            proof([('open',.01),('open',.49),('open',1.33),('open',2.73),('vpn',1.22),('vpn',2.06)],345,3,job)
        elif job.startswith('snap='):
            args=job[5:].split(',')
            proof([(k,float(v)) for k,v in zip(args[::2],args[1::2])],315,4,'snap')
        elif job=='mux':mux()
        elif job=='all':
            for s in scenes:render(s)
        else:render(by[job])

