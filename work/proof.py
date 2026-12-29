from motion import *
import traceback
imgs=[np.asarray(Image.open(root/(name+'.png')).convert('RGB')) for name in ['start','example','h2','last']]
pairs=[('hook',10.7),('hook',12.46),('hook',13.37),('lesson',31.7),('lesson',32.9),('lesson',33.89),('coding',39.72),('purpose',16.96),('purpose',19.12),('practice',22.42),('practice',23.55),('practice',24.93),('maybe',53.1),('give',58.27),('time',72.45),('sense',88.7),('decline',92.88),('use',123.5),('end',113.25),('end',117.64)]
out=Image.new('RGB',(5*270,4*480))
for j,(name,t) in enumerate(pairs):
    s=sc[name];i=s.at(t)
    im=shot(imgs[3 if name=='end' else 2 if name=='hook' else 1],s,i)
    out.paste(im.resize((270,480),Image.Resampling.LANCZOS),(270*(j%5),480*(j//5)))
out.save(root/'proof.jpg',quality=95)
for s in sc.values():
    for a,b,art in s.art:
        for i in [a,a+1,b-2]:
            if i>=s.n:continue
            shot(imgs[0],s,i)

