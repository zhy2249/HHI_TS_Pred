from core import *
x=rd(meta/'inputs.json')
entries=[]
for k,v in x.items():
 if v['role']!='fit':continue
 src=root/'traces'/k
 data=src/'events.dat';ok=rd(src/'ok.json')
 assert ok['trial']['key']==k and ok['trial']['role']=='fit' and sha(data)==ok['digest']and ok['trial']['schema']==sha(meta/'definitions.json')
 entries.append('../traces/'+k+'/events.dat '+v['config'])
assert len(entries)==32 and sum(x.endswith(' LB') for x in entries)==21
put(meta/'train.lst','\n'.join(entries)+'\n')
t=run([root/'bin/train'],lab,'train')
log(t);print([(i,sum(1 for s in (root/'models'/f'{i}.txt').read_text().splitlines()if len(s.split())>2))for i in range(1,12)])
