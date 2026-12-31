from nine import *
modes={'Flow4':('F40',0xD659),'Flow8':('F80',0xD689)}
def check(part):
 a=tab9('verified_'+part);old={x['i']:x for x in tab8('match_'+part)if x['label']=='Proj4'}
 assert len(a)==len({(x['i'],x['label'])for x in a})==2*len(old)
 ref={(q['i'],q['model']):q for q in tab9('packed_test')}
 for q in a:
  i=q['i'];label=q['label'];assert co[i]['part']==part
  assert all(q[k]==old[i][k]for k in ('frames','n','active','paths','access')if k in old[i])
  assert int(q['access'])==int(old[i]['updates'])and int(q['peak'])<=128
  if part=='select':
   x=ref[i,modes[label][0]+'P4'];assert x['hash']==q['digest'] and x['cost']==q['cost']
 print(part,len(a)//2,sum(int(r['n'])for r in a)//2)
def seal():
 prev=pub8/'frozen.json'
 assert sha(prev)=='aaf25d92b66b6cc4665250f0a000e710238c7397a20cbf425e045ac7e17504d8'
 for f,h in json.loads(prev.read_text())['files'].items():assert sha(root/f)==h
 assert sha(root/'SIR-D6-v3.md')=='ff010d23fb088450e3e0526abb1664f83db0758090046f1d5c3d68fb591fb9d5'
 assert tab9('Ttrain16')==tab9('Dtrain16')==take('Jtrain16')
 assert {r['id']for r in tab9('Dtrain16')}=={i for i,v in co.items()if v['part']=='train'}
 assert len(set(x['seq']for x in co.values()))==29 and all(len({v['part']for v in a})==1 for a in by(list(co.values()),lambda v:v['seq']).values())
 assert all(r['model']=='D16_6_6_128'for r in [max([q for q in tab9('project_score')if q['cfg']==c],key=lambda q:float(q['bits']))for c in ('LB','RA')])
 for group in ('train','select'):check(group)
 v=[prev,t/'cohort.csv',root/'SIR-D6-v3.md',work8/'Proj4.dat',w7/'Edge4.int',wk/'Fold16.bin',work9/'D16_6_6.bin',work9/'D16_6_6.int',work9/'D6_shift_2.pal',work9/'F80.dat',work9/'F40.dat']
 v.extend(lab9/f for f in 'problem.md view9.hpp view9.cpp gram9.cpp matrix9.py palette9.py fair9.py basis9.py dual9.hpp fitdual.cpp bakedual.cpp dual_int.hpp shrink9.py integer9.hpp emit9.py sparse9.hpp flat9.hpp match9.cpp seal9.py'.split())
 v.extend(tb9/(f+'.csv')for f in 'bounds project_score final_score joint9_score compression verified_train verified_select Dtrain16 packed_score'.split())
 plan=dict(identity='SIR-D6-09-R1',models=modes,candidate='Flow8',small='Flow4',rule='D16_6_6, amplitude 128, conditional read and prediction feedback, 4-bit output prototype by full observation metric. Inherit Proj4 counters, Edge4 and 567. Flow4 also uses 4-bit event vectors.',choice='fixed by 19 BVI fit and 4 select clips. Both primary compact codes positive on both configs. No CTC selection. Proj4 previous architecture reused.',protocol='35 old BVI historical flows after freeze. Replay only the authorized 44 CTC paths with positive arithmetic results for both configurations. Time Current 567 Proj4 Flow4 Flow8 on six old points in five balanced rotations after warmup.',files={str(x.relative_to(root)):sha(x)for x in v})
 out=pub9/'frozen.json';s=json.dumps(plan,indent=2)+'\n'
 if out.exists():assert out.read_text()==s
 else:put(out,s)
 print(sha(out))
if __name__=='__main__':seal()if len(sys.argv)==1 else check(sys.argv[1])
