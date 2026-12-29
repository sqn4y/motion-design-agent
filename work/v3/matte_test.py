import os,time,sys,cv2,numpy as np,onnxruntime as ort
opt=ort.SessionOptions()
opt.intra_op_num_threads=4
opt.enable_mem_pattern=False
opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
s=ort.InferenceSession('matte.onnx',sess_options=opt,providers=['DmlExecutionProvider','CPUExecutionProvider'])
print(s.get_providers(),flush=True)
cap=cv2.VideoCapture(str(next(__import__('pathlib').Path('../../Исходники').glob('copy_1F27*'))))
cap.set(cv2.CAP_PROP_POS_MSEC,10500)
states=[np.zeros((1,1,1,1),'f') for _ in range(4)]
st=time.time()
for i in range(32):
 ok,frame=cap.read()
 rgb=cv2.resize(frame,(540,960))[:,:,::-1].transpose(2,0,1)[None].astype('f')/255
 data=dict(zip([i.name for i in s.get_inputs()],[rgb,*states,np.array([.50],dtype=np.float32)]))
 fc,m,*states=s.run(None,data)
 if i in (0,10,31):
    print(time.time()-st,flush=True)
    bgr=cv2.resize(frame,(540,960))
    bg=np.array([210,64,130])[None,None,:]
    a=m[0,0,:,:,None]
    im=bgr*a+(1-a)*bg
    cv2.imwrite(f'seg{i}.jpg',np.uint8(np.hstack((bgr,im))))

