from eleven import *
models={'Pulse8':('S00_8',0xd68b,'V8',0),'Pulse4':('B10_8',0xd65b,'V2',1)}
def inspect_part(part):
 source={v['i']:v for v in tab10('verified_'+part)if v['label']=='Scale8'}
 check={(v['i'],v['code']):v for v in tab11('quick')if v['shift']=='2'}
 rows=tab11('verified_'+part)
 assert len(rows)==len({(v['i'],v['label']) for v in rows})==2*len(source)
 for v in rows:
  i=v['i'];label=v['label'];q=source[i];assert co[i]['part']==part
  assert all(q[k]==v[k]for k in ('n','frames','active','paths'))
  assert int(v['maximum'])<=16*32768*96 and int(v['peak'])<=4096 and int(v['active'])>=4*int(v['batches'])
  if label=='Pulse8':assert v['inner']==q['digest']
  if part=='select':
   trial=check[i,models[label][0]]
   assert all(trial[k]==v[k] for k in ('digest','inner','cost','engine','object'))
 print(part,len(source),sum(int(r['n'])for r in source.values()))
def freeze():
 prev=pub10/'frozen.json';assert sha(prev)=='caaaec6c6bcfbe848875dbc9d89af3d7d91271776716a20d6aa541aa3446f013'
 for k,v in json.loads(prev.read_text())['files'].items():assert sha(root/k)==v,k
 assert len({r['seq']for r in co.values()})==29 and all(len({z['part']for z in rows})==1 for rows in by(list(co.values()),lambda v:v['seq']).values())
 for part in ['train','select']:
  inspect_part(part)
  assert {r['i'] for r in tab11('packets_'+part)}=={i for i,r in co.items()if r['part']==part}
 for label,(key,mark,old,off)in models.items():
  scores=[v for v in tab11('quick_score')if v['code']==key and v['shift']=='2']
  assert len(scores)==2 and all(float(q['min_clip'])>0 for q in scores) and {q['cfg']for q in scores}=={'LB','RA'}
  assert sha(work11/(key+'.dat'))==next(t['sha']for t in tab11('precision')if t['tag']==key)
 p=[prev,root/'SIR-D6-v3.md',t/'cohort.csv',work8/'Proj4.dat',w7/'Edge4.int',work10/'V8.dat',work10/'V2.dat',lab9/'sparse9.hpp',lab10/'flat10.hpp']
 p.extend(work11/k for k in ('S00_8.dat','B10_8.dat','S00.dat','B10.dat'))
 p.extend(lab11/k for k in 'mix11.hpp basis11.hpp cross11.cpp low11.cpp select11.py low11.py pack11.py shared11.hpp fused_core.hpp quick11.cpp pulse11.hpp match11.cpp replay11.cpp decoder11.cpp make11.py charge11.py seal11.py'.split())
 p.extend(tb11/(k+'.csv') for k in 'quick quick_score verified_train verified_select packets_train packets_select select0_fit low1_fit precision trial_score fused_score'.split())
 record=dict(version='SIR-D6-11-R1',models=models,primary='Pulse8',secondary='Pulse4',rule='16 shared coordinates, paired dot or conditional activation selected per task and lane, 64/4096 decay. Update after 4 events, eight-bit gain mantissas. Pulse8 keeps the Scale8 reference. Pulse4 uses the Scale4 core and removes the old affine calibration. Prediction-only adaptation with separate base error.',choice='19 BVI sources fit, 4 for development, keep one common model across LB and RA for each profile. Select shared read/write masks and a 4-event interval as a compromise compared to 2 or 8. Require positive means on each development source for each configuration. No CTC selection.',evaluation='35 historical BVI after freeze. If both profiles reduce actual BVI file rate for LB and RA on average, verify direct BD by frozen replay and native decode for 44 authorized old short CTC streams. Time 6 points in a balanced 5-way rotation after warmup: Current, 567, Scale8, Pulse4, Pulse8.',files={str(x.relative_to(root)):sha(x)for x in p})
 f=pub11/'frozen.json';s=json.dumps(record,indent=2)+'\n'
 if f.exists():assert f.read_text()==s
 else:put(f,s)
 print(sha(f))
if __name__=='__main__':freeze()if len(sys.argv)==1 else inspect_part(sys.argv[1])

