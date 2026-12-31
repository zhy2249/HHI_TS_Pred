from twentyfour import *
def lock():
 assert sha(pub23/'frozen.json')=='1f5746b1c93497b2736a385b6a65748db4d7d1b1fa28baa2513ab3900e33daf5'
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 for part,n in [('train',77),('select',25)]:
  q=tab24('gram_'+part);a=tab24('plane_'+part)
  assert len(q)==n and {r['i']for r in q}=={k for k,u in co.items()if u['part']==part}
  assert a==[{k:v[k]for k in ['i','digest']}for v in q]
 dev={q['i']for q in tab24('gram_select')}
 cards=tab24('cards');assert [c['name']for c in cards]==['Axis24','Fold24','Band24','Joint24']
 files=[root/'SIR-D6-v3.md',pub23/'frozen.json',t/'cohort.csv',lab21/'Contributions21.inl',work21/'signs.data',work16/'Z4.data',w7/'Edge4.int',work8/'Proj4.dat',work23/'core42P.bin',work23/'core42P.bin.pulse']
 files.extend(work24/k for k in ['flat.int','carrier.i16','prior.float','train.gram','select.gram','train.plane','select.plane'])
 files.extend(lab24/f for f in 'unit24.hpp bank24.hpp link24.hpp mapped24.hpp main24.py readout24.cpp replay24.cpp pack24.py emit24.py make24.py code24.py route24.hpp planes24.hpp facts24.hpp solve24.py escort24.py supply24.py rank24.py'.split())
 files.extend(tb24/(k+'.csv')for k in 'packed cards pre gram_train gram_select plane_train plane_select post post_summary division'.split())
 post={(u['i'],u['id']):u for u in tab24('post')}
 pre=tab24('pre')
 assert len(pre)==32 and sum(int(q['frames'])for q in pre)==784
 for z in cards:
  header=work24/z['model'];pulse=header.with_suffix('.bin.pulse')
  assert z['syntax']==sha(lab21/'Contributions21.inl')and z['prior']==sha(work16/'Z4.data')
  assert z['digest']==sha(header)and z['feedback']==sha(pulse)
  files.extend([header,pulse])
  vals={r['i']:r for r in tab24('packed')if r['label']==z['name']}
  assert set(vals)==dev and all(all(v[k]==post[i,z['variant']][k]for k in ['digest','cost','payload'])for i,v in vals.items())
  early=[v for v in pre if v['label']==z['name']]
  assert len(early)==8 and all(vals[r['i']]['digest']==r['digest']for r in early)
 record=dict(identity='SIR-D6-24-R1',models=cards,primary='Axis24',small='Fold24',high='Joint24',paired='Band24',schedule='19 BVI-DVC train sources (77 flows); four other development sources (25), eight native development checks. No CTC tuning. Recheck 35 archived BVI streams then 44 fixed CTC windows, native and six-point paired timing. No changes to Current, 567, Pulse23, or DQ8.',files={str(u.relative_to(root)):sha(u) for u in files})
 path=pub24/'frozen.json';text=json.dumps(record,indent=2)+'\n'
 if path.exists():assert text==path.read_text()
 else:put(path,text)
 return sha(path)
if __name__=='__main__':print(lock())
