from twentythree import *
def seal():
 assert sha(pub22/'frozen.json')=='33230944fa5432e42257922f6b0ad9e5abdd90990b5225a0a9e97c48a02851f1'
 assert sha(pub21/'frozen.json')=='bbade37bb805c8a2259c7447dedbc039fd1b8a2f458bafb2078aefc7548a66a3'
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 train={i for i,z in co.items()if z['part']=='train'};dev={i for i,z in co.items()if z['part']=='select'}
 assert len(train)==77 and len(dev)==25
 assert tab23('samples')==tab23('mom_train')
 assert train=={r['i']for r in tab23('samples')}and dev=={r['i']for r in tab23('mom_select')}
 assert len(tab23('gradcheck'))==336
 cards=tab23('cards')
 assert [z['name']for z in cards]==['Pulse23','Trim23','Small23','Mini23']
 files=[t/'cohort.csv',root/'SIR-D6-v3.md',pub21/'frozen.json',pub22/'frozen.json',work21/'ctrl9.data',work21/'Reduced21.data',work21/'signs.data',work16/'Z4.data',w7/'Edge4.int',work8/'Proj4.dat',work23/'Prior168.data']
 for c in cards:
  f=work23/c['params'];g=f.with_suffix('.bin.pulse');h=(lab23 if c['base']=='18'else lab21)/c['header']
  assert [sha(f),sha(g),sha(h)]==[c[k]for k in ('sha','feedback','syntax')]
  files.extend([f,g,h])
  pre=[r for r in tab23('pre')if r['label']==c['name']]
  a=[r for r in tab23('cross_select')if r['base']==c['base'] and r['id']==c['entry'] and r['period']==r['pack']==r['mean']=='1']
  assert len(a)==25 and {r['i']for r in a}==dev
  assert len(pre)==8 and all(next(r['digest']for r in a if r['i']==z['i'])==z['digest']for z in pre)
 files.extend(lab23/f for f in 'readout23.cpp root23.hpp read23.hpp bank23.hpp link23.hpp cell23.hpp replay23.cpp core23.py make23.py pack23.py samples23.hpp emit23.py'.split())
 files.extend(tb23/(k+'.csv')for k in 'pre cross_select cards samples mom_train mom_select root_choices gradcheck'.split())
 doc=dict(identity='SIR-D6-23-R1',primary='Pulse23',budget='Trim23',compression='Small23',state='Mini23',models=cards,plan='19 BVI-DVC sources fit, four for design and eight-stream native preflight. No new CTC selection. After freezing, verify 35 historic BVI check flows then reuse the 44 archived short windows and time Current, 567, Fuse22 and four frozen candidates on the original six points. No retuning or video encoding.',files={str(k.relative_to(root)):sha(k)for k in files})
 path=pub23/'frozen.json'
 s=json.dumps(doc,indent=2)+'\n'
 if path.exists():assert path.read_text()==s
 else:put(path,s)
 return sha(path)
if __name__=='__main__':print(seal())
