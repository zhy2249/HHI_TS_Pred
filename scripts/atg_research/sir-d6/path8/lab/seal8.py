from eight import *
from compress8 import methods,compress
def validate(part):
 x=tab8('match_'+part)
 assert len(x)==len({(r['i'],r['label'])for r in x})==2*len([v for v in co.values()if v['part']==part])
 v={(u['i'],int(u['id'])):u for u in tab8('fit8')}
 for r in x:
  i=r['i'];q=co[i];assert q['part']==part and q['frames']==r['frames']and int(r['n'])==int(q['ep'])+int(q['regular'])
  assert int(r['length'])<=8 and int(r['peak'])<=32767
  if part=='select':
   u=v[i,methods[r['label']][0]]
   assert u['digest']==r['digest']and u['paths']==r['paths']and u['states']==r['updates']
   assert abs(float(u['delta'])+float(r['cost'])-float(next(b['original']for b in tab8('blank_select')if b['i']==i)))<.001
 print(part,len(x)//2,sum(int(z['n'])for z in x)//2)
def seal():
 prev=r7/'frozen.json';assert sha(prev)=='15f2120c2a1ae22d407482e7db7ae6a81389e5ee7027a1b88eb88f83f90b2c24'
 for k,h in json.loads(prev.read_text())['files'].items():assert sha(root/k)==h
 assert sha(root/'SIR-D6-v2.md')=='142da8490becd300cba69fb5e3b2a6686df6980a366fea0ed41f5456a483b293'
 assert all(len({b['part']for b in r})==1 for r in by(co.values(),lambda v:v['seq']).values())
 for part in ['train','select']:validate(part)
 compress()
 for row in tab8('fit_summary'):
  if row['id']in ['7','17']:assert row['n']==row['win']
 files=[root/'SIR-D6-v2.md',prev,t/'cohort.csv',wk/'Fold16.bin',w7/'Edge4.int',work8/'Proj1.dat',work8/'Proj4.dat',work8/'directions.bin',work8/'seed8.bin']
 files.extend(lab8/f for f in 'bare8.hpp engine8.hpp route8.hpp compact8.hpp dynamics.hpp direction8.hpp pairs8.hpp fit8.hpp blank8.cpp pairs8.cpp lag8.cpp ortho8.cpp joint8.cpp routefit8.py allocate8.py max8.py factor8.py subspace8.py compress8.py seal8.py match8.cpp'.split())
 files.extend(tb8/(q+'.csv')for q in 'fit_summary projections spaces pair_ranks supports match_select match_train'.split())
 fp=pub8/'frozen.json'
 z=dict(id='SIR-D6-08-R1',primary='Proj4',compact='Proj1',methods=methods,design='replace the 128 fixed path counters by sparse weighted conditional projections, keep Edge4, no change to Current window adaptation or 567 addresses',datasets='BVI 19 clips fitting, 4 selection, 6 historical clips after freeze. No CTC tuning.',selection='Proj4 highest nominal gain of 18 at both configs. Proj1 uses four reads and 1 KiB counters, all 25 points positive. No substitution after freeze.',protocol='35 historical BVI integer replays. For positive arithmetic savings in each config use only the 44 old CTC windows and six timing points. Current 567 Edge4 Proj1 Proj4, one warm-up and five balanced orders.',files={str(f.relative_to(root)):sha(f)for f in files})
 text=json.dumps(z,indent=2)+'\n'
 if fp.exists():assert text==fp.read_text()
 else:put(fp,text)
 print('sealed',sha(fp))
if __name__=='__main__':seal()if len(sys.argv)==1 else validate(sys.argv[1])
