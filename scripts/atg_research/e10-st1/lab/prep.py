from core import *
def verify():
 assert sha(p/'e10-mixed/source.zip')=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 for x in ('Encoder','Decoder'):
  assert sha(root/'bin/Current'/(x+'App'))==rd(d/'results/atg_e10_20261217/A0/identity.json')['reference'][x+'App']
 sys.path.insert(0,str(old))
 import dev as base
 pts=[t for t in rows(d/'results/atg_e10_mixed/partition.csv')if t['role']!='incomplete_excluded']
 assert len(pts)==55
 original={};index=[]
 for q in pts:
  key=q['case'];t=base.cases[key];stream,md5=base.checks(t)
  assert t['digest']==q['sha256'] and t['role']==q['role'] and (t['start'],t['n'],t['q'],t['ip'])==tuple(int(q[k]) for k in ('start','frames','qp','ip'))
  original[key]=dict(**q,md5=md5,file=str(t['file']),log=str(t['log']))
  index.append({k:v for k,v in q.items()if not k.startswith('trace')})
 put(meta/'inputs.json',original);write(tables/'cases.csv',index)
 for nm in ['table_bits.csv']:
  shutil.copy(d/'atg_e10_mixed/ablation'/nm,meta/nm)
 for nm in ['tools.csv','allowed.csv','schedule.csv']:shutil.copy(boundary/nm,meta/nm)
 shutil.copy(d/'results/atg_e10_mixed/catalog.csv',meta/'catalog.csv')
 log('anchors checked',cc.Counter(x['role']for x in pts),sum(len(t['md5'])for t in original.values()))
if __name__=='__main__':verify()
