from twentysix import *
import pack26
def lock():
 assert sha(pub24/'readers.json')=='b2fa8dd8978772566545fb1cfa0c38983b9bed1cf5a8a0b4268fb4e70d8a561a'
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 for part,n,clips in [('train',77,19),('select',25,4),('check',35,6)]:
  ids={k for k,u in co.items()if u['part']==part}
  assert len(ids)==n and len({co[i]['seq']for i in ids})==clips
  if part=='check':continue
  x={z['i']:z for z in tab26(part+'_sample')}
  y={z['i']:z for z in tab26(part+'_words')}
  old={z['i']:z for z in tab25('sample_'+part)}
  assert set(x)==set(y)==set(old)==ids
  for i,u in x.items():
   assert u['digest']==y[i]['digest']==old[i]['digest'] and u['drawn']==y[i]['n']and u['ends']==y[i]['close']
 dev={i for i in co if co[i]['part']=='select'}
 pack26.pack(False)
 cards=tab26('cards');assert [c['name']for c in cards]==['Byte26','Wide26','Mid26','Slim26']
 files=[root/'SIR-D6-v3.md',pub25/'frozen.json',pub24/'readers.json',t/'cohort.csv',lab21/'Contributions21.inl',work21/'signs.data',work16/'Z4.data',w7/'Edge4.int',work8/'Proj4.dat',work24/'Joint24.bin',work24/'Joint24.bin.pulse',lab24/'joined24.hpp',lab24/'bank24.hpp',lab24/'joined24.cpp',root/'path2/work/StageBin.cpp']
 files.extend(work26/k for k in 'origin.i16 wordindex.u16 prices.f64 influence.bin dict.i16 palette.i16'.split())
 files.extend(lab26/f for f in 'normal26.cpp words26.cpp dataset26.py origin26.py palette26.py pack26.py core26.py emit26.py joined26.hpp bank26.hpp readout26.cpp replay26.cpp make26.py bvi26.py audit26.py dict26.hpp dict26.cpp palette26.cpp review26.py'.split())
 files.extend(tb26/(k+'.csv')for k in 'packed cards pre audit train_sample select_sample train_words select_words palette dictionary pal pal_roll readout readout_roll'.split())
 pre=tab26('pre')
 assert len(pre)==32 and sum(int(q['frames'])for q in pre)==784
 for z in cards:
  header=work26/z['model'];f=header.with_suffix('.bin.pulse')
  assert z['digest']==sha(header)and z['feedback']==sha(f)and int(z['fixed'])==46468+int(z['input'])-6400
  files.extend([header,f])
  vals={r['i']:r for r in tab26('packed')if r['label']==z['name']}
  actual=[r for r in tab26('audit')if r['label']==z['name']]
  assert {r['i']for r in actual}==set(vals)==dev and len(actual)==25
  early=[v for v in pre if v['label']==z['name']]
  assert len(early)==8 and all(all(vals[r['i']][k]==r[k]for k in ('digest','payload'))for r in early+actual)
  assert all(sha(work26/z['name']/('Read'+z['name']))==v['app']for v in early)
 record=dict(identity='SIR-D6-26-R1',models=cards,primary='Wide26',secondary='Mid26',small='Slim26',control='Byte26',schedule='BVI-DVC 19 sources/77 streams fit; 4/25 develop, of which 8 native controls. 16 state channels. One common radix, an exact signed-byte lift and overlapping index windows. No CTC tuning. Verify historical BVI 6/35 then 44 fixed CTC windows, all four versions, six-point alternating decoder CPU against Current, 567 and Joint24 R2.',files={str(u.relative_to(root)):sha(u) for u in files})
 path=pub26/'frozen.json';text=json.dumps(record,indent=2)+'\n'
 if path.exists():assert text==path.read_text()
 else:put(path,text)
 return sha(path)
if __name__=='__main__':print(lock())
