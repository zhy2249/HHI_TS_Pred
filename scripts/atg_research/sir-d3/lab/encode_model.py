"""Numerical response functions only. Never emits or reads a bitstream."""
from routes import *
SP={int(r['id']):{k:int(v) if k!='words'else list(map(int,v.split())) for k,v in r.items()} for r in get('spaces')}
def addr(S):
 return [sum((((a&w).bit_count()&1)<<i)for i,w in enumerate(S['words']))+(((a^S['flip'])&S['count']).bit_count()<<S['extra'])for a in range(64)]
C=np.array([addr(S) for S in SP.values()])
assert all(len(set(c))==s['levels']for c,s in zip(C,SP.values()))
T={}
for l0 in (meta/'teacher.txt').read_text().splitlines():
 g,j,b,*arr=map(int,l0.split());T[g,j]=(b,arr[:4],arr[4:])
def rules(g,j,key0,b,shift,bits,code):
 return dict(g=g,j=j,k=key0,b=b,shift=shift,bits=bits,v=code)
def fitload(tag):
 terms=[]
 for row in (models/(tag+'.fit')).read_text().splitlines():
  s=row.split();g,j,key=map(int,s[:3]);n=SP[key]['levels']
  v,h=[np.array(s[i:i+n],float) for i in (3,3+n)]
  assert len(h)==n
  terms.append((g,j,key,v,h))
 return terms
def numeric(g,j,key,v,h,budget):
 n=len(v)
 if n==1:return rules(g,j,0,round(v[0]),0,0,[])
 if n==2 and abs(v[0]-v[1])<127:
  a,b=np.rint(v).astype(int).tolist()
  return rules(g,j,key,a,0,8,[0,b-a])if a!=b else rules(g,j,0,a,0,0,[])
 if budget=='dense':
  y=np.rint(v).astype(int)
  return rules(g,j,key,0,0,16,y.tolist())
 mx=4 if budget=='four'else 5
 bs=np.repeat(np.arange(2,mx+1),24)
 scale=np.tile(np.repeat(1<<np.arange(6),4),mx-1)
 c=v@h/h.sum();lo=-(1<<(bs-1))
 ctr=np.tile([round(c),round((min(v)+max(v))/2),round(v.mean()),0],6*(mx-1))
 scores=[];tv=0. if budget=='four'else float(budget)*.001
 pen=tv*(n/64)*(h@((v-c)**2)+h.sum())
 for ran in range(5):
  code=np.clip(np.rint((v-ctr[:,None])/scale[:,None]),lo[:,None],-(1+lo[:,None])).astype(int)
  loss=((code*scale[:,None]+ctr[:,None]-v)**2)@h+pen*bs
  if budget=='four':loss[bs!=4]=1.e99
  i=int(loss.argmin());scores.append((loss[i],i,int(ctr[i]),code[i].tolist()))
  ctr=np.rint(c-scale*(code@h)/h.sum()).astype(int)
 _,i,base,vec=min(scores)
 if len(set(vec))==1:return rules(g,j,0,base+int(scale[i])*vec[0],0,0,[])
 return rules(g,j,key,base,lg(int(scale[i])),int(bs[i]),vec)
def emit(tag,budget):
 a=[numeric(*s,budget) for s in fitload(tag)]
 savejson(models/(tag+'_'+str(budget)+'.json'),a)
def direct(a):
 out=np.full(64,a['b'],int)
 if a['k']:out+=np.array(a['v'],int)[C[a['k']]]<<a['shift']
 if a.get('slope',0):out+=a['slope']*(np.arange(64)>>a['feature']&1)
 return out
def read_d2(tag,groups):
 out={}
 for s in (models/(tag+'.indexed')).read_text().splitlines():
  g,j,m,x,*q=map(int,s.split())
  if g in groups:out[g,j]=[q[sum(((a>>k&1)<<i)for i,k in enumerate(l for l in range(6)if m>>l&1))]for a in range(64)]
 return out
def export(name,groups,sub=None):
 if sub is None:sub=groups
 d=read_d2('tI_F8',groups)
 if name in ['cX14','rH25_18','tI_F8','rF0_0','cY11']:d.update(read_d2(name,sub))
 else:
  for a in pointer(models/(name+'.json')):
   if a['g']in sub:d[a['g'],a['j']]=direct(a)
 write(work/(name+'.values'),''.join(' '.join(map(str,[g,j,*q]))+'\n'for (g,j),q in sorted(d.items())))
def rates(names,label='dev',src='b',groups=core):
 for name in names:export(name,groups)
 subprocess.run([work/'values',src,label,*names],check=True)
def show(label):
 rows=get(label)
 out=[]
 for tag,f0 in by(rows,lambda x:x['model']).items():
  temp=[]
  for sub in [[7,19,6],[3,4,5],core,[7],[19],[6],[3],[4],[5]]:
   for ck in ['0','1','all']:
    d=[v for v in f0 if int(v['group'])in sub and(ck=='all'or ck==v['cfg'])]
    if not d:continue
    add=lambda s:sum(float(r[s])for r in d)
    s0=add('base')-add('old');s1=add('base')-add('cost')
    j=dict(model=tag,part='N07'if len(sub)==3 and sub[0]==7 else 'N02' if len(sub)==3 else 'pair' if sub==core else str(sub[0]),cfg=ck,ret=100*s1/s0 if s0 else 0,old=s0,saved=s1,kl=add('kl'),pop=add('pop'))
    out.append(j)
    if (len(sub)==3 and ck!='all')or(len(sub)==1 and ck=='all'):temp.append(round(j['ret'],2))
  print(tag,*temp)
 save(label+'_summary',out)
def base0():
 names=['tI_F8','rF0_0','rH25_18','cY11','cX14']
 for tag in [l.split()[0] for l in (meta/'search').read_text().splitlines()]:
  for b in ('dense','four','18'):
   emit(tag,b);names.append(tag+'_'+b)
 rates(names,'first');show('first')
if __name__=='__main__':base0()
