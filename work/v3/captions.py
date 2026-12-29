import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from timeline import *
fmt={
'open':[2],'vpn':[2],'vps':[2,2],'what':[1],'rack':[2,1,1],
'berlin':[2,1],'agent':[1,2,1],'local':[1,2],'link':[2,2],'use':[2],
'ip':[2,1,2,1],'help':[1,2],'cta':[2,1,2]}
sub=[]
def wrap(txt):
    if len(txt)<=35:return txt
    opt=[j for j,c in enumerate(txt) if c==' ' and (txt[:j].split(' ')[-1] not in 'как с и ты твой только а я к в на о со по не из это'.split(' '))]
    j=min(opt,key=lambda k:abs(k-len(txt)*.46))
    return txt[:j]+'\n'+txt[j+1:]
for s in scenes:
    a=0
    for cnt in fmt[s.id]:
        b=a+cnt
        begin=s.cues[a][0][0]
        end=s.cues[b][0][0] if b<len(s.cues) else s.n
        txt=' '.join(k.lstrip('*~!') for _,parts in s.cues[a:b] for k in parts)
        txt=txt.replace('сервер. VPS','сервер, VPS.').replace('это Claude','это Claude')
        sub.append(f'{len(sub)+1}\n{ts(s.start+begin)} --> {ts(s.start+end)}\n{wrap(txt)}\n')
        a=b
    assert a==len(s.cues)
(root/'voice.srt').write_text('\n'.join(sub),encoding='utf-8-sig')

