import sys,os,subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from edit import *
import numpy as np, cv2
cv2.setNumThreads(3)
cache=base/'rush'
cache.mkdir(exist_ok=True)
def getframes(s):
    if s.id=='what' and len(s.frames)==s.n:
        import types
        boundary=s.ranges[1][0]
        for take in [s.frames[:boundary],s.frames[boundary:]]:
            yield from getframes(types.SimpleNamespace(frames=take,n=len(take),id='partial'))
        return
    first=s.frames[0];last=s.frames[-1]
    cmd=['ffmpeg','-nostdin','-v','error','-ss',str(first/30),'-threads','4','-i',str(movie),'-an','-sn','-frames:v',str(last-first+1),'-filter_threads','3','-vf','fps=30,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=bgra','-pix_fmt','bgra','-f','rawvideo','-']
    dec=sp.Popen(cmd,stdout=sp.PIPE,bufsize=2**24)
    j=0
    try:
        for i in range(first,last+1):
            data=dec.stdout.read(1080*1920*4)
            if len(data)<1080*1920*4:raise IOError('Decode error '+str(i))
            if s.frames[j]!=i:continue
            yield np.frombuffer(data,'u1').reshape(1920,1080,4)
            j+=1
    finally:
        dec.stdout.close()
        dec.wait()
    assert j==s.n and dec.returncode==0
live=['ask','vpn','only','what','example','remote','home','return','view','help','send','close']
if __name__=='__main__':
    import onnxruntime as ort
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=3
    opt.enable_mem_pattern=False
    opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    ses=ort.InferenceSession('../v3/matte.onnx',sess_options=opt,providers=['DmlExecutionProvider','CPUExecutionProvider'])
    print(ses.get_providers(),flush=True)
    for id in live:
        if len(sys.argv)>1 and id not in sys.argv[1:]: continue
        s=sec[id]
        print(id,s.n,flush=True)
        for i,raw in enumerate(getframes(s)):
            if not i or s.frames[i]-s.frames[i-1]>3:
                states=[np.zeros((1,1,1,1),'f') for _ in range(4)]
            bgr=cv2.resize(raw,(540,960),interpolation=cv2.INTER_AREA)
            rgb=np.ascontiguousarray(bgr[:,:,2::-1].transpose(2,0,1)[None],np.float32)/255
            data=dict(zip([it.name for it in ses.get_inputs()],[rgb,*states,np.array([.50],dtype=np.float32)]))
            _,a,*states=ses.run(None,data)
            m=np.uint8(np.clip((a[0,0]-.008)/.98,0,1)*255)
            cv2.imwrite('rush/'+id+f'{i:03}.png',m,[cv2.IMWRITE_PNG_COMPRESSION,1])
            cv2.imwrite('rush/'+id+f'{i:03}.jpg',bgr,[cv2.IMWRITE_JPEG_QUALITY,97])
