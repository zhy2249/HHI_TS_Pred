from proj import *
def seal():
 f=dist/'pair.json';ls=wk/'final.list'
 defs='Base8 0 8 1\nProfile8 4 8 1\nProfile4 4 4 1\n'
 if not ls.exists():put(ls,defs)
 assert ls.read_text()==defs
 assert sha(wk/'Base8.param')==sha(root/'path2/work/Flux_8.dat')
 profiles=take('lift_select_rollup');assert len(profiles)==9*2*4
 files=[ls,dist/'calibrate-r2.json',tb/'lift_select_rollup.csv',tb/'J16_select_summary.csv',root/'path2/release/frozen.json',root/'path2/work/Flux_8.dat',t/'cohort.csv']
 files.extend(wk/(n+'.param') for n in ['Base8','Profile4','Profile8'])
 files.extend(srcdir/n for n in ('rom.hpp','fixed.hpp','lift.hpp','lift.cpp','jtrain.cpp','adapt.hpp','jscore.cpp','span.hpp','lift_view.py','shift.hpp','seal.py'))
 files.extend(lab/n for n in ['fields.hpp','trace.hpp','simd.hpp','atom.hpp','ep_sites.hpp','coeff.hpp','packed.hpp','extra.hpp','q16.hpp','affine.hpp'])
 files.extend([wk/'J16_4_6.bin',tb/'Jtrain16.csv'])
 doc=dict(name='SIR-D6-03B',primary='Profile8',primary_scope=3,primary_id='0xD683',light='Profile4',light_scope=2,light_id='0xD643',role33=9,roles_tied=10,full_roles=38,training='19 BVI sources, 4 selection. Prior 6 historical BVI sources not used for new J coefficient fitting; not pristine blind.',CTC='frozen-only, same 44 points',files={str(n.relative_to(root)):sha(n)for n in files})
 if f.exists():assert json.loads(f.read_text())==doc
 else:put(f,json.dumps(doc,indent=2)+'\n')
 print('frozen',sha(f))
if __name__=='__main__':seal()
