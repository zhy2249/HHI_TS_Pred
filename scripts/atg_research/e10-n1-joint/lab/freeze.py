from bank import *
suite=['R','H','B','L','H56','B56','L28','L27','L40','H78','SX','BX','CX','UX','X32','X28','X34','X54','Hist','Pr','HiCost']
def freeze():
 q=rd(meta/'chosen.json');x=get('joint_score');orig=fd('all_catalog');defs=get('union_proposals')
 refs={k[0]:t for k,t in idx(orig,'id').items()}
 family=cc.OrderedDict()
 family.update(R=q['R-C'],A=q['R-A'],W=q['R-B'],SF=q['U6'],H=q['H'],B=q['B'],L=q['L'],H56=q['J56'],L28=q['JL'],L27=q['M28'],L40=q['J40'],H78=q['JH'])
 # Add a partition-only frontier with the previously verified U6. Retain the unused 56-table C option separately.
 def other(tag,b):
  return list(map(int,next(z['arms']for z in defs if z['side']=='1'and z['family']==tag and int(z['physical'])==b).split()))
 family.update(B56=q['U6'][:1]+other('noHist',26),BX=q['R-C'][:1]+other('noHist',26),CX=q['J56'][:1]+q['R-C'][1:],UX=q['U6'][:1]+q['J56'][1:],Pr=q['U6'][:1]+other('prune',26))
 # Test a real reallocation between partition dictionary sizes.
 def union(rr):
  return set.union(*(parse(x[i]['keys']) for i in rr))
 def cost(rr):
  g=[sum(.67*float(x[i]['fit'+k])+.33*float(x[i]['check'+k])for i in rr) for k in cfgs]
  return .35*sum(g)+.3*max(g)
 for name,lower,upper in (('X32',31,35),('X28',26,29)):
  pairs=[list(map(int,(u['arms']+' '+v['arms']).split()))for u in defs if u['side']=='0'and lower<=int(u['physical'])<=upper for v in defs if v['side']=='1' and int(v['physical'])+int(u['physical'])<=56]
  family[name]=min(pairs,key=cost)
 arch=[];ledger=[];catalog=[];mapping={};nums={}
 def add(n,h,role,vec,layer=0):
  code0=(tuple(vec),layer);ident=''
  if code0 in mapping:
   a=mapping[code0]
  else:
   ids=union(vec)
   k=len(catalog)+1;used=[x[t]for t in vec];assert len(vec)==4 and all(int(v['task'])==j for j,v in enumerate(used))
   if n in ('R','A','W')and layer==0:
    who=dict(R='C',A='A',W='B')[n];on=''.join(str(i+1)for i,t in enumerate(used)if int(t['n']))
    ident='N1'+(''if on=='1234'else'.'+on)+'-'+who
   if n=='SF'and layer==0 and h in ('ALL','1'):ident='N1-U6'if h=='ALL'else'U6'
   if n=='R'and layer>0:ident={1:'C-六项',2:'C-完整'}[layer]
   if n=='SF'and layer>0:ident={1:'Six-U6',2:'Full-U6'}[layer]
   if ident:
    if 'U6'in ident:sps=next(t['sps']for t in oldtab('all_modes')if t['short']==ident)
    else:sps=refs[ident]['sps']
   else:sps=f'0x{0xD800+k:04X}'
   a=dict(id=k,name=n+'-'+h,sps=sps,family=n,part=h,role=role,scope=layer,units=' '.join(map(str,vec)),sizes=' '.join(v['n']for v in used),tables=len(ids),weight_B=32*sum(1+(t<40)for t in ids),sum_local=sum(int(v['n']) for v in used),trail=int(any(ntrail[t]for t in ids)),A=sum(t<40 for t in ids),B=sum(40<=t<88 for t in ids),C=sum(t>=88 for t in ids),parent=ident,keys=keystr(ids))
   catalog.append(a);mapping[code0]=a
  ledger.append(dict(family=n,part=h,role=role,scope=layer,alias=n+'-'+h,name=a['name'],mode=a['id'],sps=a['sps']))
  return a
 off=[0,4,8,12]
 for n,vec in family.items():
  a=add(n,'ALL','joint',vec);arch.append(a);nums[n]=a['id']
 for n,vec in family.items():
  for j in range(4):
   use=off.copy();use[j]=vec[j];add(n,str(j+1),'single',use)
   z=vec.copy();z[j]=off[j];add(n,'minus'+str(j+1),'drop',z)
   if n not in ('A','W'):
    a=family['R'].copy();a[j]=vec[j];add(n,'swap'+str(j+1),'swap',a)
  if n in ('R','H','B','L','H56','B56','L28','L27','L40','H78','UX','X32','X28','Pr','SF'):
   for mask0 in [3,5,6,9,10,12]:
    vv=[vec[j]if mask0>>j&1 else off[j]for j in range(4)]
    add(n,''.join(str(j+1) for j in range(4)if mask0>>j&1),'pair',vv)
   for l0,h in [(1,'Six'),(2,'Full')]:add(n,h,'merge',vec,l0)
 assert len(set(r['sps']for r in catalog))==len(catalog)<500
 write(tables/'aliases.csv',ledger);write(tables/'modes.csv',catalog);write(tables/'candidates.csv',arch)
 ids0=sorted({int(a)for t in catalog for a in t['units'].split()})
 write(tables/'banks.csv',[x[i]for i in ids0])
 banklist(x,meta/'full.list')
 put(meta/'families.json',family)
 print('modes',len(catalog),'kernels',len(ids0),'hash',sha(tables/'modes.csv'))
 for q in arch:print(q['id'],q['family'],q['sizes'],q['tables'],q['weight_B'],q['trail'])
if __name__=='__main__':freeze()
