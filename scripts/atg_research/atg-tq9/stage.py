from pathlib import Path as P
import shutil
rt=P(__file__).resolve().parent
dst=rt/'pack'/'TQ9'
for nm in ('data','tables','lab'):(dst/nm).mkdir(parents=True,exist_ok=True)
for x in (rt/'data').iterdir():
 if x.suffix=='.npy'and x.name[0]!='v':continue
 shutil.copy(x,dst/'data'/x.name)
for x in (rt/'lab').iterdir():
 if x.name in ('r2.py','r3.py','r4.py','cut.py','revise.py')or x.suffix not in ('.lean','.py','.cpp','.sh'):continue
 shutil.copy(x,dst/'lab'/x.name)
for x in (rt/'tables').glob('*.csv'):shutil.copy(x,dst/'tables'/x.name)
for x in ('protocol.md','lock.md','robust.md','replicate.sh','proofs.log'):shutil.copy(rt/x,dst/x)
