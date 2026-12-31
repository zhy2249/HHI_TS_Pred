from runner import *
def turn(j,m,previous,cfg):
 t=titles[j%2];q=Q[j//2];d=out/previous/f'{cfg}_{t}_q{q}'
 while not(d/'ok.json').exists():
  if (d/'failed.json').exists():raise RuntimeError(f'blocked by {d}')
  time.sleep(3)
 return point(m,cfg,t,q,cores[j])
def start(m,previous,cfg):
 bad=[]
 with ThreadPoolExecutor(8)as pool:
  tasks={pool.submit(turn,j,m,previous,cfg):j for j in range(8)}
  for f in as_completed(tasks):
   j=tasks[f]
   try:f.result()
   except Exception as ex:
    d=out/m/f'{cfg}_{titles[j%2]}_q{Q[j//2]}';d.mkdir(parents=True,exist_ok=True)
    print(stamp(),'FAIL',j,str(ex),flush=True);put(d/'failed.json',dict(error=str(ex)));bad.append(j)
 if bad:raise RuntimeError(bad)
if __name__=='__main__':start(*sys.argv[1:])
