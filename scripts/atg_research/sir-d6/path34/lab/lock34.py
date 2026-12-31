from build34 import *
from check34 import test
def lock(only=False):
 parent=sha(pub33/'frozen.json')
 assert parent=='5de4e0dd1d8e1ba963c370aa80b212a4730981b69e65e564d68f52528a90eed4'
 assert len(tab34('negative'))==18 and all(x['frames']=='0' for x in tab34('negative'))
 generate(False)
 head=json.loads((pub33/'frozen.json').read_text())['files']
 keys=[work33/'Slim30_Small'/n for n in ['ReadSlim30','Syntax.cpp']]
 for f in keys:assert sha(f)==head[str(f.relative_to(root))]
 keys+=[work33/'Slim30_Small/Syntax.o',work21/'Split21/Ctx.o',work34/'write34']
 for n,mode,c in plans:keys+=[exe(n),work34/(n+'.bin'),work34/f'R{mode}p0.bin',work34/f'R{mode}p0.f32']+[work34/n/x for x in ['Basis34.h','RouteBin.cpp','RouteVLC.cpp','Ratio28.h']]
 keys+=[lab34/g for g in 'build34.py write34.cpp check34.py create34.py train34.hpp retrain34.cpp orbit34.hpp reader34.hpp add34.hpp orbitpack34.py orbitcheck34.cpp rank34.py lock34.py speed34.py'.split()]
 keys+=[tb34/(g+'.csv')for g in ['native_select','negative','orbit_total','orbit','orbit_cards','cards','axis']]
 records={str(f.relative_to(root)):sha(f)for f in keys}
 data=dict(stage='SIR-D6-34',parent=parent,candidates=tab34('cards'),decision='R0 paired training control, R2 best minimum net contribution on development, R5 simpler shape retaining absolute position. Phase 0 means trained in floating point and deployed as integers.',test='35 previously observed BVI historical streams, no selection. Same-core 6 rotations of 4 BVI dev points. No CTC tuning or encoding.',files=records)
 f=pub34/'frozen.json'
 if not f.exists():
  assert not only;test('select',True);put(f,json.dumps(data,indent=2)+'\n')
 assert json.loads(f.read_text())==data
 return sha(f)
if __name__=='__main__':print(lock())
