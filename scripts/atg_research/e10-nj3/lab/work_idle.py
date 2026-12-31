from core import *
# Use cores whose scheduled block has ended for the short packaging steps.
trials=[q for q in rows(tables/'schedule.csv') if q['block']=='child']
def done(q):return (root/'clock'/q['case']/(q['trial']+'.ok')).is_file()
while not (tables/'cpu_child.csv').exists():
 free=[k for k in [0,2,4,6,8,10] if all(done(q)for q in trials if q['core']==str(k))]
 if free and sum(not done(q)for q in trials)>40:
  core=free[0];log('idle',core)
  for cmd in [['python3','lab/resources.py'],['python3','lab/packages.py','codec']]:
   subprocess.run(['taskset','-c',str(core),*cmd],check=True)
  break
 time.sleep(8)
