from pathlib import Path as P
import json
import sys
dest=P('balanced')
kinds={}
def choose(title,mode,depths,id):
 d=dest/title;d.mkdir(exist_ok=True,parents=True)
 assert len(depths)==20
 fields=set();use=[0]*320
 for i,n in enumerate(depths):
  fn=f'{i}.add'
  s=(P(mode,str(n),fn).read_text() if n else "0 6\n")
  (d/fn).write_text(s)
  for line in s.splitlines()[1::2]:
   for f in list(map(int,line.split()))[::2]:use[f]+=1;fields.add(f)
 print(title,sum(depths),len(fields),use[112:128])
 kinds[title]=dict(depths=depths,base=mode,identity=id)
# Focus computation on the high-value syntax groups. g12 dominates the
# low-QP bin count. g10 and g13 retain informative but shorter plans.
choose('wide','lean',[26,22,26,22,18,18,8,18,12,18,18,15,0,8,12,12,4,10,10,15],0xB380)
choose('balanced','lean',[22,18,22,22,15,18,8,18,12,15,15,12,0,6,12,12,4,8,10,12],0xB381)
choose('heavy','lean',[30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18],0xB382)
choose('hist','history',[22,18,22,22,15,18,8,18,12,15,15,12,0,6,12,12,4,8,10,12],0xB383)
choose('htop','history',[26,22,26,22,18,18,8,18,12,18,18,15,0,8,12,12,4,10,10,15],0xB384)
choose('fold','lean',[26,18,26,18,15,18,8,15,10,15,15,12,2,6,12,12,4,10,10,12],0xB385)
(dest/'order.txt').write_text(''.join('%s %s\n'%(k,v['identity'])for k,v in kinds.items()))
(dest/'plans.json').write_text(json.dumps(kinds,indent=1))
