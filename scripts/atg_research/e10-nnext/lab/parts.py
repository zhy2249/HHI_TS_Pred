from scale import *
groups={6:'SPMVRH',2:'SPMVRH',5:'SLPGAT',3:'SFCPHT'}
targets={6:['F 合并标志','I 合并索引','A 高级合并'],2:['C25','C26','C27'],5:['等级 1','等级 2','等级 3','等级 4～7'],3:['亮度 CBF','色度 CBF','联合色度标志']}
terms={
 6:['空间结构与邻块残差','路径、已知模式及本块进度','参考运动与运动配准差异','参考纹理、距离及质量','参考结构和残差标签','历史事件与概率状态'],
 5:['局部非零数量及已有支撑','邻域截断幅值','位置进度、空间与编码条件','阈值与历史事件','CABAC 概率内部状态','参考纹理、运动与结构标签'],
 3:['邻块结构','邻块频域','已知分量标志及通道','编码路径与局部进度','历史及概率状态','参考观测']}
terms[2]=terms[6]
def req(t,i):
 s=features[i]['source']
 if s=='B':return 0
 if t in (6,2):
  z=''.join(dict(S='S',F='S',P='P',K='P',M='M',X='M',V='V',G='V',R='R',H='H',A='H')[v]for v in s)
 elif t==3:
  z='C' if i in (6,22,23) else ''.join(dict(S='S',F='F',P='P',K='P',V='T',R='T',M='T',G='T',X='T',A='H',H='H')[v]for v in s)
 else:
  if s in ('G','V','M','X','R'):z='T'
  elif s=='H' or i==47:z='G'
  elif s=='A':z='A'
  elif i in [46,62,154]:z='S'
  elif i==61:z='L'
  elif i in [149,150,151,152,153]:z='SL'
  elif i in [156,157]:z='SP'
  elif i==155:z='PG'
  else:z='P'
 return sum(1<<groups[t].index(v) for v in set(z))
def sym(t,m):return ''.join(z for i,z in enumerate(groups[t])if m&(1<<i))or 'B'
def mask_table(t,models0):
 for j,bank in models0.items():
  path=models/('ab'+str(j));par=path.with_suffix('.inp');raw=path.with_suffix('.wts');done=path.with_suffix('.done')
  lines=[str(len(bank['tables']))]
  for b in bank['tables']:
   tests=[f'{i} {cut} {req(t,i)}' for i,cut in b['tests']]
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
   tests=[(int(i),int(h))if not(req(t,i)&~m)else(0,65535)for i,h in b['tests']]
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
 labels={};amount=cc.Counter()
 for m in [63]+[1,2,4,8,16,32]+[62,61,59,55,47,31]+[a for a in range(1,63) if 2<=a.bit_count()<=4]+[0]+[70+n for n in range(1,(1<<len(targets[t]))-1)]:
  plane,k,name=encode(t,m);amount[k]+=1;labels[m]=f'N{t}-{k}{amount[k]:02}'
 return labels
if __name__=='__main__':
 for t,mm in [(6,model(6,'T0+U0')),(2,model(2,'T0')),(3,model(3,'T0'))]:mask_table(t,mm)

