from seventeen import *
def seal():
 prev=pub16/'frozen.json'
 assert sha(prev)=='753aec25b1a10f01218df98bd2333d74a40d8cf4a025577966c0400bca0ef5f1'
 assert len({x['seq'] for x in co.values()})==29 and all(len({s['part']for s in r})==1 for r in by(list(co.values()),lambda x:x['seq']).values())
 assert len(tab17('precheck'))==24
 for f in (17,19):
  a=tab17('loop_train'+str(f));b=tab17(f'base_train{f}a');assert len(a)==len(b)==77
  for x,y in zip(a,b):assert co[x['i']]['part']=='train' and all(x[k]==y[k]for k in ['i','active','hash'])
  assert sum(int(x['active'])for x in a)==89401447
 cards=tab17('cards');assert [v['name']for v in cards]==['Pair17','Lean17','One17']
 for q in cards:
  nm=q['name'];assert sha(work17/(nm+'.bin'))==q['hash']
  z=[r for r in tab17(q['code']+'_score')if r['arm']==q['arm']]
  assert len(z)==2 and max(float(v['byte'])for v in z)<.025
  assert sum(v['label']==nm for v in tab17('precheck'))==8
  a={v['i']:v for v in tab17('active_'+q['code'])if v['arm']==q['arm']}
  b=[v for v in tab17('verified_select')if v['label']==nm]
  assert len(b)==len(a)==25
  for data in b:
   i=data['i'];assert co[i]['part']=='select'and a[i]['hash']==data['digest']and a[i]['cost']==data['cost']
   assert {v['hash'] for v in tab17('cost') if v['label']==nm and v['i']==i}=={data['digest']}
 for k in ['Z4.data','Sum384.model']:
  assert sha(work16/k)==json.loads(prev.read_text())['files']['path16/work/'+k]
 files=[prev,t/'cohort.csv',root/'SIR-D6-v3.md',w7/'Edge4.int',work8/'Proj4.dat',lab11/'shared11.hpp',lab14/'addr14.hpp',lab12/'insert12.py',lab12/'visible12.hpp',lab12/'positions12.hpp',lab12/'priors12.hpp',lab12/'lag12.hpp',work15/'Arc384.dat',work16/'Z4.data',lab16/'input16.hpp',lab16/'Sum384.inl',lab16/'prior16.hpp',lab16/'sum16.hpp']
 files.extend(lab17/k for k in 'small17.hpp bytes17.hpp driver17.hpp controls17.hpp engine17.hpp flows17.hpp signals17.hpp clock17.hpp mom17.cpp loop17.cpp dataset17.hpp check17.cpp active17.cpp feed17.cpp learn17.py engine17.py enable17.py match17.cpp cost17.cpp replay17.cpp make17.py decoder17.cpp seal17.py charge17streams.py'.split())
 files.extend(tb17/(k+'.csv')for k in 'ablated feedback verified_select cards precheck cost_summary loop_train17 loop_train19 17a16_score 19a16_score 19aL_score spec_17a16 spec_19a16 spec_19aL'.split())
 files.extend(work17/(v['name']+'.bin')for v in cards)
 data=dict(identity='SIR-D6-17-R1',models=cards,primary='Pair17',compact='Lean17',single='One17',selection='One trained clock or a pair of clocks on the same 16 axes, nonnegative effective feedback, real residual after the final prediction, no separate scalar affine estimate, Sum384 base in all three. 19 BVI sources for training, 4 for development. Three compact fixed point variants were within 0.025 pp of the Sum384 integer payload on both configurations.',validation='Use 35 historical BVI verification streams. If all three retain Sum384 within 0.08 pp on either configuration, reuse all 44 permitted CTC short streams and test paired native decode on six time points with Current, 567 and Sum384. No CTC tuning or new video encoding.',files={str(f.relative_to(root)):sha(f)for f in files})
 z=pub17/'frozen.json';s=json.dumps(data,indent=2)+'\n'
 if z.exists():assert z.read_text()==s
 else:put(z,s)
 print(sha(z))
if __name__=='__main__':seal()
