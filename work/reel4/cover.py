import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from render import *
def poster(section,fr):
    s=sec[section]
    raw=None
    for i,src in enumerate(getframes(s)):
        if i==fr:raw=src
    mask=cv2.imread('rush/'+section+f'{fr:03}.png',0)
    actor=transform(raw,mask,(1.365,614,536,0),(.66,.62,.97,0),(.17,.04,0,0))
    with d.stage(surface) as cv:
        cv.drawImage(actor,0,0)
        cv.saveLayer(d.rect(0,0,1080,1920),None)
        d.dot(526,641,433,d.blue,0,.81)
        for j in range(7):
            d.dot(526,641,442+j*12,0xff89b7ff,1.9,.76-.064*j)
        # Keep the contour behind the speaker.
        m=sk.Image.fromarray(mask,colorType=sk.ColorType.kAlpha_8_ColorType)
        pa=sk.Paint(BlendMode=sk.BlendMode.kDstOut)
        cv.drawImageRect(m,d.rect(540-536*1.365,614-700*1.365,1080*1.365,1920*1.365),sk.SamplingOptions(sk.FilterMode.kLinear),pa)
        cv.restore()
        with d.tx(530,1177):
            d.dot(-329,8,105,0xffec5829,0,.43,54)
            d.claude(-335,0,116,13,0xffff7948)
            d.filltext('Claude',116,0,211,d.wh,'S',628,1,0,True,9,-9)
        with d.tx(569,1389,1,-3.3):
            d.box(-330,-85,660,170,d.blue,2)
            d.filltext('через',-141,0,107,d.wh,'I',291,1,0,False,0,-4)
            d.filltext('VPS',152,-2,148,d.wh,'A',282,1,0,False,0,-7)
        d.cursor(865,1427,1.09,-10,False)
    frame=surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    return frame[:,:,:3]
candidates=[]
for j,(id,n) in enumerate([('ask',0),('send',65),('what',43)]):
    outim=poster(id,n)
    cv2.imwrite(f'poster{j}.jpg',outim,[cv2.IMWRITE_JPEG_QUALITY,97])
    candidates.append(cv2.resize(outim,(378,672),interpolation=cv2.INTER_AREA))
cv2.imwrite('poster.jpg',np.hstack(candidates),[cv2.IMWRITE_JPEG_QUALITY,95])
