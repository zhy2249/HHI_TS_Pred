from twentyone import *
def seal():
 assert sha(pub18/'frozen.json')=='fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3'
 assert sha(pub20/'choices.json')=='ece1d079bec7be6666875fe75501123c8a72932ecb71cb5c85d161fa9bffa605'
 assert len({q['seq']for q in co.values()})==29 and all(len({r['part']for r in v})==1 for v in by(list(co.values()),lambda r:r['seq']).values())
 train={i for i,r in co.items()if r['part']=='train'}
 dev={i for i,r in co.items()if r['part']=='select'}
 assert len(train)==77 and len(dev)==25
 for part,s in [('train',train),('select',dev)]:
  rows=tab21('mom_'+part)
  assert rows==tab21('transfer_'+part)and {q['i']for q in rows}==s
  for k in ('s1','s2','s3'):
   assert [(r['i'],r['digest'])for r in tab21(k+'_'+part)]==[(r['i'],r['digest'])for r in rows]
 p={(v['idx'],v['i']):v for v in tab21('shared_raw')};x=tab21('matched')
 assert len(p)==825 and len(x)==len({(v['idx'],v['i'])for v in x})==750
 assert all(v['i']in dev and all(v[k]==p[v['idx'],v['i']][k]for k in ('hash','payload','cost'))for v in x)
 c=tab21('cards');assert [u['name']for u in c]==['Sum21','Split21','Thin21','Share21']
 assert len(tab21('precheck'))==32
 for u in c:
  assert sha(work21/u['mark'])==u['control']
  h=(lab16 if u['name']=='Sum21'else lab21)/u['header']
  assert sha(h)==u['syntax']
  q={r['i']:r for r in tab21('mix')if r['model']==u['mask']and r['idx']==u['idx']}
  assert set(q)==dev and len(q)==25
  if u['mask']=='0':assert all(r['hash']==p[u['idx'],i]['hash'] for i,r in q.items())
  y=[r for r in tab21('precheck')if r['label']==u['name']]
  assert len(y)==8 and all(q[r['i']]['hash']==r['digest']for r in y)
  m=[r for r in tab21('mix_summary')if r['base']==u['mask']and r['idx']==u['idx']]
  assert len(m)==2 and all(float(r['byte'])>-.01 for r in m)
 files=[pub18/'frozen.json',pub20/'choices.json',t/'cohort.csv',root/'SIR-D6-v3.md',w7/'Edge4.int',work8/'Proj4.dat',work18/'Wave18.bin',work18/'Gate18.bin',work16/'Z4.data',lab16/'Sum384.inl',lab16/'prior16.hpp',lab18/'path18.hpp',lab18/'gate18.hpp',lab18/'run18.hpp',lab18/'driver18.hpp']
 files.extend(work21/k for k in 'signs.data shared.ctrl Reduced21.data ctrl1.data ctrl9.data'.split())
 files.extend(lab21/k for k in 'Contributions21.inl SmallSum21.inl SmallSplit21.inl readout21.cpp bank21.hpp model21.hpp driver21.hpp replay21.cpp charge21.py pre21.py seal21.py package21.py terms21.py bits21.py shared21.py base21.py integer21.py path21.cpp transfer21.cpp tune21.hpp measure21.cpp split21.py law21.py law21.cpp law21.hpp income21.hpp'.split())
 files.extend(tb21/(k+'.csv')for k in 'matched cards mom_train transfer_train shared_plans shared_summary signs mix_summary mix precheck path_fit order'.split())
 data=dict(identity='SIR-D6-21-R1',models=c,primary='Split21',budget='Thin21',selection='19 BVI-DVC training sources and four BVI development sources. Compare two subtotal rules (shared total vs two sums with group intercept) with the full and reduced base tables by a fixed 2 by 2 comparison. The table split, quantization and temporal covariance are derived from BVI training only. No switching by configuration.',validation='After freezing, 35 historical BVI check streams, followed if loss <=0.08 pp per configuration vs Wave18 by the same 44 authorized CTC short streams for all four. Reference Current, 567, Wave18. Time all seven programs on six fixed points. No CTC use in training, checkpoint selection or model selection. No new video encoding.',files={str(x.relative_to(root)):sha(x)for x in files})
 file=pub21/'frozen.json';v=json.dumps(data,indent=2)+'\n'
 if file.exists():assert v==file.read_text()
 else:put(file,v)
 print(sha(file))
if __name__=='__main__':seal()
