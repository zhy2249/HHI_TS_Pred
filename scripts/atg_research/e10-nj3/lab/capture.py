from observe import *
def raw(k):return root/'raw'/k
def more(k):
 r=ltr[k];u=Path.home()/'.codex/worktrees'
 if r['cfg']=='RA':
  y=u/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
  y=y/rd(y/'ok.json')['attempt'];f=y/'stream.bin'
 else:
  y=u/('atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data'if r['seq']=='RaceHorsesC'else'atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data')/k;f=y/'input.bin'
 log0=y/'encode.log';assert sha(log0)==r['log']
 md=re.findall(r'\[MD5:([\w,]+)\]',log0.read_text())
 return f,md,raw(k)/'events.dat'
ltr={q['case']:q for q in rows(G/'tables/later_cases.csv')}
allcases={**tests,**ltr}
def origin0(k):return more(k) if k in ltr else sourcepaths(k)
def bankpath(k):return raw(k)/'banks.dat' if k in ltr else banks(k)
def checked(k,exe,file,md,path0,stem,core):
 r=run([exe,'-b',file,'--SEIDecodedPictureHash=1'],path0,stem,core)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(path0/(stem+'.log')).read_text())==md,(k,exe)
 return r
@lru_cache(None)
def obsid():return sha(obs)
def one(k,pin):
 train=k in prior;q=prior[k]if train else allcases[k];d=raw(k);d.mkdir(exist_ok=True,parents=True);stamp=d/'ok.json'
 if stamp.exists():
  fl=rd(stamp);assert fl['app']==obsid() and fl['stream']==q['source']
  return rows(d/'count.csv')
 f,md,ev=origin0(k);assert sha(f)==q['source']and len(md)==int(q['frames'])
 if train:put(d/'training.seed',str(list(W0).index(k)+20261227)+'\n')
 r=checked(k,obs,f,md,d,'capture',pin)
 bvi=rows(d/'n.csv');items=[]
 if not train:
  bp=bankpath(k)
  if k in ltr:
   checked(k,S/'bin/TraceReader',f,md,d,'events',pin)
   checked(k,Y/'bin/Observe',f,md,d,'banks',pin)
   (d/'sf.dat').unlink(missing_ok=True)
  else:assert sha(bp)==q['banks'] and sha(ev)==q['trace']
  ref0=np.memmap(bp,dtype='<u2',mode='r').reshape(-1,7)
 for task0 in groups:
  unit=[t for t in bvi if int(t['f'])==task0]
  fn=d/f'g{task0}.dat';num=sum(int(v['kept'])for v in unit);size=8+width[task0]
  assert fn.stat().st_size==size*num
  ds=sha(fn)
  if not train:
   sm=np.memmap(fn,mode='r',dtype=np.uint8).reshape(-1,size)
   a0=atom0[task0];z0=ref0[:,6]>>8;old=ref0[(z0>=a0)&(z0<a0+ntag[task0])]
   assert len(old)==num,(k,task0,num,len(old))
   assert np.all((old[:,6]>>8)-a0==sm[:,6]),(k,task0,'tag')
   for j,ix in enumerate((0,1,4)):
    z=sm[:,2*j].astype('u2')+256*sm[:,2*j+1].astype('u2')
    assert np.array_equal(z,old[:,ix]),(k,task0,j,int(np.sum(z!=old[:,ix])))
   del sm,old
  for a in unit[:ntag[task0]]:
   items.append(dict(case=k,role=q['role']if train else q['window'],cfg=q['cfg'],seq=q['seq'],qp=q['qp'],frames=q['frames'],family=task0,part=a['t'],count=a['count'],kept=a['kept'],sha=ds,stream=q['source'],app=obsid(),kib=r['kib']))
  cold(fn)
 if not train:
  del ref0;cold(bp)
 write(d/'count.csv',items);put(stamp,dict(case=k,app=obsid(),stream=q['source'],hash=sha(d/'count.csv'),trace='' if train else sha(ev),banks='' if train else sha(bp),kib=r['kib']))
 return items
def stage(keys,label,n=3):
 def lane(i):
  results=[]
  for j,k in enumerate(keys[i::n]):
   results+=one(k,i*2)
   if j%5==0:log(label,i,j,k)
  return results
 with cf.ThreadPoolExecutor(n)as pool:out=sum(pool.map(lane,range(n)),[])
 write(tables/(label+'.csv'),out)
 log('finished',label,len(keys),max(int(q['kib'])for q in out))
def main():
 assert {v['source']for v in prior.values()}.isdisjoint({v['source']for v in allcases.values()})
 assert {v['seq'].lower()for v in prior.values()}.isdisjoint({v['seq'].lower()for v in allcases.values()})
 stage(['LB_BQMall_s64_f32_q22','RA_Johnny_s64_n33_q37','RA_PartyScene_s96_n33_q27'],'pilot')
 stage(list(prior),'bvi')
 stage(list(tests),'test')
 stage(list(ltr),'later',2)
if __name__=='__main__':main()
