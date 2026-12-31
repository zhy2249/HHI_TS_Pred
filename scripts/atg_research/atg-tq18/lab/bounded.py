"""Execute only the pending TQ18 matrix in a temporary per-user memory cgroup."""
from runner import *
import fcntl,long6
from results import report,certify
from pathlib import Path
boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()
cg=P('/sys/fs/cgroup')/P('/proc/self/cgroup').read_text().strip().split('::/')[1]
def readcg(k):
 p=cg/('memory.'+k);return p.read_text().strip() if p.exists() else 'unavailable'
def preflight():
 print(stamp(),'bounded native',boot,cg,readcg('high'),readcg('max'),readcg('swap.max'),flush=True)
 assert int(readcg('max'))<=13*1024**3 and int(readcg('high'))<=11*1024**3
 for p in out.glob('*/AI_*'):certify(p)
 assert len(list(out.glob('*/AI_*/ok.json')))==24
 for args in long6.order():
  d,u=makejob(*args)
  if not d.is_dir():continue
  assert u==load(d/'plan.json')
  if (d/'ok.json').is_file():
    certify(d);continue
  if (d/'enc.log.time.json').is_file():
   assert load(d/'enc.log.time.json')['status']==0
   continue
  if (d/'snapshot.json').is_file():
   assert load(d/'worker.json')['boot']!=boot and not(d/'failed.json').exists()
   dst=root/'saved-process'/d.parent.name/d.name;dst.parent.mkdir(parents=True,exist_ok=True)
   assert not dst.exists()
   d.rename(dst)
   continue
  if (d/'enc.log').is_file():
   assert load(d/'enc.log.pid.json')['started'] < time.time()-float(P('/proc/uptime').read_text().split()[0])
   dst=root/'interrupted3'/boot/d.parent.name/d.name;dst.parent.mkdir(parents=True,exist_ok=True)
   assert not dst.exists()
   d.rename(dst)
 assert not list(out.glob('*/*/failed.json'))
def resource():
 while True:
   with (root/'logs/memory.tsv').open('a')as fp:
    fp.write('\t'.join([stamp(),cg.name,readcg('current'),readcg('peak'),readcg('swap.current'),readcg('events').replace('\n',','),P('/proc/meminfo').read_text().splitlines()[1].strip()])+'\n')
   time.sleep(30)
def checked(*args):
 z=point(*args)
 d=out/args[0]/f'{args[1]}_{args[2]}_q{args[3]}'
 certify(d)
 a=encframes((d/'enc.log').read_text(errors='replace'));keys=('poc','frame','qp','bits','y','u','v','md5')
 for name in ['interrupted','interrupted2','saved-process']:
  p=root/name/d.parent.name/d.name/'enc.log'
  if not p.is_file():continue
  b=encframes(p.read_text(errors='replace')); assert len(a)>=len(b) and all(all(p[k]==q[k] for k in keys) for p,q in zip(a,b)),(d,name)
 return z
def main():
 with (root/'controller.lock').open('a')as l:
  fcntl.flock(l,fcntl.LOCK_EX|fcntl.LOCK_NB)
  preflight()
  threading.Thread(target=resource,daemon=True).start()
  long6.point=checked
  sys.argv=['long6.py','run']
  long6.main()
  report(strict=True)
  subprocess.run([sys.executable,'-u',str(root/'lab/bench.py')],check=True)
  print(stamp(),'finished',readcg('events'),flush=True)
if __name__=='__main__':main()
