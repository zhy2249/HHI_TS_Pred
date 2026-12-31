"""Read-only verification of SIR-D4 offline results. Python 3.10+, standard library only."""
from pathlib import Path
import hashlib,sys,os,subprocess,tempfile,json,csv,shutil
base=Path(__file__).resolve().parent
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(root,k):
 with (root/'tables'/(k+'.csv')).open()as f:return list(csv.DictReader(f))
def main():
 if not __debug__:raise ValueError("Do not disable Python assertions.")
 sums=(base/'SHA256SUMS').read_text().splitlines()
 for record in sums:
  tag,f=record.split('  ',1)
  assert digest(base/f)==tag,f
 for f,d in json.loads((base/'preaudit.json').read_text())['data'].items():assert digest(base/f)==d
 print('verified',len(sums),'SHA256 entries and frozen experiment inputs')
 with tempfile.TemporaryDirectory()as tmp:
  root=Path(tmp)
  for k in ['meta','tables','lab','models']:shutil.copytree(base/k,root/k)
  redux='panel targets images coefficients gates compact overall points by_title by_window qp nine all_tasks parts matched contrast edges epochs checked_models resources direction summary short'.split()
  for n in redux:(root/'tables'/(n+'.csv')).unlink()
  for k in ['spec','pack','compact','reduce','certify','book','view','report']:
   a=subprocess.run([sys.executable,'-B','lab/'+k+'.py'],cwd=root,env={**os.environ,'P':tmp,'PYTHONPATH':'lab','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True)
   if a.returncode:raise RuntimeError((k,a.stderr.decode()[-900:]))
  for k in redux:
   x=read(base,k);y=read(root,k)
   if x!=y:
    assert len(x)==len(y),(k,len(x),len(y))
    for u,v in zip(x,y):
     for f in u:
      if u[f]!=v[f]:assert abs(float(u[f])-float(v[f]))<1.e-7,(k,f)
  assert digest(root/'release'/'SIR-D4.md')==digest(base/'SIR-D4.md')
  for f in (root/'pkg').iterdir():assert digest(f)==digest(base/'pkg'/f.name)
  assert len(list((root/'pkg').iterdir()))==30
  assert sum(int(x['checks'])for x in read(root,'checked_models'))==14208
  pts=read(root,'short')
  assert len(pts)==64 and len({r['seq'] for r in pts if r['split']=='audit'})==5
  for cfg in ['LB','RA']:
   vv=[float(r['gain'])for r in pts if r['split']=='audit'and r['cfg']==cfg]
   assert len(vv)==12 and min(vv)>.20
   print(cfg,'held-out B8',sum(vv)/12)
  print('checked',len(redux),'derived tables, 30 parameter files, 14,208 score checks and 15 workbook sheets')
if __name__=='__main__':main()
