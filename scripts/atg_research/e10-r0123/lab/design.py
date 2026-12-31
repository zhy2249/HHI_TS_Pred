from stage import *
from pack import payload,signal,count
s2=p/'e10-st2'
cat={v['case']:v for v in rows(meta/'catalog.csv')}
assert len(cat)==16 and set(cat).isdisjoint(bvi)and set(cat).isdisjoint(fit)
scope=[(1<<20)-1,3,4,1<<9,1<<10,1<<13,56,0x263f]
titles=['全模型','划分','跳过','残差标志','末位置','幅值','合并','六项合开']
gs=[1,2,3];cfgs=['LB','RA'];labels=['','VRM-L','W1','J3-Add']
def read(k):return rows(tables/(k+'.csv'))
def idx(a,*cols):
 d={tuple(t[z]for z in cols):t for t in a};assert len(d)==len(a);return d
def cases0(g):
 return [(g,z,t)for z in ['R0','H','R1']for t in range(8)]
def mid(z,g,t):
 if z=='R0':
  if not t:return [0,0xA301,0x5D01,0xB501][g]
  if t<6:return 0xD900+g*256+[0,1,2,19,20,23][t]
  return 0xed00+[0,96,80,112][g]+t
 if z in ('H','R1'):return 0xd000+g*256+(0 if z=='H'else 16)+t
 return 0xe600+g*10+t
def name(z,g,t):return z+('_G'+str(g)if z in ('R0','H','R1')else'')+('_N'+str(t)if 0<t<7 else '_six' if t else '_all')
def directory(z,g,t):return root/'streams'/name(z,g,t)
def point(z,g,t,key,src,te,sv):
 q=cat[key];ref=count(src);tot=count(te);flag=tot-count(sv)
 assert ref+8*(len(te)-len(src))==tot and flag==(48 if q['config']=='RA'and q['sequence']=='Johnny'else 24)
 v=dict(case=key,stage=z,group=g,task=t,method=name(z,g,t),cfg=q['config'],title=q['sequence'],start=q['start'],frames=q['frames'],qp=q['qp'],code=hex(mid(z,g,t)),bits=tot,ref_bits=ref,header_bits=flag,rate=tot*int(q['fps'])/1000/int(q['frames']),ref_rate=ref*int(q['fps'])/1000/int(q['frames']),delta_pct=100*(tot/ref-1),y=q['y'],u=q['u'],v=q['v'],digest=hashlib.sha256(te).hexdigest(),source=q['source'])
 folder=directory(z,g,t);folder.mkdir(exist_ok=True,parents=True)
 (folder/(key+'.bin')).write_bytes(te)
 return v
def reference(k):
 src=Path(cases[k]['file']).read_bytes()
 assert hashlib.sha256(src).hexdigest()==cat[k]['source'] and sha(cases[k]['log'])==cat[k]['log']
 return src
