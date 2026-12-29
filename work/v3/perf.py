import sys
sys.path.insert(0,'.')
from make import *
s=by['open']
p=d.pen
def simple(c,w=0,a=1,blur=0):return p(c,w,a)
for name,new in [('start',None),('pen',simple),('perspective',lambda *a:None),('panel',lambda *a:None),('person',lambda *a:None),('shader',lambda *a,**k:None)]:
    setattr(d,name,new)
    t=time.time()
    for i in [35,45,50]:outim=getarray(frame(s,i))
    print(name,round(time.time()-t,3))
    cv2.imwrite('perf'+name+'.jpg',cv2.resize(outim,(270,480)))
