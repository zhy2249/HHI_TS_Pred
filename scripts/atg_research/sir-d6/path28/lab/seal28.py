from twentyeight import *
import pack28
def lock():
 assert sha(pub27/'frozen.json')=='bd8d9d1d033bbcee84f075600fd06d210f9346682a120ba788fdf1b2acb09efe'
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 for part,n,clips in [('train',77,19),('select',25,4),('check',35,6)]:
  ids={k for k,u in co.items()if u['part']==part}
  assert len(ids)==n and len({co[i]['seq']for i in ids})==clips
  if part=='check':continue
  base={z['i']:z for z in tab27(part+'_mark')}
  for src in ['latent_'+part,part+'_mom','dynamic_'+part]+(['reach']if part=='train'else[]):
   x={z['i']:z for z in tab28(src)}
   assert set(x)==set(base)==ids
   for i,u in x.items():assert u['digest']==base[i]['digest']and u['n']==co[i]['regular']
 dev={i for i in co if co[i]['part']=='select'}
 pack28.create(False)
 cards=tab28('cards');assert [c['name']for c in cards]==['Fork28','Wide28','Line28','Lite28']
 files=[root/'SIR-D6-v3.md',pub27/'frozen.json',pub24/'readers.json',t/'cohort.csv',lab21/'Contributions21.inl',work21/'signs.data',work16/'Z4.data',work24/'Joint24.bin',work24/'Joint24.bin.pulse',work21/'Split21/Ctx.cpp',work18/'Wave18/Stage18VLC.cpp',lab24/'mapped24.hpp']
 files.extend(work28/k for k in 'train.obs select.obs train.state select.state evolution.i16 heads.i16 reach28.metric power_4.nn round.i16 share.i16'.split())
 files.extend(lab28/f for f in 'label28.hpp latent28.cpp evolve28.py affine28.hpp mom28.cpp direct28.py dynamic28.hpp dyn28.cpp reach28.cpp group28.py makelearn28.py cost28.hpp retune28.cpp round28.hpp round28.py tally28.py quant28.cpp pack28.py raw28.py stock28.py one28.hpp sse28.hpp replay28.cpp transport28.py audit28.py bvi28.py same28.py'.split())
 files.extend(tb28/(k+'.csv')for k in 'packed cards pre pre2 audit latent_train latent_select train_mom select_mom dynamic_train dynamic_select reach planned pilot_roll share_roll share_plan share'.split())
 pre=tab28('pre');two=tab28('pre2')
 assert len(pre)==len(two)==32 and sum(int(q['frames'])for q in pre)==sum(int(q['check'])for q in two)==784
 for z in cards:
  header=work28/z['model'];f=work28/(z['source']+'_5.nn')
  assert z['digest']==sha(header)and int(z['fixed'])==14114+int(z['params'])and int(z['params'])==1362+int(z['K'])*int(z['row'])
  files.extend([header,f])
  files.extend(work28/'same'/z['name']/q for q in ('RouteVLC.cpp','RouteBin.cpp','Ratio28.h'))
  vals={r['i']:r for r in tab28('packed')if r['label']==z['name']}
  actual=[r for r in tab28('audit')if r['label']==z['name']]
  assert {r['i']for r in actual}==set(vals)==dev and len(actual)==25 and all(r['converted']=='0'for r in actual)
  early=[v for v in pre if v['label']==z['name']];latest=[v for v in two if v['label']==z['name']]
  assert len(early)==len(latest)==8 and all(all(vals[r['i']][k]==r[k]for k in ('digest','payload'))for r in early+actual)
  assert all(sha(work28/z['name']/('Read'+z['name']))==v['app']for v in early)
  assert all(sha(work28/'same'/z['name']/('Read'+z['name']))==v['app']and (v['stream'],v['digest'])==(w['stream'],w['digest'])for v,w in zip(latest,early))
 record=dict(identity='SIR-D6-28-R2',models=cards,primary='Line28',lean='Lite28',other=['Fork28','Wide28'],schedule='BVI-DVC 19 sources/77 flows fit; 4/25 develop, incl. 8 native checks in R1 and R2. Single regular-bin score, no bypass predictor, no trajectory stack or second correction. Frozen 16/8-channel, 128/160/256-row alternatives. Main measurements in R2 with original HHI -msse4.1 decoder flags. No CTC selection. Verify historical BVI 6/35 then all 44 fixed CTC windows, six-point CPU comparison with Current, 567 and Joint27.',files={str(u.relative_to(root)):sha(u) for u in files})
 path=pub28/'frozen.json';data=json.dumps(record,indent=2)+'\n'
 if path.exists():assert data==path.read_text()
 else:put(path,data)
 return sha(path)
if __name__=='__main__':print(lock())
