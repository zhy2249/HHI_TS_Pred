from capture import *
def wire(f):
 features=inputs(f);trees=[]
 for m in [0,1,3,2]:
  for i,line in enumerate((meta/f'g{f}_{m}.txt').read_text().splitlines()):
   a=list(map(int,line.split()));assert len(a)==16
   keys=list(zip(a[4::2],a[5::2]));assert len(set(keys))==6
   tests=[f'(int({features[j]})<={x})'for j,x in keys]
   # Captured items were saturated before comparison. Retain saturation for potentially signed values.
   tests=[f'(clip(int({features[j]}))<={x})'for j,x in keys]
   expr=' | '.join(f'({u}<<{t})'for t,u in enumerate(tests))
   trees.append(dict(name=f'U{m}_{i:02d}',formula=expr,idcs=a[4::2],theta=a[5::2],dir=a[:4],path=m))
 return trees
learned={f:wire(f)for f in groups}
def pool0(f):
 return inv[f]+[dict(family=f,slot=width[f]+j,name=t['name'],gate='E',source=groups[f][0],trail=0,formula=t['formula'])for j,t in enumerate(learned[f])]
pools={f:pool0(f)for f in groups}
capwidth={f:len(pools[f])for f in groups}
def make():
 write(tables/'dictionary.csv',sum(pools.values(),[]))
 h='constexpr int W[7]={0,0,'+str(capwidth[2])+','+str(capwidth[3])+',0,0,0};\n'
 for k0,a0 in [('isTrace',lambda r:r['trail']),('kind',lambda r:'ABCbcE'.index(r['gate'])),('owner',lambda r:0)]:
  h+='constexpr int '+k0+'[7][160]={{},{},\n'+',\n'.join('{'+','.join(str(a0(k))for k in pools[g])+'}'for g in groups)+'};\n'
 put(meta/'data.h',h)
 for g in groups:
  put(meta/f'trees{g}.list','\n'.join(' '.join(map(str,sum((list(x) for x in zip(u['idcs'],u['theta'])),[])))for u in learned[g])+'\n')
  logs=root/'logs';out=root/'wire'
  for stage,keys in [('train',prior),('valid',cases)]:
   for k in keys:(out/k).mkdir(parents=True,exist_ok=True)
   src=meta/f'files{g}_{stage}.txt';put(src,'\n'.join(keys)+'\n')
   r=run([root/'bin/project',root/'raw',out,g,width[g],len(inputs(g)),meta/f'trees{g}.list',src],logs,f'project{g}_{stage}',g*2)
   log(g,stage,r['cpu'],r['kib'])
if __name__=='__main__':make()
