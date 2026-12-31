from prepare import *
import statistics
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
names=['是否划分','四叉划分标志','水平与垂直方向','二叉与三叉类型','跳过·0 个邻块跳过','跳过·1 个邻块跳过','跳过·2 个邻块跳过','亮度 CBF','色度 CBF','联合色度标志','末位置 X 前缀','末位置 Y 前缀','末位置尾部','一级幅值阈值','二级幅值阈值','三级幅值阈值','四至七级幅值阈值','合并标志','合并索引','高级合并']
bins={1:range(4),2:range(4,7),3:range(7,10),4:range(10,13),5:range(13,17),6:range(17,20)}
labels=['','划分','跳过','残差存在性','末位置','幅值阈值','合并语法']
def atom(i):
 t=next(k for k,r in bins.items()if i in r);return f'N{t}.{i-bins[t].start+1}'
def full(t):return (1<<len(bins[t]))-1
def groupkey(g,t):return 'R1_G'+str(g)+'_'+('all' if t==0 else 'six'if t==7 else f'N{t}')
def unitkey(g,t,m):return groupkey(g,t)if m==full(t)else f'R1_G{g}_N{t}_s{m:02d}'
def blank():return ['0']*21
def each(a):return ''.join(str(a[t-1])*len(bins[t])for t in bins)+'0'
def spec(m,key,kind,route,detail,t=0,g=0,mask=0):
 assert len(route)==21 and set(route)<=set('0123')
 sig=(0xd010+256*g+t if 1<=m<=24 else 0xc800+m)
 return dict(mode=m,name=key,role=kind,route=''.join(route),detail=detail,task=t,source=g,mask=mask,sps=f'0x{sig:04X}')
def plans():
 a=[]
 for g in cohorts:
  for t in range(8):
   if t in (0,7):route=str(g)*20+(str(g)if t==0 else '0')
   else:route=each(['0'if x!=t else str(g)for x in bins])
   a.append(spec((g-1)*8+1+t,groupkey(g,t),'原版'if t==0 else'六项'if t==7 else'整族',route,'完整含 Q'if not t else'六项合开'if t==7 else labels[t],t,g,full(t)if t in bins else 0))
 for t,r in bins.items():
  for s in sorted(range(1,full(t)),key=lambda n:(n.bit_count(),n)):
   for g in cohorts:
    route=blank();on=[]
    for k,i in enumerate(r):
     if s&(1<<k):route[i]=str(g);on.append(names[i])
    kind='单开'if len(on)==1 else'去一'if len(on)==len(r)-1 else'局部组合'
    a.append(spec(len(a)+1,unitkey(g,t,s),kind,route,'＋'.join(on),t,g,s))
 for g in cohorts:
  for t in bins:
   a.append(spec(len(a)+1,f'G{g}_less{t}','六项去一',each([str(g)if i!=t else'0' for i in bins]),'六项去掉 '+labels[t],t,g))
 for j,s in enumerate(['112221','332223','333223']):
  a.append(spec(len(a)+1,'X'+str(j+1),'预设跨组',each(s),'按六族 '+s))
 return a
def validate(plans):
 assert len(set(int(x['sps'],16)for x in plans))==len(plans)==len(set(r['name']for r in plans))==len(set(q['mode']for q in plans))
 assert all(q['route'][20]=='0'for q in plans if q['role']!='原版')
def replay(deck,stage,lanes=3,keep=True):
 validate(deck);f=meta/(stage+'.list');put(f,'65535 '+'0'*21+'\n'+''.join(f"{q['mode']} {q['route']}\n"for q in deck))
 write(tables/(stage+'_models.csv'),deck)
 original=idx(get('original'),'case','method');ex=root/'bin/router';pos={q['mode']:q for q in deck}
 stamp=sha(f);app=sha(ex)
 def work(k,cpu):
  d0=wd(k);w=wd(k)/stage;done=w/'receipt.json';data=d0/'banks.dat';raw=ref(k).read_bytes();src=cat[k];n=int(src['frames'])
  assert sha(data)==rd(d0/'aligned.json')['data']
  if done.exists():
   r=rd(done);assert r['plan']==stamp and r['binary']==app and r['cost']==sha(w/'cost.csv')and r['points']==sha(w/'points.csv')
   return rows(w/'points.csv')
  payload0=w/'pack.dat'
  u=run([ex,events(k),data,f,payload0,w/'cost.csv'],w,'route',cpu)
  assert (w/'route.log').read_text().strip()==f'{n} {len(deck)+1}'
  a=[];anchor=count(raw)
  for j,v in payload(raw,payload0,[65535]+list(pos),n):
   if j==65535:assert raw==v;continue
   r=pos[j];b=signal(v,int(r['sps'],16));bits=count(b);hdr=bits-count(v);digest=hashlib.sha256(b).hexdigest()
   assert hdr==(48 if src['config']=='RA'and src['sequence']=='Johnny'else 24),(k,j,hdr)
   if j<=24:
    q=original[k,r['name']]
    assert int(r['sps'],16)==int(q['code'],16)and digest==q['digest'] and int(q['bits'])==bits and anchor==int(q['ref_bits'])
    assert b==(E/'streams'/r['name']/(k+'.bin')).read_bytes()
   if keep:
    out=root/'streams'/str(j);out.mkdir(exist_ok=True,parents=True);(out/(k+'.bin')).write_bytes(b)
   unit=int(src['fps'])/1000/n
   a.append(dict(method=r['name'],mode=j,case=k,cfg=src['config'],seq=src['sequence'],start=src['start'],frames=n,qp=src['qp'],bits=bits,ref_bits=anchor,header=hdr,rate=bits*unit,ref_rate=anchor*unit,y=src['y'],u=src['u'],v=src['v'],digest=digest,source=src['source'],file_bytes=len(b)))
  assert len(a)==len(deck)
  write(w/'points.csv',a);put(done,dict(binary=app,plan=stamp,cost=sha(w/'cost.csv'),points=sha(w/'points.csv'),checked=len(a),frames=n,raw='byte-exact',inverse='pass',**u))
  payload0.unlink();cold(data);cold(events(k));log(stage,k,u['kib'])
  return a
 def lane(i):return sum((work(k,i*2) for k in list(cat)[i::lanes]),[])
 with cf.ThreadPoolExecutor(lanes)as pool:a=sum(pool.map(lane,range(lanes)),[])
 write(tables/(stage+'_points.csv'),a);os.sync()
 return a
if __name__=='__main__':replay(plans(),'base')

