"""Optional archive-dependent numerical replay of observation arrays, not video or bitstream I/O."""
from base import *
os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONPATH='lab',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
def call(*a):
 print(*a,flush=True);subprocess.run([str(x)for x in a],cwd=root,check=True)
def py(n,*args):call(sys.executable,'-B','lab/'+n+'.py',*args)
def build(n,bin0=None):
 opts=['-ffp-contract=off'] if n in ['fullmoment','expanded','final']else []
 call('g++','-std=c++17','-O3','-march=native',*opts,'lab/'+n+'.cpp','-o','work/'+(bin0 or n))
def reconstruct():
 original=[v['sha']for v in get('checked')]
 py('prepare');assert original==[v['sha']for v in get('checked')]
 py('spec')
def fitting():
 for n in ['gather','choose','fullmoment','expanded','condition','self_input','cross_input','pair_choose','self_fit','cross_fit']:build(n)
 call(work/'gather')
 call(work/'fullmoment','0');call(work/'expanded','0')
 py('solve','tau','allmom0.binary');py('multiplex')
 for n in ['condition','cross_input','self_input']:call(work/n)
 for fold in [0,1,2,3,9]:
  call(work/'choose','BW',fold,8,256,4,'wide'+(str(fold)if fold!=9 else ''))
  for tool,name,mode,cap in [('pair_choose','joint','W',8),('self_fit','self','B',8),('cross_fit','cross','W',4)]:
   call(work/tool,mode,fold,cap,256,4,name+str(fold))
 py('lock')
def scoring():
 py('lock')
 for n in ['final','recompute','compact_check']:build(n)
 for tag in ['develop','audit']:call(work/'final',tag)
 for n in ['pack','compact']:py(n)
 call(work/'recompute');call(work/'compact_check')
 for n in ['reduce','certify','book','view','report']:py(n)
if __name__=='__main__':
 if sys.argv[1:] not in [['--score'],['--fit-and-score']]:raise SystemExit('Use a separate extraction with P set, --score or --fit-and-score')
 reconstruct()
 if sys.argv[1]=='--fit-and-score':fitting()
 scoring()
