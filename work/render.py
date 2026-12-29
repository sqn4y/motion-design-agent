from motion import *
import subprocess as sp,sys,time
ff=['ffmpeg','-hide_banner','-v','error','-y']
clips=root/'clips'
clips.mkdir(exist_ok=True)
def render(s):
    st=time.time()
    print('start',s.id,s.n,flush=True)
    file=clips/(s.id+'.mp4')
    dec=sp.Popen(ff+['-ss','%.6f'%(s.src[0]/F),'-threads','3','-i',str(src),'-an','-sn','-frames:v',str(s.src[-1]-s.src[0]+1),'-filter_threads','2','-vf','fps=30,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=rgb24','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE,bufsize=2**23)
    enc=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgb24','-video_size','1080x1920','-framerate','30','-i','-','-filter_threads','2','-vf','scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-codec:v','libx264','-preset','veryfast','-crf','16.7','-threads','5','-g','60','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','90000',str(file)],stdin=sp.PIPE)
    j=0
    try:
        for i in range(s.src[0],s.src[-1]+1):
            data=dec.stdout.read(W*H*3)
            if len(data)!=W*H*3:raise IOError('incomplete frame %d'%i)
            if i!=s.src[j]:continue
            frame=np.frombuffer(data,'uint8').reshape((H,W,3))
            outimg=shot(frame,s,j)
            enc.stdin.write(outimg.tobytes())
            j+=1
    finally:
        dec.stdout.close()
        enc.stdin.close()
        dec.wait()
        enc.wait()
    assert enc.returncode==dec.returncode==0
    assert j==s.n
    print(s.id,'%.1f s'%(time.time()-st),j,'frames',flush=True)
def mux(ver):
    srt=root/(ver+'.srt')
    subs=out/'Субтитры'
    subs.mkdir(exist_ok=True)
    (subs/(titles[ver]+'.srt')).write_bytes(srt.read_bytes())
    lst=root/(ver+'-clips.txt')
    lst.write_text(''.join(f"file 'clips/{k}.mp4'\nduration {sc[k].n/30:.6f}\n" for k in versions[ver]),encoding='ascii')
    dst=out/(titles[ver]+'.mp4')
    cmd=ff+['-f','concat','-safe','0','-i',str(lst),'-i',str(root/(ver+'-mix.wav')),'-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','90000','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart','-metadata','title='+titles[ver],str(dst)]
    sp.run(cmd,check=True)
    print(ver,'ok',dst.stat().st_size,flush=True)
if __name__=='__main__':
    args=sys.argv[1:]
    for k in args:
        if k in versions:mux(k)
        elif k=='main':
            for j in versions['short']:render(sc[j])
        elif k=='rest':
            for j in versions['long']:
                if j not in versions['short']:render(sc[j])
        else:render(sc[k])

