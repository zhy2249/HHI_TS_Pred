"""Optional source-stage reconstruction, only using stored labels. Use a separate extraction for this."""
from base import *
from freeze import one,two
from extend import extra
from peer import extra as peers
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
def call(*args):
 subprocess.run(list(map(str,args)),cwd=root,check=True)
def cx(input,output=None,execute=True,args=()):
 f=work/(output or input)
 call('g++','-O3','-std=c++17',lab/(input+'.cpp'),'-o',f)
 if execute:call(f,*args)
def py(task,*args):call(sys.executable,'-B',lab/(task+'.py'),*args)
def load():
 py('inputs');py('layout');py('teacher');cx('matrix');py('protocol');cx('observe_cost')
def train():
 for name,args in [('hybrid',['H13','H25','H40']),('fewer',['R6','R12','R21']),('linear',['F0','F9']),('characters',['X2','X4','X8','X14','Y11','Y22','Y34'])]:
  cx(name,args=args)
 cx('hy_atlas',args=[nm[1:]for nm in two if nm.startswith(('uH','uR'))])
 py('flat','F0','F9','H13','H25','R6','R12')
 py('xbuild',*[nm[1:] for nm in extra]);py('compare')
 for nm in ['freeze','follow','match']:
  for f,s in pointer(root/(nm+'.json'))['files'].items():
   if f.split('/')[1].startswith(('uH','uR','r','c','k')):assert sha(root/f)==s,f
 print('Fitted H/R, character, affine and matched control weights match the archived files.')
def score():
 cx('eval','score',False);cx('eval2','score2',False)
 for name,method,roster in [('valid0','score',one),('valid2','score2',two),('valid8','score2',extra),('valid9','score2',peers)]:
  call(work/method,'v',name,*roster)
 cx('references',args=['uH25_28','uH25_17','uH13_17','uH40_28'])
 for task in ['rates','image','usage','parallel','sharecheck','evidence','book']:py(task)
if __name__=='__main__':
 if sys.argv[1:]==['--refit']:train()
 elif sys.argv[1:]==['--archived']:
  orig={f:sha(t/(f+'.csv'))for f in ['aligned','valid0','valid2','valid8','valid9','inputs','cases','reference_traffic','collisions']}
  load();train();score()
  for f,v in orig.items():assert sha(t/(f+'.csv'))==v,f
 else:raise SystemExit('Use --archived inside a separate extraction with P set. No encoder/decoder needed.')

