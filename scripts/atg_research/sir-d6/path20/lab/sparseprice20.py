from residual20 import *
from pack16 import metadata,D as bases
def base_layout(mask):
 form,fields,itype,gates,pattern=metadata()
 fixed=430;saved=0;det=0;tests=0;tables=0;offset=0;calls=0
 for g,w in enumerate(K):
  if w==0:continue
  u=set();h=17+48*len(gates[g]);bias=np.zeros(len(gates[g]),int)
  bw=np.fromfile(work16/'Z4.data',dtype='i1').reshape(354,64)
  for j in range(w):
   if not(int(mask[g])>>j&1):continue
   a=spec[offset+j]
   for t,(task,active)in enumerate(gates[g]):
    if active>>j&1:bias[t]+=int(bases[offset+j,2])+int(bases[offset+j,3+task])*int(min(bw[offset+j]))
   c=int(a['conditions']);key=int(a['mask'])
   if c==0:continue
   u.update(form[g,j,r]for r in range(6)if key>>r&1)
   bits=int(a['bits'])*(1<<c)
   h+=10+3*len(gates[g])+8*c+bits
   tables+=int(c>1);tests+=int(a['active'])*c;calls+=int(a['active'])*(c>1);saved+=bits
  assert max(abs(bias))<32768
  h+=24*len(u);det+=len(u);fixed+=(h+7)//8;offset+=w
 return dict(fixed=fixed,responses=saved/8,distinct=det,tests=tests,lookups=calls,tables=tables)
def unpack(v):
 w=np.fromfile(work20/'sparse.bin',dtype='u1').reshape(35,-1)[v]
 return w[:80].view('<u4'),w[80:].view('<i2').reshape(37,56)
def price(write=True):
 meta=tab20('sparse')
 old={v['i']:v for v in tab18('paths')if v['variant']=='3'}
 result=[];items=[]
 rows=tab20('trial')
 base=base_layout([2**int(k)-1 for k in K]);assert base['fixed']==14306 and base['tables']==325 and base['tests']==4111032767
 for k,arr in by(rows,lambda v:int(v['id'])).items():
  assert len(arr)==len(old)==25 and set(v['i']for v in arr)==set(old)
  if k<0:
   assert all(old[u['i']]['hash']==u['digest']and old[u['i']]['payload']==u['payload']for u in arr)
   continue
  m=meta[k];label=m['label'];mask,v=unpack(k)
  size=base_layout(mask)
  overhead=0;nactive=0
  if m['kind']!='none':
   B=basis(m['kind']);overhead=5 # active-task mask, basis is fixed by the implementation
   for j in range(37):
    if not np.any(v[j]):continue
    d=np.rint(v[j]@B.T/(B*B).sum(axis=1)).astype(int);assert np.array_equal(d@B,v[j])
    e=max(0,int(math.ceil(math.log2(max(1.,max(abs(d))/127.)))))
    assert np.array_equal((d>>e)<<e,d)and abs(d>>e).max()<=127
    overhead+=len(B)+1;nactive+=1
  values=[]
  for u in arr:
   i=u['i'];r=old[i];b=co[i];assert b['part']=='select'
   sc=100./int(b['bits']);a=lambda t:(float(u[t])-float(r[t]))*sc
   row=dict(label=label,i=i,seq=b['seq'],cfg=b['cfg'],qp=b['qp'],nominal=a('cost'),fee=a('payload'),first=a('first'),ep=a('ep'),changed=100*int(u['row'])/int(b['regular']))
   values.append(row)
  items.extend(values)
  cur=report(values,['nominal','fee','first','ep','changed'],[])
  record=dict(label=label,index=k,**size,charge=overhead,roles=nactive,storage=47412-14306+size['fixed']+overhead,traffic=m['work'],test_pct=size['tests']*100/base['tests'],lookups_pct=size['lookups']*100/base['lookups'])
  for q in cur:
   for s in ('nominal','fee','changed'):record[q['cfg']+'_'+s]=q[s]
  result.append(record)
 for k,v in [('trial_summary',result),('trial_points',items)]:
  if write:save20(k,v)
  else:assert tab20(k)==[{a:str(q)for a,q in r.items()}for r in v]
 for v in result:print(v['label'],v['storage'],round(v['test_pct'],1),round(v['LB_fee'],5),round(v['RA_fee'],5))
 return result
if __name__=='__main__':price()
