from eighteen import *
def seal():
 assert sha(pub17/'frozen.json')=='2b41b90fbd86f18d6aabe644fd3538fefe8a6be3217d3780d32d59b1ab505e14'
 train={i for i,x in co.items()if x['part']=='train'}
 dev={i for i,x in co.items()if x['part']=='select'}
 test={i for i,x in co.items()if x['part']=='check'}
 assert len(train)==77 and len(dev)==25 and len(test)==35
 assert len({x['seq']for x in co.values()})==29 and all(len({r['part']for r in v})==1 for v in by(list(co.values()),lambda x:x['seq']).values())
 main=tab18('cards');assert [r['name']for r in main]==['Wave18','Byte18','Swift18']
 seq={}
 for k in ['v','i','b']:
  a=tab18(k+'_train')
  assert {r['i']for r in a}==train and len(a)==77 and sum(int(r['active'])for r in a)==89401447
  for r in a:assert seq.setdefault(r['i'],r['teacher'])==r['teacher']
 for k in ['v','i']:
  for h in ['',1,2,3,4]:
   a=tab18(k+str(h)+'_tangent')
   assert {r['i']for r in a}==train and len(a)==77 and sum(int(r['active'])for r in a)==89401447
 assert len(tab18('precheck'))==24 and len(tab18('verified_select'))==75
 for row in main:
  label=row['name'];var=row['variant']
  assert sha(work18/(label+'.bin'))==row['hash']
  z={v['i']:v for v in tab18('paths')if v['variant']==var}
  h=[v for v in tab18('paths_avg')if v['key']=='g'+var]
  assert len(h)==2 and all(float(v['byte'])<.04 for v in h)
  b=[v for v in tab18('verified_select')if v['label']==label]
  assert len(b)==len(z)==25 and set(z)==dev
  assert all(v['digest']==z[v['i']]['hash']and abs(float(v['cost'])-float(z[v['i']]['cost']))<1.e-5 for v in b)
  assert sum(q['label']==label and q['i']in dev for q in tab18('precheck'))==8
  idx='g1'if row['code']=='v'else'g6'
  expected={v['i']:v for v in tab18('iterated')if v['key']==row['recipe']}
  actual=[v for v in tab18('paths') if v['key']==idx]
  assert len(actual)==len(expected)==25 and all(all(q[y]==expected[q['i']][y]for y in ('hash','payload'))for q in actual)
 files=[pub17/'frozen.json',t/'cohort.csv',root/'SIR-D6-v3.md',w7/'Edge4.int',work8/'Proj4.dat',lab11/'shared11.hpp',lab14/'addr14.hpp',lab12/'visible12.hpp',lab12/'positions12.hpp',lab12/'lag12.hpp',work15/'Arc384.dat',work16/'Z4.data',lab16/'input16.hpp',lab16/'Sum384.inl',lab16/'prior16.hpp',lab17/'driver17.hpp',lab17/'small17.hpp',lab17/'bytes17.hpp']
 files.extend(lab18/n for n in 'bank18.hpp path18.hpp run18.hpp gate18.hpp driver18.hpp make18.py decoder18.cpp replay18.cpp match18.cpp pre18.py charge18streams.py compact18.py trajectory18.py tangent18.cpp collect18.cpp joint18.hpp improve18.py basis18.py factor18.py actions18.py orientation18.py seal18.py'.split())
 files.extend(tb18/(k+'.csv')for k in 'cards paths paths_avg verified_select precheck v_iterate i_iterate iterated iterated_avg absorption_avg'.split())
 files.extend(work18/(label+'.bin')for label in ['Wave18','Byte18','Swift18','Gate18'])
 z=dict(identity='SIR-D6-18-R1',models=main,primary='Wave18',byte_table='Byte18',no_center='Swift18',selection='BVI-DVC 19 training and 4 development sources. Fold the static calibration into read direction and eight controls. Learn compact affine writes and refit inputs with future output sensitivity. Three flags meet development LB and RA payload difference < 0.04 pp vs Pair17 with fewer stored bytes and a single path sum. All variants retained before checking.',validation='Verify 35 historical BVI check streams. If loss <= 0.08 pp vs Pair17 in each configuration for every variant, report all three on 44 permitted CTC short streams against Current, 567, A4, Sum512, Pair17. Time Current, 567, Pair17 and all variants on the same six points. No CTC model selection or new video encoding.',files={str(v.relative_to(root)):sha(v)for v in files})
 out=pub18/'frozen.json';payload=json.dumps(z,indent=2)+'\n'
 if out.exists():assert out.read_text()==payload
 else:put(out,payload)
 print(sha(out))
if __name__=='__main__':seal()
