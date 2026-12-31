from basic31 import eval31
from thirtyone import *
keys='prev3 taskBit missPrev3 repeatBit raw size shape flags q legal neighbor freq occupied aspect scan energy nz radius phase activity depth relative mode same'.split()
def plan(name,rows,save=True):
 u=[];s=''
 for a in rows:
  level,type_,step,decay,form,*features=a;g=[1,9,43,20,37][level]
  width=sum(32 if i==1 else 8 if i in [0,7]else 16 for i in features)
  data=[len(u),level,type_,step,decay,form,len(features),*features]
  s+=' '.join(map(str,data))+'\n'
  u.append(dict(id=len(u),level=level,control=type_,step=step,decay=decay,form=form,n=len(features),title='_'.join(keys[i]for i in features),state=g*(2*width+len(features)*type_)))
 if save:save31(name,u);put(work31/(name+'.txt'),s)
 else:assert tab31(name)==[{k:str(j)for k,j in w.items()}for w in u]
 return u
def make():
 # Compare the same address alone and in difference form for every source before testing pairs.
 plan('fields',[(1,control,2,9,1,j)for j in range(len(keys))for control in (0,1)])
def evaluate(tag,part,save=True):
 z=eval31(tag,part,save)
 items=[]
 for key,r in by(z,lambda s:s['id']).items():
  v={k:r[0][k]for k in ['id','title','level','control','step','decay','form','state']}
  for cfg in ['LB','RA']:
   s,=[x for x in r if x['cfg']==cfg]
   v[cfg]=s['gain'];v['wins'+cfg]=s['wins'];v['first'+cfg]=s['first'];v['later'+cfg]=s['other']
  items.append(v)
 k=tag+'_'+part+'_pairs'
 if save:save31(k,items)
 else:assert tab31(k)==[{k:str(j)for k,j in w.items()}for w in items]
 return items
if __name__=='__main__':
 if len(sys.argv)==1:make()
 else:
  z=evaluate(*sys.argv[1:])
  for v in sorted(z,key=lambda w:-(w['LB']+w['RA']))[:16]:print(v['id'],v['title'],v['control'],v['state'],round(v['LB'],5),round(v['RA'],5),v['winsLB'],v['winsRA'])
