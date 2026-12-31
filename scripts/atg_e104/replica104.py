"""Predeclared K2 replication. No selection within the 28 original points."""
from core104 import *
from timing104 import run,loadcheck
import fcntl
def repeat():
    bench=R/'timing/replica'
    bench.mkdir(exist_ok=True)
    terms=dict(methods=['Current','K2','K2_0'],points=28,cycles=2,core=4,anchor=sha(R/'timing/main/clock.csv'),
               selection='all main points, only near-threshold K2 and its own fallback, original main results unchanged')
    if (bench/'design.json').is_file():assert json.loads((bench/'design.json').read_text())==terms
    write(bench/'design.json',json.dumps(terms,indent=1));sync()
    wait(['timing/pressure/totals.csv','fromzip/reencode.json'])
    while loadcheck()or float(P('/proc/loadavg').read_text().split()[0])>1.65:time.sleep(5)
    if not (bench/'totals.csv').exists():run('replica',2,terms['methods'])
    grid=rows(bench/'clock.csv');assert len(grid)==168
    base=rows(R/'timing/main/clock.csv')
    keys={x['case']for x in base};assert len(keys)==28
    d1={};d2={};rec=[]
    for x in grid:
        t=x['method'];k=x['case'];j=int(x['cycle'])
        assert t in terms['methods'] and k in keys and x['md5']==x['frames']=='32'and x['core']=='4'
        ref=next(y for y in base if y['method']==('Current'if t.endswith('_0')else t)and y['case']==k)
        assert x['input']==ref['input']
        if t=='K2_0':assert x['decoder']==sha(checkapp('K2'))
        else:assert x['decoder']==ref['decoder']
        d1[k,t,j]=float(x['cpu'])
    assert len(d1)==168
    for x in base:d2[x['case'],x['method'],int(x['cycle'])]=float(x['cpu'])
    for k in sorted(keys):
        z=[[t['method']for t in grid if t['case']==k and int(t['cycle'])==j]for j in range(2)]
        assert z[0]==z[1][::-1]
        sums=lambda s,t:s[k,t,0]+s[k,t,1]
        a=sums(d1,'Current');b=sums(d1,'K2');c=sums(d1,'K2_0')
        rec.append(dict(case=k,current=a,k2=b,fallback=c,ratio=100*b/a,combined_k2=b+sums(d2,'K2'),combined_current=a+sums(d2,'Current')))
    for f in ['clock.csv','totals.csv','design.json']:add(fin,'replica_'+f,bench/f)
    dump(fin/'replica_points.csv',rec)
    total=lambda key:sum(x[key]for x in rec)
    write(fin/'replica.json',json.dumps(dict(ratio=100*total('k2')/total('current'),combined=100*total('combined_k2')/total('combined_current'),fallback=100*total('fallback')/total('current'),maximum=max(x['ratio']for x in rec),points=28),indent=1))
    seal(fin,dict(baseline=sha(R/'identity.json'),registry=sha(top/'registry.csv')));sync()
if __name__=='__main__':
    with (R/'replica.lock').open('a')as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        repeat()

