import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from render import *
with d.stage(surface) as cv:
    d.dotted(.4)
    d.dot(538,755,489,d.blue,0,.47,113)
    d.discs(509,765,422,2.38,d.blue,d.ice)
    d.rings(514,736,967,3.8,d.mint,.56,7)
    d.mesh(541,691,1.48,2.12,.73,-17)
    d.pic('brain',520,622,702,rot=-9,shadow=21)
    def screen():
        d.dot(0,0,86,d.mint,0,.31,58)
        d.rosette(0,0,124,d.mint,4)
    d.crt(550,961,.94,6,1.44,screen)
    d.star(882,419,68,d.mint,9,.43,.12)
    d.star(123,666,46,d.wh,8,.35,.2)
    d.star(811,319,17,d.wh,5,.24,.31)
    with d.tx(531,1265,1,-4):
        d.box(-425,-120,843,180,d.deep,10,0,.9,28)
        d.filltext('Как думает',-5,-46,151,d.wh,'I',778,1,0,True,0,-5)
        d.high('ChatGPT?',0,146,1,0,207,'A',877,d.mint,d.ink,1)
    d.cursor(841,1460,1.34,-7)
frame=surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
cv2.imwrite('poster.jpg',frame[:,:,:3],[cv2.IMWRITE_JPEG_QUALITY,97])
cv2.imwrite('preview.jpg',cv2.resize(frame,(504,896),interpolation=cv2.INTER_AREA))
(dest/'Обложки').mkdir(exist_ok=True)
(dest/'Обложки'/(title+'.jpg')).write_bytes((base/'poster.jpg').read_bytes())
