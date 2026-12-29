import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import moderngl as gl,skia as sk
glctx=gl.create_standalone_context(require=330)
print(glctx.info['GL_RENDERER'],flush=True)
gpu=sk.GrDirectContext.MakeGL()
assert gpu is not None
gpu.setResourceCacheLimit(512*1024*1024)
surface=sk.Surface.MakeRenderTarget(gpu,sk.Budgeted.kNo,sk.ImageInfo.MakeN32Premul(1080,1920),4)
assert surface is not None
if __name__=='__main__':
    import make as m, time
    m.surface=surface
    t=time.time()
    for name in ['friends','feed','search','live']:
        for j in range(10):
            im=m.getarray(m.frame(m.by[name],j+32))
            if j==3:m.cv2.imwrite('test-'+name+'.jpg',m.cv2.resize(im,(315,560)))
        print(name,time.time()-t,flush=True)
        t=time.time()
