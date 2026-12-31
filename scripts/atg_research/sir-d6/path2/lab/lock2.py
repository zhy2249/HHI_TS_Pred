from common import *
def freeze():
 original=(wk/'q.list').read_text().splitlines()
 selected=[l for l in original if l.split(' ')[0]in ('S4','S6','Mix','Flux')]
 assert len(selected)==4
 gate=wk/'locked.list'
 if gate.exists():assert gate.read_text()=='\n'.join(selected)+'\n'
 else:put(gate,'\n'.join(selected)+'\n')
 files=[wk/'q.list',gate,wk/'qscore',srcdir/'contrast.hpp',srcdir/'qscore.cpp',srcdir/'qtab.py',srcdir/'combine.py',srcdir/'combo.hpp',srcdir/'writeback.hpp',srcdir/'ctrain.cpp',srcdir/'wtrain.cpp',srcdir/'hypotheses.md',tb/'q_summary_select.csv',t/'cohort.csv',release/'freeze.json']
 files.extend(lab/(n+'.hpp')for n in ('atom','extra','trace','fields','simd','coeff','q16','packed','ep_sites'))
 for x in selected:
  tag,source,eta,clip,amp=x.split()
  files.append(wk/(source+'.bin'))
  for fmt in [4,8]:
   f=wk/(tag+'_'+str(fmt)+'.dat')
   if tag=='S4':assert sha(f)==sha(release/('four.d6'if fmt==4 else'shift.d6'))
   files.append(f)
 assert all((srcdir/f'{n}.cpp').exists()for n in ('wtrain','btrain','ctrain'))
 for n in ['B','C']:
  assert sha(tb/(n+'train16.csv'))==sha(tb/'Wtrain16.csv')
 assert sha(wk/'W16_0_4.bin')==sha(work/'S16_2_4.bin')
 details=dict(id='SIR-D6-02',main='Flux_8',lite='Mix_4',secondary=['Flux_4','Mix_8'],evidence='BVI 4-source selection; retain 6 old sources for historical comparison; no CTC model input',selection='mean of LB and RA incremental nominal saving, within precision; Flux_8 uses exact cancellation and won on 24/25 paired points vs the 6-epoch baseline',basis={str(f.relative_to(root)):sha(f)for f in files})
 dest=dist/'frozen.json'
 if dest.exists():assert json.loads(dest.read_text())==details
 else:put(dest,json.dumps(details,indent=2)+'\n')
 print(sha(dest))
if __name__=='__main__':freeze()
