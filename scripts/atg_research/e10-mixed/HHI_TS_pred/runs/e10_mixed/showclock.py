from shared import *
from collections import defaultdict
a=defaultdict(dict)
for p in sorted((R/'clock').glob('*/*.json')):
 v=load(p)
 if v['round']>=0:a[v['case']][v['name'],v['round']]=v['cpu']
for n in range(4):
 if sum(('ref',n)in t for t in a.values())==16 and all((k,n)in t for k in ['prod3','old3','prod1','prod2','old1','old2']for t in a.values()):
    for cfg in ('LB','RA'):
        total=lambda k:sum(t[k,n]for j,t in a.items()if j.startswith(cfg))
        print(n,cfg,*(round(100*total(k)/total('ref'),2)for k in ['old1','prod1','old2','prod2','old3','prod3']))
print('n',sum(len(t)for t in a.values()))
