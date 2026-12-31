from staged import *
import sys
for a in sys.argv[1:]:
 idx=int(a)
 for side in (['DQ8','Current'] if idx%2==0 else ['Current','DQ8']):
    path=runtime/side/key(jobs[idx])
    if (path/'done.json').exists():continue
    core=jsonfile(path/'plan.json')['core']
    run(idx,side,core,355)
