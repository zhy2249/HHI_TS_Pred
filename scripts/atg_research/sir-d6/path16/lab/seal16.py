from sixteen import *
versions={'Sum384':('Arc384','Z4',0xd670),'Sum512':('Arc512','Z1',0xd690)}
def seal():
 prev=pub15/'frozen.json'
 assert sha(prev)=='adeab982e213117ee83b5a863bf7c7b3a848f3202d1d5a02fdbe1ed9113df31c'
 for k,v in json.loads(prev.read_text())['files'].items():assert sha(root/k)==v,k
 assert len({v['seq']for v in co.values()})==29 and all(len({z['part']for z in l})==1 for l in by(list(co.values()),lambda x:x['seq']).values())
 for part,n in [('train',77),('select',25)]:
  a=tab16('keys_'+part);assert len(a)==len({s['i']for s in a})==n
  assert all(v['src']==co[v['i']]['source']and co[v['i']]['part']==part and v['old']==co[v['i']]['extra']for v in a)
 assert len(tab16('precheck'))==16
 for name,(anchor,tag,signal)in versions.items():
  r=[v for v in tab16('trial_score')if v['engine']==name[3:]and v['model']==tag+'_71']
  assert len(r)==2 and all(float(v['integer'])>=-.01 for v in r)
  assert sum(v['label']==name for v in tab16('precheck'))==8
 files=[prev,t/'cohort.csv',root/'SIR-D6-v3.md',work11/'S00_8.dat',w7/'Edge4.int',work8/'Proj4.dat',lab11/'shared11.hpp',lab14/'addr14.hpp',lab12/'insert12.py',lab12/'visible12.hpp',lab12/'positions12.hpp',lab12/'priors12.hpp',lab12/'lag12.hpp',work15/'Arc384.dat',work15/'Arc512.dat',lab15/'arc15.hpp']
 files.extend(lab16/k for k in 'Sum512.inl Sum384.inl sum16.hpp input16.hpp prior16.hpp select16.cpp gram16.cpp coordinate16.py choose16.py compile16.py pack16.py extend16.py fuse16.py actual16.cpp observe16.py verify16.cpp make16.py decoder16.cpp replay16.cpp charge16.py seal16.py'.split())
 files.extend(tb16/(k+'.csv')for k in 'keys_train keys_select metric_train metric_select mixed_layout trial_score precheck storage usage'.split())
 files.extend(work16/k for k in ['Z1.data','Z4.data','Sum384.model','Sum512.model'])
 info=dict(identity='SIR-D6-16-R1',versions=versions,primary='Sum512',compact='Sum384',selection='19 BVI source IDs train, 4 BVI sources development. Rewrite the prior by conditional quantization and shared log-odds projection variant 71. Freeze Z1 with Arc512 for coding gain, Z4 with Arc384 for lower storage. No CTC fit.',check='35 BVI check streams vs matched Arc model first. If within 0.06 percentage points on each, validate both frozen models on the 44 authorized short streams and time six fixed points vs Current, 567, Arc384 and Arc512. No new video encoding.',files={str(f.relative_to(root)):sha(f)for f in files})
 f=pub16/'frozen.json';data=json.dumps(info,indent=2)+'\n'
 if f.exists():assert f.read_text()==data
 else:put(f,data)
 print(sha(f))
if __name__=='__main__':seal()
