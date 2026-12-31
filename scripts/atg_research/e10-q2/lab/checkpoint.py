from core import *
import time
def invalid(f):
 try:
  r=rd(f);assert r['status']==0 and sha(f.with_suffix('.log'))==r['log']
  return False
 except Exception:return True
def stale(f):
 out=root/'work'/'incomplete'/f.relative_to(root)
 out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists():out=out.with_name(out.name+str(time.time_ns()))
 f.rename(out)
if __name__=='__main__':
 for f in (root/'work').glob('*/ok.json'):
  try:
   r=rd(f);assert r['price']==sha(f.parent/'price.csv') and r['access']==sha(f.parent/'pack.dat.csv')
   for q in rows(f.parent/'price.csv'):
    a=root/'streams'/q['case']/(q['name']+'.bin')
    if a.is_file():assert q['digest']==sha(a)
  except Exception:log('invalid rate',f.parent.name);stale(f)
 for sub in ('clock','check','guard'):
  v=[p for p in (root/sub).rglob('*.ok')if invalid(p)]
  log(sub,'non-durable',len(v))
  for f in v:stale(f)
 for f in (root/'variants').glob('*/EncoderApp'):
  if f.stat().st_size<10*1024*1024:stale(f.parent)
 for f in (root/'native').glob('*/*/enc.json'):
  try:
   r=rd(f);assert sha(f.parent/'rec.yuv')==rd(p/'e10-st1/tests/native'/f.parent.name/'Current/ok.json')['recon']and b'Total Time:'in (f.parent/'enc.log').read_bytes()
  except Exception:stale(f)
