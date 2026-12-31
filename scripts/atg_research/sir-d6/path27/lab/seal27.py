from twentyseven import *
import pack27
def lock():
 assert sha(pub26/'frozen.json')=='7b289fb8a35ed9e7b38117ce3bdf29a9932f5bc8a4527b45d9c5287af016ab95'
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 for part,n,clips in [('train',77,19),('select',25,4),('check',35,6)]:
  ids={k for k,u in co.items()if u['part']==part}
  assert len(ids)==n and len({co[i]['seq']for i in ids})==clips
  if part=='check':continue
  baseline={v['i']:v for v in tab26(part+'_sample')}
  for src in [part+'_mark','metric_'+part]+(['adjoint','system16','system32']if part=='train'else []):
   x={z['i']:z for z in tab27(src)}
   assert set(x)==set(baseline)==ids
   for i,u in x.items():assert u['digest']==baseline[i]['digest']
 dev={i for i in co if co[i]['part']=='select'}
 pack27.create(False)
 cards=tab27('cards');assert [c['name']for c in cards]==['Twin27','Cell27','Joint27','Pair27']
 files=[root/'SIR-D6-v3.md',pub26/'frozen.json',pub24/'readers.json',t/'cohort.csv',lab21/'Contributions21.inl',work21/'signs.data',work16/'Z4.data',w7/'Edge4.int',work8/'Proj4.dat',work24/'Joint24.bin',work24/'Joint24.bin.pulse',work26/'Wide26.bin',work26/'Wide26.bin.pulse',work26/'palette.i16',work26/'prices.f64',lab24/'joined24.hpp',lab24/'bank24.hpp',lab26/'joined26.hpp',lab26/'bank26.hpp',root/'path2/work/StageBin.cpp']
 files.extend(work27/k for k in 'train.moment select.moment true.f64 coupled16.f64 coupled32.f64 reduced.i16 pair.i16'.split())
 files.extend(lab27/f for f in 'ref27.hpp step27.hpp metric27.cpp adjoint27.cpp system27.cpp actor27.py correct27.py frame27.py refine27.py trust27.py tune27.py system27.py joint27.py pair27.cpp pair27.hpp pair27.py pack27.py core27.py emit27.py joined27.hpp bank27.hpp readout27.cpp replay27.cpp make27.py bvi27.py audit27.py trial27.cpp trial27.py'.split())
 files.extend(tb27/(k+'.csv')for k in 'packed cards pre audit pair pair_summary compose trust_summary system16 system32 adjoint metric_train metric_select train_mark select_mark reduced_summary reduced_plan'.split())
 pre=tab27('pre')
 assert len(pre)==32 and sum(int(q['frames'])for q in pre)==784
 for z in cards:
  header=work27/z['model'];f=header.with_suffix('.bin.pulse')
  assert z['digest']==sha(header)and z['feedback']==sha(f)and int(z['fixed'])==44692-12960+int(z['cells'])
  files.extend([header,f])
  vals={r['i']:r for r in tab27('packed')if r['label']==z['name']}
  actual=[r for r in tab27('audit')if r['label']==z['name']]
  assert {r['i']for r in actual}==set(vals)==dev and len(actual)==25
  early=[v for v in pre if v['label']==z['name']]
  assert len(early)==8 and all(all(vals[r['i']][k]==r[k]for k in ('digest','payload'))for r in early+actual)
  assert all(sha(work27/z['name']/('Read'+z['name']))==v['app']for v in early)
 record=dict(identity='SIR-D6-27-R1',models=cards,primary='Joint27',low='Cell27',other=['Pair27','Twin27'],schedule='BVI-DVC 19 sources/77 flows fit; 4/25 develop, incl. 8 native checks. Joint27, Pair27, Twin27 and Cell27 are the fixed 32/16 by 4/3 matrix on the Wide26 input, joint paired updates and two-window addresses. No CTC selection. Verify BVI 6/35 then all 44 fixed windows, six-point native timing with Current, 567 and Wide26.',files={str(u.relative_to(root)):sha(u) for u in files})
 path=pub27/'frozen.json';text=json.dumps(record,indent=2)+'\n'
 if path.exists():assert text==path.read_text()
 else:put(path,text)
 return sha(path)
if __name__=='__main__':print(lock())
