from paths import *
import tempfile
def make():
 keys=get('inputs')
 f=root/'work/training'
 for dr in ['csv','metadata','lab']:(f/dr).mkdir(exist_ok=True,parents=True)
 for q in lab.iterdir():
  if q.name in ('fit.cpp','dataset.inc','core3.hpp','E10Probability.h','grow.cpp','project.cpp'):shutil.copyfile(q,f/'lab'/q.name)
 for t in ('inputs','design','growth','choices','final'):shutil.copyfile(tables/(t+'.csv'),f/'csv'/(t+'.csv'))
 for name in ['data.h']+[s.format(g)for g in [2,3]for s in ('files{}_train.txt','trees{}.list','bvi{}.list')]:
  shutil.copyfile(meta/name,f/'metadata'/name)
 shutil.copyfile(lab/'refit.py',f/'refit.py')
 a=[]
 for r in keys:
  k=r['case'];seed=(root/'raw'/k/'training.seed').read_text().strip()
  a.append(dict(case=k,seed=seed,**{'h'+g:sha(root/'wire'/k/('g'+g+'.dat'))for g in '23'}))
 write(tables/'wire.csv',a);shutil.copyfile(tables/'wire.csv',f/'csv/wire.csv')
 with tempfile.TemporaryDirectory(dir=root/'work') as tmp:
  subprocess.run([sys.executable,'-B','refit.py','--raw',root/'raw','--out',Path(tmp)/'res'],check=True,cwd=f)
 log('Raw refit OK')
if __name__=='__main__':make()
