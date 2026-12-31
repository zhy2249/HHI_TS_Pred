from source6 import *
from grid6 import trans
import numpy as np
from observe6 import site
from pack import count,payload,signal
hold=site()
refx=ix([q for q in rows(v5/'tables/hold_points.csv') if q['mode']=='38'],'case')
tr=ix(read('areas'),'case')
frozen0=ix([q for q in rows(v5/'tables/points.csv')if q['mode']=='38'],'case')
holdarms=[19,23,27,31,34,35,37,38,4,33,36,8]
groups={'leaders':[31,32,1,2,4,8,16,30,29,27,23,15,19,33,34,35,36,37,38],
        'strict1':[101,102,104,108,116],
        'strict2':[130,129,127,123,115,119]}
groups['subsets']=[i for i in range(1,33)if i not in groups['leaders']]
assert sorted(sum(groups.values(),[]))==sorted(selected())
def dump(arms,f):
 lines=[];index={int(t['field']):int(t['col'])for t in fields}
 for i in arms:
  items=banks(i);lines.append(f'{i} 2')
  for g,z in enumerate(items):
   assert len(z['tables'])==[30,26][g]and int(z['g'])==g
   lines.append(f"{len(z['tables'])} {z['bias']}")
   for t in z['tables']:
    expr=[]
    for v,k in t['tests']:
     assert enabled(i,fields[index[v]])
     expr.extend([index[v],k])
    assert len(expr)==12 and len(t['weights'])==64 and 0<=min(t['weights'])<=max(t['weights'])<=15
    lines.append(' '.join(map(str,expr+[s*t['unit']for s in t['weights']])))
 put(f,'\n'.join(lines)+'\n')
def crop(k):
 cfg=k[4:];q=s1/'tests/native'/cfg/'Current';sig=rd(q/'ok.json');orig=q/'v.bin'
 a=traces/k;stage=v5/'replay'/k/'n1v5.dat'
 assert sha(orig)==sig['stream']
 if not (a/'two.dat').exists():
  run([bin0/'Area','-b',orig,'--SEIDecodedPictureHash=1'],a,'read')
  assert (a/'read.log').read_text().count('(OK)')==sig['n']
  x=np.memmap(stage,mode='c',dtype='<u2').reshape(-1,D)
  trans(k,x,rd(meta/'grid.json'));x.tofile(a/'two.dat')
 return orig,s2/'tests/native'/cfg/'trace/events.dat',stage,sig['n']
def case(k,stage,arms,score):
 a=root/'replay'/k;pt=a/(stage+'.csv');logs=a/(stage+'.json')
 dst=a/(stage+'.data');w=a/(stage+'.cost')
 orig=traces/k/'two.dat';isCrop=k.startswith('crop')
 if isCrop:
  raw,events,f,n=crop(k)
 else:
  raw=Path(cases[k]['file']);f=trace(k)
  assert sha(raw)==tr[k,]['source']and sha(f)==tr[k,]['archive']
  n=int(cases[k]['frames'])
  events=s2/'traces'/k/'events.dat'
  if not events.is_file():events=v5/'hold'/k/'events.dat'
  assert rd(events.parent/'ok.json')['digest']==sha(events)
 sig=dict(src=sha(raw),binary=sha(bin0/'replay'),trace=sha(f),short=sha(orig),events=sha(events),scores=sha(score))
 if logs.exists():
  q=rd(logs);assert q['id']==sig and q['cost']==sha(w)and (isCrop or q['points']==sha(pt))
  return q
 u=run([bin0/'replay',events,f,dst,w,score,orig],a,stage)
 assert f'verified {n} frames, {len(arms)+1} arms' in (a/(stage+'.log')).read_text()
 cur=raw.read_bytes();ref=count(cur);ar=[]
 for j,plain in payload(cur,dst,[255]+arms,n):
  i=j if j<255 else 0
  trial=signal(plain,version(i)) if i else plain
  if not i:assert cur==plain
  tot=count(trial);fee=tot-count(plain)
  assert fee in (24,48)if i else fee==0
  assert tot==ref+8*(len(trial)-len(cur))
  if i==31:
   a0=signal(plain,0x9c26)
   target=refx[k,]['stream']if k in hold else sha(v5/'replay'/k/'38.bin')
   assert hashlib.sha256(a0).hexdigest()==target,(k,target)
   if not isCrop:assert tot==int((refx if k in hold else frozen0)[k,]['bits'])
  if i:(a/f'{i}.bin').write_bytes(trial)
  if not isCrop:
   t=refx[k,]if k in hold else cat[k];fps=int(t['fps'])
   ar.append(dict(case=k,cfg=cases[k]['config'],seq=cases[k]['seq'],qp=t['qp'],start=t['start'],frames=n,fps=fps,mode=i,method=name(i),code=hex(version(i)),mask=mask(i),width=width(i),bits=tot,ref_bits=ref,signal_bits=fee,delta_pct=100*(tot/ref-1),rate_kbps=tot*fps/1000/n,anchor_kbps=ref*fps/1000/n,y=t['y'],u=t['u'],v=t['v'],stream=hashlib.sha256(trial).hexdigest(),reference=sig['src']))
 write(pt,ar);dst.unlink()
 stamp=dict(id=sig,frames=n,cost=sha(w),peak=u['kib'],points=sha(pt)if ar else'',ids=arms)
 put(logs,stamp);return stamp
def go(stage,arms,keys):
 f=meta/(stage+'.weights')
 dump(arms,f)
 put(meta/(stage+'.json'),dict(arms=arms,score=sha(f),models={str(i):[sha(bankname(i,j))for j in range(2)]for i in arms}))
 def job(k):return case(k,stage,arms,f)
 with cf.ThreadPoolExecutor(2)as pool:r=list(pool.map(job,keys))
 log(stage,len(r),len(arms))
def reportc(stage,arms,ks):
 a=[];b=[];audit=[]
 for k in ks:
  base=root/'replay'/k;h=rd(base/(stage+'.json'));assert h['ids']==arms
  assert sha(base/(stage+'.csv'))==h['points']
  for t in rows(base/(stage+'.csv')):
   i=int(t['mode'])
   if i:assert t['stream']==sha(base/f'{i}.bin')
   if i or stage in ('leaders','valid'):a.append(t)
  for t in rows(base/(stage+'.cost')):
   if int(t['mask'])or stage in ('leaders','valid'):b.append(dict(case=k,cfg=cases[k]['config'],**t))
  audit.append(dict(case=k,stage=stage,arms=len(arms),frames=h['frames'],**h['id'],current='byte_exact',replay='inverse_ok',match_V5='exact_if_retagged'if 31 in arms else''))
 return a,b,audit
def save(gr,keys,prefix):
 data=[reportc(s,t,keys)for s,t in gr.items()]
 for idx,nm in enumerate(['points','cost','audit']):write(tables/(prefix+nm+'.csv'),sum([t[idx]for t in data],[]))
if __name__=='__main__':
 for stage in sys.argv[1:]:
  if stage=='valid':go(stage,holdarms,hold);save({'valid':holdarms},hold,'hold_')
  else:
   arms=groups[stage]
   while not all((root/'work'/f'{i}_{g}'/'ok.json').is_file()for i in arms for g in (0,1)):time.sleep(5)
   go(stage,arms,ev+['cropLB','cropRA'])
   save({stage:arms},ev,stage+'_')
   if stage=='strict2':save(groups,ev,'')

