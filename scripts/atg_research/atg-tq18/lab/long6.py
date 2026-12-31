from runner import *
modes=['Current','B0','D0']
def order():
 # Three modes share a group of three physical cores. Rotate which codec takes
 # which core after every point. Same-pin counterpart uses separate SMT context.
 for index,(cfg,seq) in enumerate([('LB',titles[0]),('LB',titles[1]),('RA',titles[0]),('RA',titles[1])]):
  for j,q in enumerate(Q):
   for k,m in enumerate(modes):
    pin=(index%2)*6+((k+j+index)%3)*2+index//2
    yield (m,cfg,seq,q,pin)
def main():
 jobs=list(order());assert len(jobs)==48
 plan=[]
 for args in jobs:
  d,u=makejob(*args)
  plan.append(dict(case=d.name,mode=u['mode'],qp=u['qp'],seq=u['seq'],frames=u['n'],core=u['core'],sample=u['ts'],cfg=u['cfg'],enc=u['enc'],dec=u['dec'],raw=u['video'],cfg_sha=u['config'],sequence_sha=u['sc']))
 write(root/'tables/long_plan.csv',plan)
 if 'run'not in sys.argv:return
 missing=[]
 for c in modes:
  for i,t in enumerate(titles):
   for j,q in enumerate(Q):
    path=out/c/f'AI_{t}_q{q}'
    if not (path/'ok.json').is_file():missing.append(path)
 if missing:raise RuntimeError('AI verification not complete: '+str(missing))
 def lane(ix):
  cfg,t=[('LB',titles[0]),('LB',titles[1]),('RA',titles[0]),('RA',titles[1])][ix]
  with ThreadPoolExecutor(3)as pool:
   for q in Q:
    if list(out.glob('*/*/failed.json')): return
    group=[job for job in jobs if job[1:4]==(cfg,t,q)]
    fut={pool.submit(point,*job):job for job in group}
    for f in as_completed(fut):
     j=fut[f]
     try:f.result()
     except Exception as ex:
      d=out/j[0]/f'{cfg}_{t}_q{q}';d.mkdir(exist_ok=True,parents=True)
      print(stamp(),'FAIL',j,ex,flush=True);put(d/'failed.json',dict(error=str(ex)))
 def by_title(k):
  for ix in (k,k+2):
   lane(ix)
   if list(out.glob('*/*/failed.json')): return
 with ThreadPoolExecutor(2)as pool:
  f=[pool.submit(by_title,k) for k in range(2)]
  for t in as_completed(f):t.result()
 assert all((out/m/f'{u}_{t}_q{q}'/'ok.json').exists() for m,u,t,q,c in jobs)
if __name__=='__main__':main()
