from twentynine import *
import build29
def lock():
 assert sha(pub28/'frozen.json')=='d3dec770afd3185af5f5467295c1b55e61fbec6026f91662926260a52baefc31'
 assert sha(pub28/'matrix28.json')=='5358e2320afac278463464e0c89b464c72b5c560a60f43c1816dc305ba489c88'
 cards=build29.pack(False);build29.replay(cards,False)
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 files=[work28/'Lite28.bin',work16/'Z4.data',work21/'signs.data',work21/'Split21/Ctx.o',lab21/'Contributions21.inl',lab28/'sse28.hpp',lab24/'mapped24.hpp']
 for part,n,clips in [('train',77,19),('select',25,4),('check',35,6)]:
  ids={k for k,u in co.items()if u['part']==part}
  assert len(ids)==n and len({co[i]['seq']for i in ids})==clips
  if part!='check':
   ids1={z['i']for z in tab29('front_'+part)};assert ids1==ids
   q=tab29(part+'_meta');assert len(q)==sum(int(co[i]['frames'])for i in ids)==(1691 if part=='train'else 587)
 files+=[lab29/f for f in 'pace29.cpp pace29.hpp table29.py joint29.hpp review29.cpp active29.hpp merge29.cpp merge29.hpp wire29.hpp build29.py replay29.cpp'.split()]
 files+=[tb29/(k+'.csv')for k in ('cards','pace','pace_summary','merge','merge_summary','pre','packed','train_meta','select_meta')]+[work29/'replay29',work29/'R0e12.act',work29/'R1e12.act']
 for z in cards:
  name=z['name'];f=work29/name
  files+=[work29/z['file'],f/('Read'+name),f/'Ratio28.h',f/'RouteBin.cpp',f/'RouteVLC.cpp']
  tests=[v for v in tab29('pre')if v['label']==name]
  assert len(tests)==8
  from charge21 import source
  for r in tests:
   leaf=work29/'dev'/r['i'].zfill(3)
   log=leaf/(name+'.log')
   assert sha(log)==r['log']and sha(leaf/(name+'.bin'))==r['stream']
   v=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
   assert len(v)==int(r['frames'])and v==source[co[r['i']]['source']]['md5']
  pts={v['i']:v for v in tab29('merge')if v['name']==z['key']}
  assert len(pts)==25 and sum(int(v['verified']) for v in pts.values())==26026049
  assert all(pts[v['i']]['digest']==v['digest']and v['app']==sha(f/('Read'+name)) for v in tests)
 rec=dict(identity='SIR-D6-29-R1',parent=sha(pub28/'matrix28.json'),primary='Lean29',second=['Core29','Duo29'],candidates=cards,plan='BVI-DVC fit 77/19 sources, development 25/4. Twelve epochs of error adaptation trained solely on train. No CTC model selection. Check 35 BVI streams at 6 historical sources first. Replay frozen 44 prior CTC points with independent native decode and recon hash. Balanced six-point timing vs Current, 567, Joint27 and Lite28 on original HHI SSE4.1 build. No encoding decisions changed.',files={str(v.relative_to(root)):sha(v)for v in files})
 f=pub29/'frozen.json';data=json.dumps(rec,indent=2)+'\n'
 if f.exists():assert f.read_text()==data
 else:put(f,data)
 return sha(f)
if __name__=='__main__':print(lock())
