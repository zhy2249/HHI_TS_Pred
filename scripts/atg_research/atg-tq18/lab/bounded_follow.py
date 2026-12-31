from repair import *
def existing(title):
 for x in long6.order():
  if x[1:4]!=('LB',title,22):continue
  d,u=makejob(*x)
  if (d/'ok.json').is_file():checked(*x)
  elif (d/'enc.log.time.json').is_file():recover(*x)
  else:raise RuntimeError('missing QP22 point '+str(x))
  if title==titles[0] and (d/'failed.json').exists():(d/'failed.json').rename(d/'issue.mixed.json')
def lane(title):
 if title==titles[0]:
  print(stamp(),'waiting for existing LB C q22 triplet',flush=True)
  with (root/'controller.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   existing(title)
   for d in out.glob('*/LB_FourPeople_q22'):
    if(d/'failed.json').exists():
     assert (d/'ok.json').is_file()
     certify(d);(d/'failed.json').rename(d/'issue.mixed.json')
 else:existing(title)
 with ThreadPoolExecutor(3) as pool:
  for c in ['LB','RA']:
   for q in Q:
    if c=='LB' and q==22:continue
    tasks=[x for x in long6.order() if x[1:4]==(c,title,q)]
    assert len(tasks)==3
    fut={pool.submit(checked,*x):x for x in tasks}
    err=[]
    for job in as_completed(fut):
     try:job.result()
     except Exception as ex:
      d,_=makejob(*fut[job]);put(d/'failed.json',dict(error=str(ex),info=traceback.format_exc()));err.append(fut[job])
      print(stamp(),'FAIL',fut[job],traceback.format_exc(),flush=True)
    if err:raise RuntimeError(err)
    print(stamp(),'verified triplet',title,c,q,flush=True)
def main():
 with (root/'follow.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  assert int(readcg('max'))<=13*1024**3
  print(stamp(),boot,cg,flush=True);threading.Thread(target=resource,daemon=True).start()
  with ThreadPoolExecutor(2)as pool:
   arr=[pool.submit(lane,t) for t in titles]
   for r in as_completed(arr):r.result()
  report(strict=True)
  subprocess.run([sys.executable,'-u',str(root/'lab/bench.py')],check=True)
  print(stamp(),'completed',readcg('events'),flush=True)
if __name__=='__main__':
 import traceback
 main()
