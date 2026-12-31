from twelve import *
import link12,pilot12,compile12,numpy as np
def preserve():
 mat=link12.total()
 with (work12/'lag_moments.npy').open('wb')as f:np.save(f,mat);f.flush();os.fsync(f.fileno())
 print(sha(work12/'lag_moments.npy'))
def restore():
 mark=json.loads((pub12/'frozen.json').read_text())['files']
 mat=np.load(work12/'lag_moments.npy');assert mat.shape==(4,60*61+1)and mat[:,-1].sum()==11371089
 link12.prepare(mat);pilot12.prepare();compile12.compile_priors()
 for p in (work12/'link.w',work12/'lag12.dat',lab12/'priors12.hpp'):
  assert sha(p)==mark[str(p.relative_to(root))],p
  print('verified',p.name,sha(p))
if __name__=='__main__':
 if 'prepare'in sys.argv:preserve()
 restore()

