from fifteen import *
def verify():
 s=tab15('verified_select')
 assert len(s)==50
 r={v['label']:v for v in tab15('layout')}
 assert len(r)==2
 for key,v in r.items():
  info={x['i']:x for x in tab15('combo_'+v['tag'].split('_')[0])if x['tag']==v['tag']}
  z=[x for x in s if x['label']==key]
  assert len(z)==len(info)==25 and len(set(x['i']for x in z))==25
  for x in z:
   i=x['i'];assert co[i]['part']=='select'
   assert x['digest']==info[i]['hash']and abs(float(x['cost'])-float(info[i]['bits']))<.00001
  assert sha(work15/f'{key}.dat')==v['digest']
  assert all(float(row['loss'])<.002 for row in tab15('s2_avg')if row['tag']==v['tag'])
  assert int(v['fixed'])<94000
 return r
def seal():
 prev=pub13/'frozen.json'
 assert sha(prev)=='68dd6c0d919abf06143623a558632c251f259cd35ef833ee059eedc3db44c13c'
 assert all(len({z['part']for z in rows})==1 for rows in by(list(co.values()),lambda v:v['seq']).values())
 fits=tab15('fitting');old={t['i']:t for t in tab12('verified_train')if t['label']=='Axis8'}
 assert len(fits)==77==len(old)and all(co[v['i']]['part']=='train'and old[v['i']]['active']==v['active']for v in fits)
 r=verify()
 files=[prev,root/'SIR-D6-v3.md',t/'cohort.csv',work11/'S00_8.dat',work10/'V8.dat',w7/'Edge4.int',work8/'Proj4.dat',lab11/'shared11.hpp',lab14/'addr14.hpp',lab12/'insert12.py',lab12/'visible12.hpp',lab12/'positions12.hpp',lab12/'priors12.hpp',lab12/'lag12.hpp',work13/'atom3.dat',lab13/'prism13.hpp']
 files.extend(lab15/k for k in 'arc15.hpp build15.py metric15.cpp learn15.cpp project15.py combo15.cpp source15.hpp compact15.py join15.py basis15.py precision15.py merge15.py export15.py match15.cpp decoder15.cpp make15.py replay15.cpp charge15.py seal15.py'.split())
 files.extend(tb15/(k+'.csv')for k in 'fitting layout verified_select first_avg precision_avg mixed_avg s2_avg s2_clips combo_A512 combo_B384 cover learn_J learn_K'.split())
 files.extend(work15/(k+'.dat')for k in r)
 data=dict(identity='SIR-D6-15-R1',primary='Arc512',compact='Arc384',models=r,choice='Share a single address between the query vector, both terminal transition parameter sets and static component of the mixed forecast. Preserve 8-bit transition choices. Wider and compact cases selected using 19 BVI sources for fitting and 4 for development only. Deployment eligibility here: lose at most 0.002 pp mean nominal vs PrismS on either development configuration, total fixed <94000 B.',validation='Use all 35 historical BVI check streams after freeze. If both retain PrismS within 0.06 pp on each BVI configuration, reassemble both identities on all 44 pre-authorized frozen-decision CTC streams, native decode, same six-point CPU comparison with Current, 567 and PrismS. No CTC fitting, configuration switch or new video encoding.',files={str(f.relative_to(root)):sha(f)for f in files})
 f=pub15/'frozen.json';v=json.dumps(data,indent=2)+'\n'
 if f.exists():assert f.read_text()==v
 else:put(f,v)
 print(sha(f))
if __name__=='__main__':seal()
