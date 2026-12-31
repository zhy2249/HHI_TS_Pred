from charge20 import *
from pack16 import Bits
cases=['whole_12_B','bias_40_A']
def pack(key):
 meta=tab20('realloc');row=next(r for r in meta if r['label']==key)
 idx=int(row['idx'])
 mask=grid()[idx][1]
 w=np.fromfile(work20/'realloc.bin','i1').reshape(len(meta),354,64)[idx].astype(int)
 base=base_layout(mask)
 f,fields,_,gates,ratio=metadata()
 b=Bits();add=b.put
 add('header',16,0)
 for v in ratio:add('odds',16,v)
 for g in range(20):add('header',16,0)
 starts={};k0=0;tests=0
 for g,n in enumerate(K):
  if n==0:continue
  starts[g]=b.n//8
  rows=[];bias=[0]*len(gates[g]);conditions=set()
  for j in range(n):
   t=spec[k0+j];a=w[k0+j];mn=int(min(a));step=int(t['step'])
   mt=int(t['mask'])if mask[g]>>j&1 else 0
   subset=[x for x in range(64) if not x&~mt]
   order=[r for r in range(6)if mt>>r&1]
   table=[int((a[x]-mn)//step)for x in subset]
   # Verify all six-bit addresses, including holdout addresses not present in a fit.
   calc=np.array([mn+step*table[sum(((x>>v)&1)<<k for k,v in enumerate(order))]for x in range(64)])
   assert np.array_equal(calc,a)
   terms=[]
   for u,(task,act)in enumerate(gates[g]):
    mult=int(bases[k0+j,3+task])*int((act>>j)&1)
    terms.append(mult);bias[u]+=int(bases[k0+j,2])*int((act>>j)&1)+mn*mult
   if not order:continue
   group=[f[g,j,v]for v in order];conditions.update(group)
   rows.append((int(t['bits']),group,terms,step,table));tests+=int(t['active'])*len(order)
  k0+=n
  terms=sorted(conditions)
  add('header',8,len(terms));add('header',5,len(rows));add('header',4,len(gates[g]))
  for attr,constant in terms:add('predicates',9,fields.index(attr));add('predicates',15,constant,True)
  for j,(task,act)in enumerate(gates[g]):add('routes',2,task);add('routes',30,act);add('bias',16,bias[j],True)
  for size,atoms,mx,step,table in rows:
   add('header',3,len(atoms));add('header',4,size);add('header',3,int(math.log2(step)))
   for v in mx:add('routes',3,v,True)
   for v in atoms:add('links',8,terms.index(v))
   for v in table:add('responses',size,v)
  b.align()
 out=b.raw()
 for g,pos in starts.items():out[390+g*2:392+g*2]=int(pos).to_bytes(2,'little')
 assert len(out)==base['fixed'] and len(out)+33106==int(row['size'])and tests==int(row['tests'])
 return out
def guard():
 assert sha(pub18/'frozen.json')=='fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3'
 assert len({r['seq']for r in co.values()})==29 and all(len({v['part']for v in g})==1 for g in by(list(co.values()),lambda x:x['seq']).values())
 assert all(co[r['i']]['part']=='train'for r in tab20('gradient'))
 assert all(co[r['i']]['part']=='select'for r in tab20('realloc_raw'))
 meta=tab20('realloc')
 selected=[]
 for k in ['full_A']+cases:
  blob=pack(k)
  if k=='full_A':
   assert blob==(work16/'Sum384.model').read_bytes()
   continue
  f=work20/(k+'.model')
  if f.exists():assert f.read_bytes()==blob
  else:
   with f.open('wb')as h:h.write(blob);h.flush();os.fsync(h.fileno())
  u=next(x for x in meta if x['label']==k)
  selected.append(dict(**u,binary=sha(f)))
 files=[pub18/'frozen.json',work18/'Wave18.bin',work18/'Gate18.bin',t/'cohort.csv',work16/'Z4.data',work20/'realloc.bin',work20/'projection.bin',*[work20/(k+'.model')for k in cases]]
 files.extend(lab20/k for k in 'decompose20.cpp observer20.hpp link20.hpp trial20.cpp jointscore20.cpp project20.py residual20.py sparseprice20.py cofit20.py fisher20.cpp charge20.py encode20.py validate20.cpp'.split())
 files.extend(tb20/(k+'.csv')for k in 'realloc_scores sparse trial_summary plans gradient realloc'.split())
 info=dict(trial='D6-20-projection',use='BVI-DVC offline rank and payload experiment',selection='Choose a moderate resource point with less than 0.020 pp loss on both development configurations and the least balanced loss in the roughly 40 percent traffic reduction band. Also keep Wave18, no Z4 and blank-history linear controls. No CTC for fitting, selection or evaluation in this comparison.',held='35 old BVI streams observed in other rounds, frozen choices only, no fresh video encoding',choices=selected,files={str(z.relative_to(root)):sha(z)for z in files})
 x=pub20/'choices.json';p0=json.dumps(info,indent=2)+'\n'
 if x.exists():assert p0==x.read_text()
 else:put(x,p0)
 print(sha(x))
if __name__=='__main__':guard()
