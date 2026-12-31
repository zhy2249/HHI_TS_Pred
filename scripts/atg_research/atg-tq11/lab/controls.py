from selection import *
from policy import models,TYPES
def train_control(task):
 typ,tag=task;rows=[];nm=choose(typ,'narrow')
 for i in ids('learn'):
  if tag=='old':
   f,y,r=mk(i,'A',order='old')
  else:f,y,r=bank(i,typ)
  subset=nm.intersection(f.keys())
  if tag=='solo':
   # remove cross-layer and neighbouring observations, except DQ phase and local template
   shared=set('rel shape near B fill front PA co uv'.split())
   shape=set('relX relY outerX outerY over span L0 sigP g1 previous Y weight'.split())
   subset-=shared|shape
   if typ=='A':subset-=set('u vol l other alive s'.split())
  names=sorted(subset)
  ix=np.random.default_rng(401+i).choice(len(y),min(len(y),45000),replace=False)
  rows.append((np.stack([f[n][ix]for n in names]),y[ix],r[ix]))
 x,y,r=[np.ascontiguousarray(np.concatenate(v,axis=-1))for v in zip(*rows)]
 nt,dep=16,7;rules=np.empty((nt,dep,2),'i4');v=np.empty((nt,128),'i4')
 lib.generate(len(y),len(x),64,nt,dep,.5,5,*[a.ctypes.data for a in (x,y,r,rules,v)])
 save_model(tag,typ,(rules,v,names))
def serialize():
 for tag,types in [('pnarrow','ASMG'),('old','A'),('solo','ASMG')]:
  for typ in types:
   u,v,n=model(typ,tag);t=[]
   for j,row in enumerate(u):
    t.append(dict(tests=[[n[k],int(s)]for k,s in row],d=v[j].astype(int).tolist()))
   (data/f'{tag}{typ}.json').write_text(json.dumps(t,separators=(',',':'))+'\n')
if __name__=='__main__':
 with ProcessPoolExecutor(4)as e:list(e.map(train_control,[('A','old')]+[(t,'solo')for t in TYPES]))
 serialize()
