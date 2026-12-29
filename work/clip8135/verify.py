from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from edit import *
from rush import live
import re,subprocess as sp,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
video=dest/(title+'.mp4')
track=dest/'Субтитры'/(title+'.srt')
cover=dest/'Обложки'/(title+'.jpg')
assert cv2.imdecode(np.frombuffer(cover.read_bytes(),np.uint8),1).shape==(1920,1080,3)
data=track.read_text(encoding='utf-8-sig')
assert data==subtitles()
times=re.findall(r'(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)',data)
assert all(a<b for a,b in times) and times[0][0]==smpte(0) and times[-1][-1]==smpte(N)
assert all(t[1]==u[0] for t,u in zip(times,times[1:]))
pts=sp.check_output(['ffprobe','-v','error','-select_streams','v','-of','csv=p=0','-show_entries','packet=pts',str(video)]).decode().splitlines()
pts=sorted(int(k.split(',')[0]) for k in pts if k)
assert pts==list(range(0,3000*N,3000)),pts[-6:]
print(len(times),'captions',times[-1])
print(len(pts),'frames')
assert live==['intro'] and sec['look'].start==150
print([str(p)+'  '+str(p.stat().st_size) for p in (video,cover,track)],flush=True)
seq=base/'graphics_only.txt'
seq.write_text(''.join(f"file 'shots/{s.id}.mp4'\nduration {s.d:.6f}\n" for s in sections if s.id not in live),encoding='ascii')
def checksums(main):
    args=['-i',str(video),'-vf','trim=start_frame=150'] if main else ['-f','concat','-safe','0','-i',str(seq)]
    out=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4']+args+['-map','0:v:0','-an','-pix_fmt','yuv420p','-fps_mode','passthrough','-f','framemd5','-'])
    return [l.split(b',')[-1] for l in out.splitlines() if not l.startswith(b'#')]
with ThreadPoolExecutor(max_workers=2) as pool:
    full, only=pool.map(checksums,[True,False])
print(len(full),len(only),sum(a==b for a,b in zip(full,only)))
assert full==only and len(full)==N-150
print('Frame 150 through',N-1,'exactly match the graphics-only renders.')
