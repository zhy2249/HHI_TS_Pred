from data import *
def signature():
 paths=[lab/f for f in ['data.py','atom.hpp','trace.hpp','extra.hpp','coeff.hpp','ep_sites.hpp','fields.hpp','affine.hpp','afftrain.cpp','affscore.cpp','q16.hpp','packed.hpp','provider.hpp','collect.py','batch.py','align.cpp','fix.cpp','verify.cpp']]
 paths+=[root/'notes'/f'{j:02d}.md'for j in range(1,5)]
 paths+=[t/'cohort.csv',t/'sites.csv',t/'quant_summary_select.csv',work/'SideObserver',work/'align']
 paths +=[release/f for f in ['four.d6','shift.d6']]+[work/f'S16_{i}_{k}.bin'for i,k in [(0,4),(0,3),(1,4),(2,4)]]
 meta=dict(ID='SIR-D6-S16-v1',scale=.75,primary='four',reference='shift',provenance={str(f.relative_to(root)):sha(f)for f in paths},prior=sha(d5/'meta/teacher.txt'))
 c=load('cohort')
 assert len({r['seq'] for r in c})==29 and len({r['source'] for r in c})==137
 assert all(len(set(x['part']for x in z))==1 for z in by(c,lambda v:v['seq']).values())
 for tag in ('four','shift'):
  prev={r['i']:r for r in load('quant_points_select')if r['label']==tag}
  rows=load('packed_'+tag);assert len(rows)==len(prev)==25
  for r in rows:
   x=prev[r['i']];assert abs(float(r['total'])*100/int(c[int(r['i'])]['bits'])-float(x['gain']))<1.e-8
 dest=release/'freeze.json'
 if dest.exists():assert json.loads(dest.read_text())==meta
 else:put(dest,json.dumps(meta,indent=2)+'\n')
 print(sha(dest))
if __name__=='__main__':signature()
