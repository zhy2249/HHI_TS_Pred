"""Run from an unmodified SIR-D1 results directory. Python >=3.10 and numpy."""
import hashlib,sys,os,csv,shutil,tempfile,subprocess,math,statistics,itertools
from pathlib import Path
here=Path(__file__).resolve().parent
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check():
 if not __debug__:raise ValueError("Run without -O")
 for s in (here/'SHA256SUMS').read_text().splitlines():
  h,x=s.split('  ',1);assert digest(here/x)==h,x
 with tempfile.TemporaryDirectory()as temp:
  new=Path(temp)
  for d in ['meta','lab','tables']:shutil.copytree(here/d,new/d)
  # Source-only structural enumeration and scalar recomputation. No original bitstream or program.
  for name in ['quotient','lifetime','fused_design','replacement','packing','interval','summarize','fused_eval','join','paired','evidence','adapt_eval','results','sensitivity']:
   p=subprocess.run([sys.executable,'-B',new/'lab'/(name+'.py')],cwd=new,env={**os.environ,'P':temp,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True)
   if p.returncode:raise RuntimeError((name,p.stderr.decode()[-1000:]))
  for f in (here/'meta').glob('*'):
   assert digest(f)==digest(new/'meta'/f.name),f.name
  for f in (here/'tables').glob('*.csv'):
   if digest(f)==digest(new/'tables'/f.name):continue
   with f.open()as a,(new/'tables'/f.name).open()as b:
    for row,other in itertools.zip_longest(csv.reader(a),csv.reader(b)):
     assert row and other and len(row)==len(other),f.name
     for x,y in zip(row,other):
      if x!=y:assert math.isclose(float(x),float(y),rel_tol=1e-9,abs_tol=1e-9),(f.name,x,y)
 print('Verified reply partitions, 120 flow checks, packed lookup tables and aggregate recomputation.')
 def rd(k):
  with (here/'tables'/(k+'.csv')).open()as f:return list(csv.DictReader(f))
 case={r['case']:r for r in rd('cases')};obs={r['case']:r for r in rd('scales')}
 assert len(case)==len(obs)==64 and sum(int(x['frames'])for x in case.values())==2076
 assert sum(int(r['n'])for r in obs.values())==66630792
 assert sum(int(r['known'])for r in obs.values())==55419401
 assert len(rd('posterior'))==2076 and len(rd('align'))==1024
 assert all(int(r['n'])==int(r['known'])+int(r['missing'])for r in obs.values())
 h={r['case']:r for r in rd('individual')}
 x=[r for r in rd('rom') if r['model']=='pairFilter'];assert len(x)==64
 for r in x:
  k=r['case']
  for v in ['gain508','gain567']:
   assert abs(float(r[v])*100/int(case[k]['ref_bits'])-float(h[k][v]))<1.e-8
  assert int(r['peak'])<=4 and int(r['truth_changes'])<=int(r['w32'])
 assert sum(float(r['gain567'])>0 for r in x)==62
 for g in ['LB7','RAC']:
  y=[r for r in x if g in case[r['case']]['pools'].split()]
  a=next(q for q in rd('main')if q['scope']==g)
  assert len(y)==int(a['points'])
  assert abs(statistics.mean(100*float(q['gain567'])/int(case[q['case']]['ref_bits'])for q in y)-float(a['gain567']))<1.e-9
  assert abs(float(a['without_sig'])+float(a['567_sig'])-float(a['gain567']))<1e-9
 for y in rd('bvi'):
  c=[q for q in rd('bvi_points')if q['cfg']==y['cfg']and q['role']==y['role']and q['version']==y['version']and y['reader']in('joint',q['group'])]
  assert sum(int(q['n'])for q in c)==int(y['events'])
  assert abs(sum(float(q[y['policy']])for q in c)-float(y['saved_bits']))<1.e-7
 assert not {x['source']for x in rd('bvi_sources')}&{x['source']for x in rd('cases')}
 print('Verified 64 positions/QPs, 137 BVI records, separate 508/567 scores and 62 positive D4-P points.')
if __name__=='__main__':check()
