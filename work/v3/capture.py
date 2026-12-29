from pathlib import Path
import sys,time,os,subprocess as sp
sys.path.insert(0,str(Path(__file__).parent))
from timeline import *
import numpy as np, cv2
os.chdir(root)
cv2.setNumThreads(3)
cache=root/'mask';cache.mkdir(exist_ok=True)
def footage(s):
    first=s.map[0];last=s.map[-1];n=last-first+1
    ff=['ffmpeg','-hide_banner','-v','error','-ss',str(first/F),'-threads','4','-i',str(movie),'-an','-sn','-frames:v',str(n),'-filter_threads','3','-vf','fps=30,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=bgra','-pix_fmt','bgra','-f','rawvideo','-']
    dec=sp.Popen(ff,stdout=sp.PIPE,bufsize=2**24)
    j=0
    try:
        for i in range(first,last+1):
            data=dec.stdout.read(1080*1920*4)
            if len(data)<1080*1920*4:raise IOError('Decode error '+str(i))
            if s.map[j]!=i:continue
            yield np.frombuffer(data,'u1').reshape(1920,1080,4)
            j+=1
    finally:
        dec.stdout.close()
        dec.wait()
    assert j==s.n and dec.returncode==0
def prep(s,session):
    print('start',s.id,s.n,flush=True)
    t0=time.time()
    keys=[it.name for it in session.get_inputs()]
    prev=None
    for j,im in enumerate(footage(s)):
        if j==0 or s.map[j]-s.map[j-1]>12:
            states=[np.zeros((1,1,1,1),'f') for _ in range(4)]
            prev=None
        bgr=cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA)
        arr=np.ascontiguousarray(bgr[:,:,2::-1].transpose(2,0,1)[None],np.float32)/255
        data=dict(zip(keys,[arr,*states,np.array([.50],dtype=np.float32)]))
        fore,a,*states=session.run(None,data)
        a=np.clip(a[0,0],0,1)
        if prev is not None:
            a+=np.clip((prev-a)*.22,-.033,.033)
        prev=a
        m=np.uint8(np.clip((a-.035)/.937,0,1)*255)
        cv2.imwrite(str('mask/'+s.id+f'{j:03}.png'),m,[cv2.IMWRITE_PNG_COMPRESSION,2])
        if j%5==0 or j==s.n-1:
            cv2.imwrite(str('mask/'+s.id+f'{j:03}.jpg'),bgr,[cv2.IMWRITE_JPEG_QUALITY,96])
    print(s.id,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    import onnxruntime as ort
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=4
    opt.enable_mem_pattern=False
    opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    ses=ort.InferenceSession('matte.onnx',sess_options=opt,providers=['DmlExecutionProvider','CPUExecutionProvider'])
    for s in scenes:
        if len(sys.argv)==1 or s.id in sys.argv[1:]:prep(s,ses)

