from ten import *
models={'Scale4':('V2',0xd65a),'Scale8':('V8',0xd68a)}
def match(part):
 ref={(v['i'],v['label']):v for v in tab9('verified_'+part)}
 packed={(v['i'],v['model']):v for v in tab10('packed')}
 a=tab10('verified_'+part)
 assert len(a)==len(ref)==len({(x['i'],x['label'])for x in a})==2*len([v for v in co.values()if v['part']==part])
 for x in a:
  i=x['i'];l=x['label'];k=ref[i,l.replace('Scale','Flow')]
  assert co[i]['part']==part and all(k[f]==x[f]for f in ('frames','n','active','paths','access','object'))
  if part=='select':assert x['cost']==packed[i,models[l][0]]['cost']and x['digest']==packed[i,models[l][0]]['hash']
 print(part,len(a)//2,sum(int(x['n'])for x in a)//2)
def seal():
 prev=pub9/'frozen.json';assert sha(prev)=='28c5bbf9fb3c988da3c925b2afbca4ca8740276ebba872a9e8d4cad9c7ef48f5'
 for f,h in json.loads(prev.read_text())['files'].items():assert sha(root/f)==h,f
 assert len(set(x['seq']for x in co.values()))==29 and all(len({v['part']for v in a})==1 for a in by(list(co.values()),lambda v:v['seq']).values())
 for part in ('train','select'):
  match(part)
  assert all(co[r['i']]['part']==part for r in tab10('snap_'+part))
  assert all(all(v[k]==x for k,x in row.items())for row,v in zip(tab10('base_'+part),tab9('verified_'+part),strict=True))
 counts=tab10('Btrain16_0_0')
 assert counts[:6*77]==tab9('Dtrain16')
 assert len(counts)==77*13 and all(co[x['id']]['part']=='train'for x in counts)
 for c in ['LB','RA']:
  best=lambda k:max([r for r in tab10('int_grade'+k)if r['cfg']==c],key=lambda r:float(r['bits']))['model']
  assert best('fr')=='C16_0_13'and best('pack')=='V8'
  small=[r for r in tab10('int_gradepack')if r['cfg']==c and r['model']!='V8']
  assert max(small,key=lambda r:float(r['bits']))['model']=='V2'
  assert all(int(r['positive'])==4 for r in small)
 v=[prev,root/'SIR-D6-v3.md',t/'cohort.csv',work8/'Proj4.dat',w7/'Edge4.int',work9/'F80.dat',work9/'F40.dat',lab9/'sparse9.hpp',lab9/'flat9.hpp',lab9/'view9.hpp',lab9/'dual_int.hpp',lab9/'dual9.hpp',lab9/'fitdual.cpp',work10/'fresh/C16_0_13.bin',work10/'fresh/C16_0_13.int']
 v.extend(work10/f for f in 'V0.dat V1.dat V2.dat V8.dat'.split())
 v.extend(lab10/f for f in 'fresh10.cpp prior10.hpp cast10f.cpp metric10.cpp basis10.py layout10.cpp integer10p.hpp flat10.hpp match10.cpp replay10.cpp decoder10.cpp build10.py bounds10.py freeze10.py'.split())
 v.extend(tb10/(f+'.csv')for f in 'verified_train verified_select Btrain16_0_0 bounds int_gradefr int_gradepack metric_loss packed snap_train snap_select'.split())
 data=dict(identity='SIR-D6-10-R1',models=models,candidate='Scale8',small='Scale4',rule='Same Flow score, gate and chronology. Train from scratch with decay aligned to update size. 13 epochs, relative penalty 1. Write quantized with future observability. Scale4 uses local propagated sensitivity for all event vector quantizers.',choice='19 BVI fit, 4 select. No held-out or CTC model selection. Fixed after checking both configurations on select.',protocol='35 BVI historical streams then 44 previously approved short CTC windows, fixed decisions only. Compare both if each improves both configurations on BVI historical full-file replay. Verify MD5 and timing on six fixed points Current, 567, Flow8, Scale4 and Scale8, warmup plus five balanced orders.',files={str(x.relative_to(root)):sha(x)for x in v})
 z=pub10/'frozen.json'
 if z.exists():assert json.loads(z.read_text())==json.loads(json.dumps(data))
 else:put(z,json.dumps(data,indent=2)+'\n')
 print(sha(z))
if __name__=='__main__':seal()if len(sys.argv)==1 else match(sys.argv[1])

