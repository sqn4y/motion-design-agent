import sys,os,subprocess as sp,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from edit import *
from rush import live,getframes
from gpu import surface,mattes
import studio as d, skia as sk,cv2, numpy as np
from itertools import repeat
out=base/'shots'
out.mkdir(exist_ok=True)
transform=mattes(d.actor_code)
def renderframe(s,i,raw=None):
    if s.id in live:
        file='rush/'+s.id+f'{i:03}'
        if raw is None:raw=cv2.cvtColor(cv2.resize(cv2.imread(file+'.jpg'),(1080,1920)),cv2.COLOR_BGR2BGRA)
        mask=cv2.imread(file+'.png',0)
        actor=transform(raw,mask,*d.camera(s,i))
    with d.stage(surface) as cv:
        cv.clear(d.ink)
        if s.id in live:
            cv.drawImage(actor,0,0)
            d.behind(s,i,mask)
            d.captions(s,i)
        else:d.artwork(s,i)
        if hasattr(d,'finish'):d.finish(s,i)
    return surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def grid(listing,save='preview',cols=5,w=252):
    pts=[]
    for group in listing.split():
        name,*stamps=group.split(',')
        s=sec[name]
        for t in stamps:pts.append((s,min(s.n-1,F(t))))
    h=round(w*16/9)
    canvas=np.zeros((((len(pts)+cols-1)//cols)*h,w*cols,3),'u1')
    for j,(s,i) in enumerate(pts):
        x=j%cols*w;y=j//cols*h
        canvas[y:y+h,x:x+w]=cv2.resize(renderframe(s,i),(w,h),interpolation=cv2.INTER_AREA)[:,:,:3]
    cv2.imwrite(save+'.jpg',canvas,[cv2.IMWRITE_JPEG_QUALITY,94])

ff=['ffmpeg','-hide_banner','-v','error','-y']
def encode(s):
    start=time.time()
    print('start',s.id,s.n,flush=True)
    file=out/(s.id+'.mp4')
    enc=sp.Popen(ff+['-f','rawvideo','-pix_fmt','bgra','-video_size','1080x1920','-framerate','30','-i','-','-filter_threads','2','-vf','scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','16.8','-threads','6','-g','60','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','90000',str(file)],stdin=sp.PIPE)
    seq=getframes(s) if s.id in live else repeat(None,s.n)
    try:
        for i,src in enumerate(seq):
            data=renderframe(s,i,src)
            enc.stdin.write(data.data)
    finally:
        enc.stdin.close();enc.wait()
    assert enc.returncode==0
    print(s.id,round(time.time()-start,1),flush=True)
def mux():
    dest.mkdir(exist_ok=True)
    (dest/'Субтитры').mkdir(exist_ok=True)
    for s in sections:
        probe=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(out/(s.id+'.mp4'))])
        assert int(probe)==s.n,(s.id,probe)
    concat=base/'shots.txt'
    concat.write_text(''.join(f"file 'shots/{s.id}.mp4'\nduration {s.d:.6f}\n" for s in sections),encoding='ascii')
    dst=dest/(title+'.mp4')
    sp.run(ff+['-f','concat','-safe','0','-i',str(concat),'-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-video_track_timescale','90000','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata:s:a:0','language=rus','-metadata','title='+title,str(dst)],check=True)
    (dest/'Субтитры'/(title+'.srt')).write_text(subtitles(),encoding='utf-8-sig')
    print(N,dst.stat().st_size)

if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='cast1':grid('ask,.23,.69,1.27,2.25,2.86 vpn,.3,.85,1.2,1.83 only,.66,1.35 what,.35,.96,1.83,2.88 example,.57,1.17,1.91 remote,.73,1.6',job)
        elif job=='cast2':grid('home,.99,1.86 return,.73,1.81,2.5 view,.3,.99,1.52,2.62 help,.68,1.29,2.23,3.54 send,.47,.97,1.48,1.82,2.95 close,.82,1.93',job)
        elif job.startswith('test='):grid(job[5:],'test',4,297)
        elif job=='mux':mux()
        elif job=='cast': 
            for id in live:encode(sec[id])
        elif job=='anim':
            for s in sections:
                if s.id not in live:encode(s)
        else:encode(sec[job])
