from five import *
def compare(part):
 d=take('match_'+part)
 g={(x['i'],x['width']):x for x in take('branch_'+part+'_points') if x['mode']=='3_0'}
 n=[a for a in co.values()if a['part']==part]
 assert len(d)==len(g)==2*len(n)
 for q in d:
  c=g[q['i'],q['width']]
  assert c['digest']==q['identity'] and int(q['events'])==int(co[q['i']]['regular'])+int(co[q['i']]['ep'])
  assert q['frames']==co[q['i']]['frames']
def freeze():
 assert sha(root/'path4/release/scheme.json')=='620a807c5f58b3bcfe308f64e3e4badfe8ac58c4cb213393783a97c94bd503eb'
 compare('select')
 for part in ('train','select'):
  prev={z['i']:z['hash'] for z in read(root/('path4/tables/verify_'+part+'.csv'))if z['width']=='8'}
  for r in take('track_'+part):assert prev[r['i']]==r['digest']
 assert take('Htrain16')==take('Ntrain16')==read(root/'path3/tables/Jtrain16.csv')
 for b in ('train','select'):
  for row in take('nodes_'+b):
   assert row['src']==co[row['i']]['source'] and row['frames']==co[row['i']]['frames'] and row['app']==sha(wk/'NodeRead')
 active=[u for u in take('selection')if u['family']=='H' and u['width']=='8']
 ranks=[(min(float(v['extra'])for v in a),k)for k,a in by(active,lambda v:v['mode']).items()]
 assert max(ranks)[1]=='2_3'
 z=[root/'path4/release/scheme.json',t/'cohort.csv',root/'path3/lab/lift.hpp',root/'path3/lab/runtime.hpp',root/'path4/lab/shared.hpp',root/'path4/lab/options.hpp',root/'path4/lab/arc.hpp',lab/'atom.hpp',lab/'provider.hpp',d5/'meta/E10Probability.h']
 z.extend(srcdir/f for f in ['intgate.hpp','shadow.hpp','gate.py','switch.hpp','gatetrain.cpp','priceg.cpp','node5.py','coarse.hpp','site5.hpp','order.cpp','observe_node.hpp','observation.hpp','diagnose.cpp','validate5.cpp','seal5.py'])
 z.extend(tb/(k+'.csv')for k in ['nodes_train','nodes_select','Htrain16','selection','branch_select_roll','branch_train_roll','match_select','bounds'])
 z.extend(wk/q for q in ['H16_2_6.bin','H2_4.dat','H2_8.dat'])
 obj=dict(identity='SIR-D6-05',title='C8 and C4',model='H2 trained six epochs / strength=3/4 / 567 active / P128 layout',primary='C8',light='C4',code8='0xD685',code4='0xD645',train='19 BVI source clips, 4 model selection, 6 previously observed post-freeze validation',timing='Current 567 P128 C4 C8, six archived points, one warmup, five cyclic orders',coverage='same frozen 44 CTC, old fixed decisions, no CTC tuning',files={os.path.relpath(f,root):sha(f)for f in z})
 fp=dist/'frozen.json'
 if fp.exists():assert json.loads(fp.read_text())==obj
 else:put(fp,json.dumps(obj,indent=2)+'\n')
 print('frozen',sha(fp))
if __name__=='__main__':freeze()
