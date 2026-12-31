from core import *
s2=p/'e10-st2';s1=p/'e10-st1';m1=p/'e10-mixed/source.zip'
cases=rd(meta/'inputs.json')
all20=2**20-1
indices=[2,1,3]
oldid=[0,0xA301,0x5D01,0xB501]
def identifier(g,x):
 return oldid[g]if not x else 0xD900+g*256+x
G=['Current','VRM-L','W1','J3-Add']
def label(g,x):
 if not g:return 'Current'
 tag=('A8' if x==0 else f'A{x}' if x<8 else f'O{x-10:02}' if x<30 else f'D{x-30:02}' if x<50 else f'B{x-50}' if x<70 else f'C{x-70}')
 return f'G{g}_'+tag
def specs():
 co=sum(1<<i for i in [10,11,12,13,16,17])
 return {0:all20,1:3,2:4,3:7,4:63,5:co,6:all20^co,7:all20^((1<<12)|(1<<13)),**{10+i:1<<i for i in range(20)},**{30+i:all20^(1<<i)for i in range(20)}}
# B0 keeps only the common addressing bits. W1 including its calibration is compared to the same control.
ret={1:['','V','R','M','VR','VRMGX','VRG','VMGX'],2:['','H','S','P','F','SP','HSP','HSPF','HSPFAK','HS','HP','SF','HF'],3:['','VRMGX','HSPFAK','HSPF','VR','HSPFAVKRMXG','HSPFAKVGMX','HSPFVGR']}
fullmap={1:55,2:58,3:55}
def extra(g):return [50+i for i in range(len(ret[g]))]+([66,67,68,70] if g==2 else [])
def plan(g):
 a=list(specs())
 return a+extra(g)
def description(g,x):
 if not g:return 'Current'
 if x in specs():
  return {0:'完整交付模型',1:'划分 0+1',2:'跳过 2',3:'划分＋跳过 0..2',4:'划分＋跳过＋合并 0..5',5:'只开系数 10..13,16,17',6:'非系数（A5 的补集）',7:'关闭 12 和 13'}.get(x,('只开 ' if x<30 else'关闭 ')+str(x-10 if x<30 else x-30))
 if x==70:return '按语法选择来源'
 if x in [66,67,68]:return ['原版关闭校准','全量重训关闭校准','仅原在线校准'][x-66]
 return ret[g][x-50] or '仅公共条件'
def choices(g,x):
 if x==70:return sum(1<<i for i in [0,1,2,3,4,5,7,8,9,10,14])
 return specs().get(x,all20)
def info():
 for g in indices:
  for part in ('test','fit','dev'):
   rows0=rows(tables/f'trace_{part}.csv')
   assert len(rows0)=={'test':48,'fit':96,'dev':21}[part]
   ls=[]
   for t in rows0:
    if int(t['group'])!=g:continue
    k=t['case'];assert t['cfg']==cases[k]['config']and t['raw']==cases[k]['sha256']and cases[k]['role']==part
    assert t['schema']=='0xcec66db0c6160b71'
    ls.append(('train' if part=='fit' else 'valid'if part=='dev' else'test')+'\t'+t['cfg']+'\t1\t../traces/'+str(g)+'/'+k+'.cmt')
   put(meta/f'{g}_{part}.tsv','\n'.join(ls)+'\n')
  ar=rows(meta/'table_bits.csv')
  k0=[a for a in ar if int(a['group'])==g]
  k0.sort(key=lambda v:int(v['array_index'])+(292 if v['array']=='fullScore' else 0))
  assert len(k0)==[0,151,286,354][g]
  put(meta/f'{g}_families.txt',' '.join(t['family'] for t in k0)+'\n')
  ar=[]
  for x,v in enumerate(ret[g]):
   allowed=set(v+'B')
   masks=[sum(1<<i for i in range(6)if set(a[f'b{i}'].split('@')[1])<=allowed)for a in k0]
   if 50+x==fullmap[g]:assert all(t==63 for t in masks)
   ar.append(str(50+x)+' '+' '.join(map(str,masks)))
  put(meta/f'{g}_restriction.txt','\n'.join(ar)+'\n')
 write(meta/'protocol.csv',[dict(group=g,code=x,run=label(g,x),title=description(g,x),identity=hex(identifier(g,x)),families=' '.join(str(i)for i in range(20)if choices(g,x)>>i&1),active=hex(choices(g,x)),stage='frozen'if x<50 else'mixed'if x==70 else'refit'if x not in (66,68)else'calibration') for g in indices for x in plan(g)])
if __name__=='__main__':
 assert sha(m1)=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 with zipfile.ZipFile(m1)as z:assert hashlib.sha256(z.read('source/Lib/CommonLib/E10Models.inl')).hexdigest()=='c6a5c5cbc4dead9c728d472f71984011b350c06d3c25ee194e097acba2d7500f'
 info()
 for g in indices:print(g,len(plan(g)),len(ret[g]),description(g,fullmap[g]))
