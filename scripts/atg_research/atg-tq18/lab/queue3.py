"""Hand the pending triplets to the existing workers one at a time.
Only create new (not yet requested) plans. There is no interaction with
the codec or with any encoded data. Pending plan FIFOs live in XDG_RUNTIME_DIR.
"""
from runner import *
from long6 import order
import fcntl,errno,tempfile
base=root/'queue3'
base.mkdir(exist_ok=True)
plans=base/'plans';plans.mkdir(exist_ok=True)
all_args=list(order())
def triplet(c,t,q):
 jobs=[j for j in all_args if j[1:4]==(c,t,q)]
 assert len(jobs)==3
 return jobs
def folder(j):return out/j[0]/f'{j[1]}_{j[2]}_q{j[3]}'
def verified(group):
 return all((folder(j)/'ok.json').is_file() for j in group)
def live():
 with (root/'follow.lock').open('a')as h:
  try:fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:return True
  return False
def send(link,src,pipe):
 # The running worker will load and recheck this exact JSON against makejob().
 raw=src.read_bytes()
 try:fd=os.open(pipe,os.O_NONBLOCK|os.O_WRONLY)
 except OSError as e:
  if e.errno==errno.ENXIO:return False
  raise
 try:
  assert link.is_symlink()and link.readlink()==pipe
  assert len(raw)<os.fpathconf(fd,'PC_PIPE_BUF')
  regular=link.parent/'admitted.json'
  regular.write_bytes(raw);regular.replace(link)
  assert os.write(fd,raw)==len(raw)
 finally:os.close(fd)
 pipe.unlink()
 return True
def check():
 with tempfile.TemporaryDirectory(dir=base)as t:
  p=P(t);link=p/'plan.json';src=p/'next';pipe=p/'waiting'
  os.mkfifo(pipe,0o600);link.symlink_to(pipe)
  _,record=makejob(*all_args[0]);put(src,record)
  with ThreadPoolExecutor(1)as e:
   reader=e.submit(load,link)
   while not send(link,src,pipe):time.sleep(.02)
   assert reader.result()==record==load(link)
 print('pending-plan transport tested')
def runqueue():
 if not live():raise RuntimeError('Expected the existing worker')
 stage=[triplet('LB',titles[0],22)+triplet('LB',titles[1],27)]
 # Both ongoing triplets drain. Finish all LB, then all RA, with three
 # encoders per group. Each worker requests one identical plan per mode.
 for c,idx,qs in [('LB',1,[32,37]),('LB',0,[27,32,37]),('RA',1,Q),('RA',0,Q)]:
  stage.extend(triplet(c,titles[idx],q)for q in qs)
 serial=[j for g in stage[1:]for j in g]
 assert len(serial)==39 and len(set(serial))==39
 assert verified(triplet('LB',titles[1],22))
 assert all((folder(j)/'plan.json').is_file()for j in stage[0])
 assert all(not folder(j).exists()for j in serial)
 assert all((root/'run'/m/f'AI_{t}_q{q}'/'ok.json').is_file()for m in ('Current','B0','D0')for t in titles for q in Q)
 fifo=P(tempfile.mkdtemp(prefix='tq18-plans-',dir=os.environ['XDG_RUNTIME_DIR']))
 controls={};sheet=[]
 for i,g in enumerate(stage):
  for j in g:
   d,u=makejob(*j)
   if i:
    src=plans/(j[0]+'_'+d.name+'.json')
    put(src,u);controls[j]=(d/'plan.json',src,fifo/src.name)
   else:assert load(d/'plan.json')==u
   sheet.append(dict(group=i,method=j[0],cfg=j[1],seq=j[2],qp=j[3],pin=j[4],n=u['n'],encoder=u['enc'],decoder=u['dec']))
 write(base/'queue.csv',sheet)
 def mark(state,i):
  data=dict(state=state,group=i,submitted=len(serial),active_at_handoff=6,triplets=13,limit=3,updated=stamp())
  put(base/'status.json',data);print(data,flush=True)
 try:
  for link,src,pipe in controls.values():
   link.parent.mkdir(exist_ok=False);os.mkfifo(pipe,0o600)
   link.symlink_to(pipe)
  mark('draining_current_jobs',0)
  for i,g in enumerate(stage):
   if i:
    mark('dispatch',i);waiting=set(g)
    while waiting:
     if not live():raise RuntimeError('Original worker stopped')
     for j in list(waiting):
      if send(*controls[j]):waiting.remove(j)
     if waiting:time.sleep(.5)
    mark('running',i)
   while not verified(g):
    if not live():raise RuntimeError('Original worker stopped')
    for j in g:
     v=folder(j)
     if (v/'failed.json').exists()and not (v/'ok.json').exists()and i>0:raise RuntimeError('Check '+str(v))
    time.sleep(5)
  mark('coding_verified',len(stage)-1)
  while live():time.sleep(8)
  complete=len(list(out.glob('*/*/ok.json')))==72 and (root/'tables/timing.csv').is_file() and len(read(root/'tables/rounds.csv'))==504
  mark('complete'if complete else'check_timing',len(stage)-1)
 finally:
  for link,src,pipe in controls.values():
   if link.is_symlink()and link.readlink()==pipe:link.unlink()
   if pipe.is_fifo():pipe.unlink()
  if not any(fifo.iterdir()):fifo.rmdir()
if __name__=='__main__':
 if 'check'in sys.argv:check()
 else:
  with (base/'control.lock').open('a')as h:
   fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB)
   runqueue()
