from design import *
from sense import cm,assign,names0
study=root/'study';fields=read('features')
stages=[('R2',2),('R3',3),('NT',4)]
def modify_transport():
 f=cm/'ContextModelling.cpp'
 s=(lab/'sensor.orig').read_text()if(lab/'sensor.orig').exists()else f.read_text()
 if not(lab/'sensor.orig').exists():put(lab/'sensor.orig',s)
 # Preserve T106..121 (raw paired luminance comparisons) without any motion fetch.
 s=replace(s,'  if(!transport || !p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;','  if(!p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;')
 s=replace(s,'    const MotionInfo &info=p->m_cs->getMotionInfo(pos);','    if(!transport)continue;\n    const MotionInfo &info=p->m_cs->getMotionInfo(pos);')
 s=replace(s,'  if(!transport)return;\n  if (!other','  if (!other')
 put(f,s)
def need(v):
 flags=0
 codes=dict(P=1,H=2,S=4,F=8,A=16,K=32,V=64,R=128,M=256,X=320,G=64,B=0)
 for j in v['used']:
  for s in fields[j]['source']:flags|=codes[s]
 # Deployed motion co-samples the primary luminance.
 if flags&256:flags|=64
 return flags
def small(j,v):
 head=(cm/'ERFields.h').read_text()
 defs=head[head.index(' const auto&a='):head.index(' z[0]')].replace(' const auto&',' [[maybe_unused]] const auto&').replace(';const auto&',';[[maybe_unused]] const auto&').replace(' int f=', ' [[maybe_unused]] int f=').replace(' int fa=', ' [[maybe_unused]] int fa=')
 if not v['n']:return f'static int lite{j}(const State&,int,int,const BinProbModel_Std&){{return 0;}}\n'
 lines=['static int lite'+str(j)+'(const State&s,int c,int raw,const BinProbModel_Std&m){',defs]
 for i in v['used']:lines.append(f" const uint16_t x{i}=uint16_t({fields[i]['expression']});")
 lines.append(' int d=0;')
 for tr in v['forest']:
  def expression(i):
   f,v0,delta=tr[i]
   if f<0:return str(v0)
   return f'(x{f}<={v0}?{expression(i+1)}:{expression(i+delta)})'
  lines.append(' d+='+expression(0)+';')
 return '\n'.join(lines)+'\n return d;\n}\n'
def export():
 names=[];trial=[];methods=[];models={};features=[];record=[]
 for j in range(14):
  folder=study/str(j);id0=rd(folder/'freeze.json')
  base=dict(task=assign[j],target=names0[j])
  tail=rd(folder/'select.json')
  trial.extend([dict(**base,**r)for r in rows(folder/'trade.csv')])
  for r in rd(folder/'open.json'):methods.append(dict(**base,**r))
  for z,st in stages:
   f=folder/(z+'.json');assert sha(f)==id0[z];v=rd(f)
   assert v['variant']==z and v['bank']==j
   assert set(v['used'])<=set(v['allowed'])
   models[z,j]=v
   if z=='NT':assert not(need(v)&448)
   codes=cc.Counter()
   for tree in v['forest']:
    for bit,cut,stride in tree:
     if bit<0:assert -32768<=cut<32768 and not stride
     else:
      assert 0<=cut<=65535 and 0<stride<=65535
      codes[bit]+=1
   assert set(codes)==set(v['used'])
   for i,num in sorted(codes.items()):
    q=fields[i];features.append(dict(**base,bank=j,stage=z,feature=i,field=q['key'],source=q['source'],checks=num))
   rec=dict(**base,bank=j,stage=z,chosen=tail['source']if z=='R3'else'local'if z=='NT'else'full',trained=v['trained'],trees=v['n'],storage=v['storage'],depth=v['depth'],fields=len(v['used']),inputs=need(v),tests=v['operations'],sha256=sha(f))
   record.append(rec)
 write(tables/'open_validation.csv',methods);write(tables/'selection.csv',trial);write(tables/'banks.csv',record);write(tables/'field_use.csv',features)
 deps=[0]*48;cost=[]
 for z,st in stages:
  for t in range(1,8):
   js=[j for j in range(14)if t==7 or assign[j]==t];allUsed=set()
   for j in js:
    v=models[z,j];deps[st*10+t]|=need(v);allUsed.update(v['used'])
   # Bits H and P are part of the full path for all wide variants.
   if z=='R2':deps[st*10+t]=511
   if z=='NT':deps[st*10+t]=63
   a=deps[st*10+t]
   assert a&1 and a&2,(z,t,a)
   def sum0(k):return sum(models[z,j][k] for j in js)
   cost.append(dict(stage=z,task=t,method=name(z,st,t),profile=st*10+t,identity=hex(mid(z,st,t)),acquire=a,history=int(bool(a&2)),pixels=int(bool(a&64)),labels=int(bool(a&128)),motion=int(bool(a&256)),features=len(allUsed),banks=len(js),trees=sum0('n'),checks=sum0('operations'),max_depth=max(models[z,j]['depth']for j in js),layout_B=sum0('storage')+388+len(js)*8))
 write(tables/'resources.csv',cost)
 assert deps[27]==511
 lines=['namespace e10 {','const uint16_t acquisition[48]={'+','.join(map(str,deps))+'};',
        'namespace {','struct Node {uint16_t field,cut,right;};','struct Model {uint32_t start,rounds;};','static_assert(sizeof(Node)==6&&sizeof(Model)==8);']
 nodes=[];trees=[];meta0=[]
 for z in ('R2','R3','NT'):
  for j in range(14):
   model=models[z,j]
   meta0.append((len(trees),model['n']))
   for tree in model['forest']:
    trees.append(len(nodes))
    for i,t,q in tree:nodes.append((65535,t+32768,0)if i<0 else (i,t,q))
 def array(typ,nm,arr):
  lines.append(f'static constexpr {typ} {nm}[]={{')
  lines.extend(''.join(('{'+','.join(str(m)for m in s)+'}'if type(s)==tuple else str(s))+','for s in arr[i:i+10])for i in range(0,len(arr),10))
  lines.append('};')
 array('Node','forest',nodes);array('uint32_t','first',trees);array('Model','models',meta0)
 lines.append('}\n}')
 put(cm/'ERForest.inl','\n'.join(lines)+'\n')
 put(cm/'ERLite.inl','namespace e10 { namespace {\n'+''.join(small(j,models['R3',j])for j in range(14))+'''inline int lite(const State&s,unsigned j,unsigned c,unsigned r,const BinProbModel_Std&m){
 switch(j){
'''+''.join(f' case {j}:return lite{j}(s,c,r,m);\n'for j in range(14))+''' default:return 0;}
}
} }
''')
 put(meta/'delivery.json',dict(learner=sha(lab/'learn.py'),manifest=sha(tables/'capture.csv'),roles=sha(tables/'banks.csv'),main=sha(cm/'ERForest.inl'),lite=sha(cm/'ERLite.inl')))
 log('freeze',len(nodes),len(trees),len(record))
if __name__=='__main__':export()
