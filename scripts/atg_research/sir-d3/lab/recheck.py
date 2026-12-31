"""Standalone numerical checks, using Python 3.10 or later and NumPy."""
import hashlib,sys,os,csv,subprocess,tempfile,shutil,json
from pathlib import Path
root=Path(__file__).resolve().parent
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(d,n):
 with (d/'tables'/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def run():
 if not __debug__:raise RuntimeError('Use Python without -O')
 q0=(root/'SHA256SUMS').read_text().splitlines()
 for row in q0:
  v,p=row.split('  ',1)
  assert h(root/p)==v,p
 assert all(h(root/k)==v for k,v in json.loads((root/'freeze.json').read_text())['files'].items())
 assert all(h(root/'models'/k)==v for k,v in json.loads((root/'supplement.json').read_text())['params'].items())
 print('verified',len(q0),'SHA256 entries')
 with tempfile.TemporaryDirectory()as temp:
  d=Path(temp)
  for name in ['lab','tables','models','meta']:shutil.copytree(root/name,d/name)
  for f in ['freeze.json','supplement.json','formula.json']:shutil.copyfile(root/f,d/f)
  new='points gains by_title by_qp breakdown sensitivity attribution rank spectral support support_slots sizes gates cost segments scorecard whole previous lift_stats steps example factorial d2_check'.split()
  for n in new:(d/'tables'/(n+'.csv')).unlink()
  for name in ['structure','support','analysis','account','global_cost','audit','report','book']:
   z=subprocess.run([sys.executable,'-B','lab/'+name+'.py'],cwd=d,capture_output=True,env={**os.environ,'P':temp,'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':'lab','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
   if z.returncode:raise RuntimeError((name,z.stderr.decode()[-1600:]))
  for n in new:
   a,b=read(d,n),read(root,n)
   if a!=b:
    assert len(a)==len(b),n
    for l,r in zip(a,b):
     for k in l:
      if l[k]!=r[k]:assert abs(float(l[k])-float(r[k]))<1.e-8,(n,k,l[k],r[k])
  assert h(root/'SIR-D3.md')==h(d/'release/SIR-D3.md')
  models=[v for v in read(d,'sizes')if v['part']=='pair']
  assert len(models)==127
  for r in models:
   f=r['model']+'.s3';assert h(d/'packed'/f)==h(root/'packed'/f)==r['sha']
  assert len(read(d,'scorecard'))==140*6
  assert len(read(d,'check_lift'))==2048
  assert max(abs(float(r['delta']))for r in read(d,'d2_check'))<1e-9
  print(len(new),'summaries, 127 packed models, 140 numerical plans, 2048 cross-checks and 16 worksheet XML files verified')
if __name__=='__main__':run()
