from scale import *
groups={4:'SFCTPH'}
targets={4:['X 前缀','Y 前缀','尾部']}
terms={4:['空间结构','邻块频率覆盖','已完成坐标及双轴关联','当前块与变换路径','频域位置和轴进度','历史及概率状态']}
def req(t,i,j):
 s=features[i]['source']
 if s=='B':return 0
 assert s in ('S','F','P','H','A','K','KF','KP'),(i,s)
 if s=='S':z='S'
 if s=='F':z='F'
 if s=='P':z='T'
 if s in ('H','A'):z='H'
 if 'K' in s:
  z='P'
  if i in (54,138,140,454,455):z='C'if j>8 else'P'
  elif i in (55,139,141):z='C'if j==10 else'P'
  elif i in (136,137,142,452,453,456,457,459,460):z='CP' if j>8 else'P'
  if s=='KF':z+='F'
  if s=='KP':z+='T'
 return sum(1<<groups[t].index(v) for v in set(z))
def sym(t,m):return ''.join(z for i,z in enumerate(groups[t])if m&(1<<i))or 'B'
def mask_table(t,models0):
 for j,bank in models0.items():
  path=models/('ab'+str(j));par=path.with_suffix('.inp');raw=path.with_suffix('.wts');done=path.with_suffix('.done')
  lines=[str(len(bank['tables']))]
  for b in bank['tables']:
   tests=[f'{i} {cut} {req(t,i,j)}' for i,cut in b['tests']]
   lines.append(' '.join(tests+list(map(str,b['weights']))))
  put(par,'\n'.join(lines)+'\n')
  if done.exists() and rd(done)['input']==sha(par)and sha(raw)==rd(done)['data']:continue
  log('project',t,j,len(lines)-1)
  r=run([root/'bin/project',j,par,raw],root,'log/proj'+str(j),6)
  cold(models/('data'+str(j)))
  assert raw.stat().st_size==len(bank['tables'])*4096
  put(done,dict(input=sha(par),data=sha(raw),**r));os.sync()
def masked(t,m,b0):
 if m==63:return b0
 y={}
 for j,v in b0.items():
  n=len(v['tables']);size=n*64
  w=(models/f'ab{j}.wts').read_bytes()
  wl=struct.unpack_from(f'{size}b',w,size*m)
  tt=[]
  for a,b in enumerate(v['tables']):
   tests=[(int(i),int(h))if not(req(t,i,j)&~m)else(0,65535)for i,h in b['tests']]
   tt.append(dict(tests=tests,weights=wl[a*64:(a+1)*64]))
  y[j]=dict(bank=j,num=v['num'],den=v['den'],prec=v.get('prec',0),tables=tt)
 return y
def mktrial(t,key,b,mech,kind,what):
 mode=t*100+key
 return dict(name=f'N{t}_{key:02}',task=t,mode=mode,b=b,identity=0xf000+256*t+key,mask=key,scope=mech,kind=kind,active=what)
def encode(t,m):
 n=len(targets[t]);tot=(1<<n)-1
 if m<=63:
  label=sym(t,m);kind='全'if m==63 else '对'if m==0 else '单'if m.bit_count()==1 else '减'if m.bit_count()==5 else '合'
  return '来源',kind,label
 q=m-70
 return '语法','单' if q.bit_count()==1 else '减'if q.bit_count()==n-1 else'合','＋'.join(a for i,a in enumerate(targets[t])if q&(1<<i))
def getbase(t):
 x=rd(meta/'frozen.json')[str(t)]
 v=model(t,x['src'],x['num'],x['den'])
 for item in v.values():item['prec']=x['prec']
 return v
def alltrial(t,remake=False):
 v=getbase(t)
 if remake:mask_table(t,v)
 for m in [63]+list(range(1,63))+[0]:
  yield mktrial(t,m,masked(t,m,v),*encode(t,m))
 for i in range(1,(1<<len(targets[t]))-1):
  yield mktrial(t,70+i,v,*encode(t,70+i))
def numbering(t):
 labels={};amount=cc.Counter({'全':2,'对':2,'合':40,'单':10,'减':10})
 for m in [63]+[1,2,4,8,16,32]+[62,61,59,55,47,31]+[a for a in range(1,63) if 2<=a.bit_count()<=4]+[0]+[70+n for n in range(1,(1<<len(targets[t]))-1)]:
  plane,k,name=encode(t,m);amount[k]+=1;labels[m]=f'N{t}-{k}{amount[k]:02}'
 return labels
if __name__=='__main__':mask_table(4,getbase(4))
