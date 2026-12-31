from hold32 import *
import numpy as np
from math import log
def data():
 v=tab32('credit_train');assert len(v)==77 and all(co[q['i']]['part']=='train'for q in v)
 a=np.fromfile(work32/'credit.f64','<f8').reshape(77,2,20,961)
 meta=[q for q in tab16('mixed_layout')if q['key']=='Z4'];assert len(meta)==354
 family=np.array([int(q['g']) for q in meta]);masks=np.array([int(q['mask']) for q in meta])
 size=np.array([1<<int(m).bit_count()for m in masks]);assert sum(size)==12994
 def norm(k):
  x=np.zeros(len(v))
  for cfg in ['LB','RA']:
   z=by([j for j,q in enumerate(v)if co[q['i']]['cfg']==cfg],lambda j:co[v[j]['i']]['seq'])
   for group in z.values():
    for j in group:x[j]=.5/(len(z)*len(group)*int(co[v[j]['i']][k]))
  return x
 z=np.tensordot(norm('bits')*100/log(2),a,axes=1);q=np.tensordot(norm('regular'),a,axes=1)
 G=np.zeros((2,354));H=np.zeros((2,354,354));rate=np.zeros(354)
 for i in range(20):
  idx=np.flatnonzero(family==i);n=len(idx)
  if not n:continue
  G[:,idx]=z[:,i,901:901+n]
  rate[idx]=q[0,i,931:931+n]
  for b in range(2):
   w=np.tril(z[b,i,1:901].reshape(30,30)[:n,:n])
   H[b][np.ix_(idx,idx)]=w+np.tril(w,-1).T
 return G,H,rate,family,size
def greedy(g,h,cost,group,size,budget,penalty,freq,cap):
 selected=np.zeros(len(g));remain=budget
 n=np.zeros(20)
 while True:
  delta=g-h@selected;v=np.array([1.,2.,4.])[:,None]
  gain=v*delta-.5*v*v*h.diagonal()
  score=(gain-penalty*cost)/(size**freq)
  score[:,(selected!=0)|(size>remain)|(n[group]>=cap)]=-1
  a,b=np.unravel_index(np.argmax(score),score.shape)
  if score[a,b]<=1.e-10:break
  selected[b]=v[a,0];n[group[b]]+=1;remain-=size[b]
 return selected
def design(save=True):
 G,H,rates,family,size=data()
 spec=[];rows=[];txt=''
 def record(tag,model,w,bits=16,factor=0):
  nonlocal txt
  live=w!=0;cost=(w@G[model]-.5*w@H[model]@w)
  spec.append(dict(name=tag,base='Slim30'if model else 'Z4',count=int(sum(live)),width=bits,quant=factor,state=int(size[live].sum())*bits//8,visits=rates[live].sum(),gain=cost))
  code=np.full(len(w),-1,int);code[live]=np.log2(w[live]).astype(int)
  txt+=tag+' '+str(model)+' '+str(bits)+' '+str(factor)+' '+' '.join(str(u)for u in code)+'\n'
  for j in np.flatnonzero(live):
   rows.append(dict(name=tag,idx=j,family=family[j],size=size[j],calls=rates[j],shift=code[j],slope=G[model,j],curvature=H[model,j,j]))
 for m,letter in enumerate(['Z','S']):
  record(letter+'0',m,np.zeros(354));record(letter+'22',m,np.ones(354))
  for name,lim,tax,exponent,cap in [('A',32,0,1,1),('B',64,0,1,1),('C',128,0,1,2),('D',256,0,.6,2),('E',512,0,.5,4),('F',1024,0,.3,6),('Max',12994,0,0,50),('T',256,.04,.5,2),('U',512,.015,.5,2)]:
   w=greedy(G[m],H[m],rates,family,size,lim,tax,exponent,cap)
   record(letter+name,m,w)
   if name in ('D','E'):record(letter+name+'8',m,w,8,3)
 for k,entries in [('policy',spec),('members',rows)]:
  if save:save32(k,entries)
  else:assert tab32(k)==[{a:str(b)for a,b in z.items()}for z in entries]
 if save:put(work32/'project.txt',txt)
 else:assert txt==(work32/'project.txt').read_text()
 return spec
def evaluate(part,save=True):
 controls={r['name']:r for r in design(False)};raw=tab32('project_'+part);d={(v['name'],v['i']):v for v in raw}
 check={(q['name'],q['i']):q for q in tab32('prior_select'if part=='select'else 'weigh_check')}
 out=[];assert len(d)==len(raw)
 for (n,i),r in d.items():
  if (n,i)in check:
   assert r['digest']==check[n,i]['digest']and r['payload']==check[n,i]['payload'],(n,i)
  a=co[i];b=d[n[0]+'0',i];f=100/int(a['bits']);base=controls[n]
  diff=lambda t:(float(b[t])-float(r[t]))*f
  out.append(dict(i=i,name=n,seq=a['seq'],qp=a['qp'],cfg=a['cfg'],state=base['state'],tables=base['count'],increment=diff('payload'),nominal=diff('nominal'),first=diff('first'),writes=int(r['writes'])/int(a['regular']),active=100*int(r['enabled'])/int(a['regular']),clip=100*int(r['clipped'])/max(1,int(r['writes']))))
 return group32(out,'project_'+part+'_points','increment nominal first writes active clip'.split(),['name','state','tables'],'project_'+part+'_summary',save)
if __name__=='__main__':
 if len(sys.argv)<2:
  for r in design():print(r['name'],r['count'],r['state'],round(r['visits'],3),round(r['gain'],5))
 else:
  for n,g in by(evaluate(sys.argv[1]),lambda r:r['name']).items():
   print(n,g[0]['tables'],g[0]['state'],*[round(s[k],5)for k in ('increment','writes')for s in g],*[v['win']for v in g])
