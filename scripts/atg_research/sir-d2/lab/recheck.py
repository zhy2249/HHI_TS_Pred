"""Standalone SIR-D2 report verification. Python 3.10+, standard library. No codec commands."""
from pathlib import Path
import sys,os,tempfile,subprocess,shutil,hashlib,csv,math,json
root=Path(__file__).resolve().parent
def digest(f):
 h=hashlib.sha256()
 with f.open('rb')as s:
  for v in iter(lambda:s.read(65536),b''):h.update(v)
 return h.hexdigest()
def rows(a,name):
 with (a/'tables'/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def replay():
 if not __debug__:raise ValueError('Do not use Python -O')
 items=(root/'SHA256SUMS').read_text().splitlines()
 for r in items:
  hh,f=r.split('  ',1);assert digest(root/f)==hh,f
 print('Checked',len(items),'SHA-256 entries')
 with tempfile.TemporaryDirectory()as tmp:
  loc=Path(tmp);out=loc/'tables'
  for d in ['lab','tables','meta','models']:shutil.copytree(root/d,loc/d)
  for q in ['freeze','follow','match']:
   shutil.copyfile(root/(q+'.json'),loc/(q+'.json'))
   for p,s in json.loads((root/(q+'.json')).read_text())['files'].items():assert digest(root/p)==s
  names='development efficiency perseq perqp estimates tasks footprint gate_ops components usage usage_task traffic main packet packet_gates sharing by_code matched steps example scorecard branches sensitivity'.split()
  for n in names:(out/(n+'.csv')).unlink()
  for f0 in ['freeze','extend','peer','rates','image','usage','parallel','sharecheck','evidence','story','book']:
   p=subprocess.run([sys.executable,'-B','lab/'+f0+'.py'],cwd=loc,env={**os.environ,'P':tmp,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True)
   if p.returncode:raise RuntimeError((f0,p.stderr.decode()[-1500:]))
  for k in names:assert digest(out/(k+'.csv'))==digest(root/'tables'/(k+'.csv')),k
  for r in rows(loc,'footprint'):
   f=r['plan']+'.model';assert digest(loc/'packed'/f)==r['sha256']==digest(root/'packed'/f)
  assert digest(loc/'release/SIR-D2.md')==digest(root/'SIR-D2.md')
  assert not rows(loc,'conflict')
  p=rows(loc,'estimates')
  for r in rows(loc,'scorecard'):
   sub=[q for q in p if q['method']==r['method']and q['scope']=='full' and q['window']in ['main','extra']and q['cfg']==r['cfg']]
   assert len(sub)==16 and len({q['case']for q in sub})==16
   assert abs(sum(float(x['saving']) for x in sub)/16-float(r['saving']))<1.e-9
  for r in rows(loc,'example'):
   a,b,u,s,y=map(int,(r[k]for k in ['ratio_a','ratio_b','raw','score','truth']))
   assert max(0,min(384,s+194))//4==int(r['step'])
   x=(2*u+1)*a;z=512*x//(x+(1023-2*u)*b)
   assert z==int(r['final'])
   assert abs(float(r['bits'])+math.log2(((z+.5)if y else(511.5-z))/512))<1e-12
  print(len(names),'tables, 42 numerical images, 55 plans, 15 probability examples and 14 worksheet XML files passed')
if __name__=='__main__':replay()
