from four import *
primary='P128';light='L128'
modes={'P128':('8','A128'),'L128':('4','F128')}
def validate(part):
 base={(x['i'],x['label'],x['width']):x for x in take('arc_'+part+'_points')}
 vals=take('verify_'+part);n=sum(1 for z in co.values()if z['part']==part)
 assert len(vals)==len(set((v['i'],v['width'])for v in vals))==2*n
 for z in vals:
  p=co[z['i']];assert p['part']==part and int(z['n'])==int(p['regular'])+int(p['ep'])
  v=base[z['i'],'A128'if z['width']=='8'else 'F128',z['width']]
  assert v['digest']==z['hash'] and float(v['commits'])==float(z['writes'])==float(z['reads'])
  assert abs(float(v['extra'])-100*float(z['bits'])/int(p['bits']))<1.e-8
def freeze():
 old=root/'path3';prior=json.loads((old/'release/pair.json').read_text())
 for file,d in prior['files'].items():assert sha(root/file)==d
 for part in ['train','select']:validate(part)
 ls=[old/'release/pair.json',old/'work/Profile8.param',old/'work/Profile4.param',old/'lab/runtime.hpp',old/'lab/fixed.hpp',old/'lab/lift.hpp',old/'lab/rom.hpp',lab/'atom.hpp',lab/'fields.hpp',lab/'ep_sites.hpp',lab/'coeff.hpp',d5/'meta/E10Probability.h',t/'cohort.csv']
 ls+=[srcdir/k for k in ['shared.hpp','arc.hpp','base4.hpp','address4.hpp','options.hpp','match4.cpp','rank.cpp','arc.cpp','compress.py','freeze4.py']]
 ls+=[tb/(k+'.csv')for k in ['assign','arc_train_roll','arc_select_roll','verify_select','verify_train']]
 a=dict(name='SIR-D6-04',fit='19 BVI sources, select on 4, 6 previously observed sources reserved until frozen',ctc='old 44 only, historical exposure, no fitting or selection',primary='P128',primaryId='0xD684',light='L128',lightId='0xD644',plans={'P128':'Profile8 / 38 groups / Map128','L128':'Profile4 / 10 groups / Map128'},timing='same six points, five timed cycles after warmup, Current 567 R38 L128 P128',files={os.path.relpath(f,root):sha(f)for f in ls})
 z=dist/'scheme.json'
 if z.exists():assert json.loads(z.read_text())==a
 else:put(z,json.dumps(a,indent=2)+'\n')
 print('scheme',sha(z))
if __name__=='__main__':freeze()
