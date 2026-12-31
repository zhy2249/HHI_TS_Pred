from engine import *
q=rd(meta/'inputs.json')
assert not (meta/'freeze.json').exists()
assert len(list((root/'models').glob('*.txt')))==300 and rd(lab/'fit.time')['status']==0
assert len(rows(tables/'reservoir.csv'))==640
for r in q.values():
 for s in q.values():
  if r['role']==s['role'] or r['seq']!=s['seq']:continue
  assert max(int(r['start']),int(s['start']))>=min(int(r['start'])+int(r['frames']),int(s['start'])+int(s['frames']))
generate()
digest={f:sha(root/f)for f in ('plan.md','tables/cases.csv','tables/banks.csv','metadata/train.lst','lab/features.h','lab/fit.cpp','lab/snapshot.h','lab/data.h','lab/family.h','lab/odds.h','lab/trace.h','lab/patch.py','lab/engine.py','bin/fit','bin/TraceReader')}
put(meta/'freeze.json',dict(protocol='ST2-r1',stamp=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),model=sha(cm/'ST2Model.inl'),digest=digest,profiles=315,seed=43181,fit=32,dev=7,test=16))
print('frozen',sha(meta/'freeze.json'))
