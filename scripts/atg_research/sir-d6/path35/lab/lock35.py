from final35 import *
from writer35 import emit
def lock(only=False):
 parent=sha(pub34/'frozen.json')
 assert parent=='137dc5604b80ad3e9ea11fecd23006ace1ec58c6cb94bafe4819a580c6b2d18c'
 generate(False);emit(False);approve(False)
 data=tab35('versions')
 assert len(data)==3 and len(tab35('deployed'))==48 and len(tab35('negative'))==18
 keys=[work33/'Slim30_Small/Syntax.o',work33/'Slim30_Small/Syntax.cpp',work21/'Split21/Ctx.o',work35/'write35',work35/'P16e1.bin',work35/'fit.i16',raw(0),work34/'Radius34/ReadRadius34']
 names='build35 check35 compact35 variant35 final35 writer35 flat35 speed35 lock35 held35 pack35 law35 basis35 result35'.split()
 keys+=[lab35/(k+'.py')for k in names]
 keys+=[lab35/k for k in ('read35.hpp','deploy35.hpp','view35.hpp','basis35.hpp','path35.hpp','sum35.hpp','tail35.hpp','write35.cpp','panel35.cpp','train35.cpp','train35.hpp','more35.cpp')]
 for n,k,code in plans:
  f=reader(n);keys+=[f,work35/(n+'.bin'),work35/n/'RouteVLC.cpp']
  keys+=[f.parent/a for a in ('Basis35.h','Ratio28.h','RouteBin.cpp')]
 keys+=[tb35/(k+'.csv')for k in ['versions','negative','native_select','deployed','roll','gradient','formula','projection','more_total','fit','pilot_roll','flat_roll','pilot_time','flat_time']]
 report=dict(study='SIR-D6-35',parent=parent,models=data,choice=choose(),plan='BVI-DVC 77 train / 25 dev, Radius34 baseline, 3 treatments. Line35 uses two passage coordinates, choose one of four equivalent 640-byte implementations by four BVI development point CPU average. No CTC fitting, structure or checkpoint selection.',files={str(k.relative_to(root)):sha(k)for k in keys})
 f=pub35/'frozen.json'
 if not f.exists():assert not only;put(f,json.dumps(report,indent=2)+'\n')
 assert json.loads(f.read_text())==report
 return sha(f)
if __name__=='__main__':print(lock())
