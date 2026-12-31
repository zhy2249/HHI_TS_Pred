"""Reconstruction from archived regular-event arrays in a new extraction."""
from freeze import *
os.environ.update(PYTHONPATH='lab',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
def call(*a):
 print(*a,flush=True);subprocess.run([str(s)for s in a],check=True,cwd=root)
def cx(n):call('g++','-std=c++17','-O3','lab/'+n+'.cpp','-o','work/'+n)
def py(n,*v):call(sys.executable,'-B','lab/'+n+'.py',*v)
def refit():
 for n in ['values','fibers','affine','grids','joint','support','bitcheck','rcheck']:cx(n)
 for n in ['S','M']:py('routes',n)
 for t0,k in [('fibers','search'),('fibers','trade'),('affine','recover')]:
  call(work/t0,meta/k,*core)
 assert sha(t/'spaces.csv')==sha(work/'checkspace.csv')
 for n in ['encode_model','trade','recover']:py(n)
 call('work/grids','register',*(meta/'grid').read_text().split())
 for n in ['states','pivot','freeze','rt','follow','formula']:py(n)
 call(work/'support');call(work/'bitcheck','tI_F8','P1_6','F1_6','F2_6','J2_6','V3_6','C4_18','C5_18')
 for n in ['analysis','structure','support','account','global_cost','audit','book']:py(n)
if __name__=='__main__':
 if sys.argv[1:] not in [['--archived'],['--aligned']]:raise SystemExit('Use --archived only with the original event archive, in a separate extraction.')
 if sys.argv[1:]==['--archived']:py('prepare')
 for item in get('aligned'):
  assert sha(work/item['file'])==item['sha']
 refit()
