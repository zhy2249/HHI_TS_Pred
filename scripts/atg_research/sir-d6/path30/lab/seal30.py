from thirty import *
import pack30,integrity30
def lock():
 assert sha(pub29/'frozen.json')=='af8ed455ac1c1ecf98ac0465776a91b28cf40e3c2ee29b93f659937a78c1318d'
 assert sha(pub29/'matrix29.json')=='31d33fd788216b8b56aa34cda5da05c0dbc2d3c3b8f1d11df0c10d70397dc7c4'
 cards=pack30.pack(False);pack30.replay(cards,False);integrity30.test()
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 files=[work29/'Lean29.bin',work16/'Z4.data',work21/'signs.data',work21/'Split21/Ctx.o',lab21/'Contributions21.inl',lab28/'sse28.hpp',lab24/'mapped24.hpp',lab29/'merge29.hpp']
 for part,n,clips in [('train',77,19),('select',25,4),('check',35,6)]:
  ids={k for k,u in co.items()if u['part']==part}
  assert len(ids)==n and len({co[i]['seq']for i in ids})==clips
  if part!='check':
   assert {z['i']for z in tab29('front_'+part)}==ids
 files+=[lab30/f for f in 'key30.hpp delta30.hpp flex30.hpp train30.cpp fit30.cpp retrain30.cpp score30.cpp flexscore30.cpp pack30.py wire30.hpp sum30.hpp replay30.cpp integer30.cpp'.split()]
 files+=[tb30/(k+'.csv')for k in ('cards','pre','packed','pilot_roll','pilot_time','integer','qat','qat_cards')]+[work30/'replay30']
 for z in cards:
  name=z['name'];f=work30/name
  files+=[work30/z['file'],work30/(z['key']+'.f32'),f/('Read'+name),f/'Ratio28.h',f/'RouteBin.cpp',f/'RouteVLC.cpp']
  tests=[v for v in tab30('pre')if v['label']==name]
  assert len(tests)==8
  from charge21 import source
  for r in tests:
   leaf=work30/'dev'/r['i'].zfill(3)
   log=leaf/(name+'.log')
   assert sha(log)==r['log']and sha(leaf/(name+'.bin'))==r['stream']
   v=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
   assert len(v)==int(r['frames'])and v==source[co[r['i']]['source']]['md5']
  pts={v['i']:v for v in tab30('integer')if v['label']==name}
  assert len(pts)==25 and sum(int(v['n'])for v in pts.values())==26026049
  assert all(pts[v['i']]['digest']==v['digest']and v['app']==sha(f/('Read'+name)) for v in tests)
 rec=dict(identity='SIR-D6-30-R1',parent=sha(pub29/'matrix29.json'),primary='Slim30',second=['Byte30','Open30'],candidates=cards,plan='Fixed BVI-DVC 77 training streams, 25 development streams. Six continuous and four rounded training epochs, eight development decoder tests and four pilot timings. Freeze before 35 BVI historical check streams. Verify all 44 fixed CTC windows, 6 balanced CPU points against Current, 567, Joint27 and Lean29. No CTC model selection, video encoding or full frames.',files={str(v.relative_to(root)):sha(v)for v in files})
 f=pub30/'frozen.json';data=json.dumps(rec,indent=2)+'\n'
 if f.exists():assert f.read_text()==data
 else:put(f,data)
 return sha(f)
if __name__=='__main__':print(lock())
