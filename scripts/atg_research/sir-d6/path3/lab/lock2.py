from proj import *
def lock():
 src=root/'path2/release/frozen.json'
 prior=json.loads(src.read_text())
 assert all(sha(root/f)==v for f,v in prior['basis'].items())
 m=take('source');assert len(m)==137 and {v['i']for v in m}==set(co)
 assert all(v['source']==co[v['i']]['source']and v['part']==co[v['i']]['part']for v in m)
 for split in ('train','select'):
  a=take('ticks_'+split);b=take('shift_'+split)
  assert a==b
  assert len(a)==(77 if split=='train'else 25)
 paths=[src,root/'path2/work/Flux_8.dat',root/'path2/lab/contrast.hpp',root/'path2/work/locked.list',tb/'source.csv',tb/'exact_select.csv',tb/'exact_train.csv']
 for s in ('units.hpp','meter.hpp','block.hpp','fused.hpp','fused.cpp','shift.hpp','shift.py','fixed.hpp','rom.hpp','trial.cpp','lock2.py'):paths.append(srcdir/s)
 doc=dict(label='SIR-D6-03A-r2',compact='merged',wide='simple',prior='Flux_8',inputs='BVI 19/4/6, no CTC fitting or selection',hashes={str(k.relative_to(root)):sha(k)for k in paths})
 f=dist/'calibrate-r2.json'
 if f.exists():assert json.loads(f.read_text())==doc
 else:put(f,json.dumps(doc,indent=2)+'\n')
 print(sha(f))
if __name__=='__main__':lock()
