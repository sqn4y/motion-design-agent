import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import timeline as tl
import subprocess as sp
tl.scenes[:]=[s for s in tl.scenes if s.id not in ['what','rack','ip']]
tl.N=0
for s in tl.scenes:
    s.start=tl.N
    tl.N+=s.n
tl.title+=' — короткая версия'
import make as m,draw as d
work=tl.root/'short'
work.mkdir(exist_ok=True)
m.cl=work
base=d.setup
def zoom(s,i):
    (y,z,x,h),l,p=base(s,i)
    t=i/30
    q=0
    if s.id=='open':q=.14*(1-d.u(t,.1,.79))+.12*d.u(t,1.58,1.94)
    if s.id=='vpn':q=.12*(1-d.u(t,.22,.71))+.19*d.u(t,1.24,1.72)
    if s.id=='use':q=.17*d.u(t,1,1.33)
    if s.id=='help':q=.18*(1-d.u(t,.3,1.08))+.12*d.u(t,2.52,2.92)
    if s.id=='cta':q=.12*d.u(t,1.05,1.29)*(1-d.u(t,1.6,2.03))+.1*d.u(t,4.14,4.7)
    return (y-q*330,z+q,x,h),l,p
d.setup=zoom
for s in tl.scenes:
    if s.id in ['open','vpn','use','help','cta']:m.render(s)
import track
track.root=work
(work/'voice.f32').write_bytes((tl.root/'voice.f32').read_bytes()) if not (work/'voice.f32').exists() else None
track.mix()
tl.root=work
import captions
out=tl.out
(out/'Субтитры'/(tl.title+'.srt')).write_bytes((work/'voice.srt').read_bytes())
files=[]
for s in tl.scenes:
    sub='short' if (work/(s.id+'.mp4')).exists() else 'shots'
    files.append(f"file '{sub}/{s.id}.mp4'\nduration {s.n/30:.6f}\n")
Path('short.txt').write_text(''.join(files))
sp.run(m.ff+['-f','concat','-safe','0','-i','short.txt','-i','short/mix.wav','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',str(out/(tl.title+'.mp4'))],check=True)
print(tl.N)
