from twentyfive import *
def lock():
 assert sha(pub24/'readers.json')=='b2fa8dd8978772566545fb1cfa0c38983b9bed1cf5a8a0b4268fb4e70d8a561a'
 assert len({z['seq']for z in co.values()})==29 and all(len({r['part']for r in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 for part,n,clips in [('train',77,19),('select',25,4),('check',35,6)]:
  ids={k for k,u in co.items()if u['part']==part}
  assert len(ids)==n and len({co[i]['seq']for i in ids})==clips
  if part=='check':continue
  d=[{r['i']:r['digest']for r in tab25(k+'_'+part)}for k in ('bank','sample','stem')]
  assert set(d[0])==ids and d[0]==d[1]==d[2]
 dev={q['i'] for q in tab25('stem_select')}
 cards=tab25('cards');assert [c['name']for c in cards]==['Keep25','Entry25','Side25','Path25']
 files=[root/'SIR-D6-v3.md',pub24/'frozen.json',pub24/'readers.json',t/'cohort.csv',lab21/'Contributions21.inl',work21/'signs.data',work16/'Z4.data',w7/'Edge4.int',work8/'Proj4.dat',work24/'Joint24.bin',work24/'Joint24.bin.pulse',lab24/'joined24.hpp',work25/'Stage25Bin.cpp',lab24/'joined24.cpp',root/'path2/work/StageBin.cpp']
 for suffix in ('*.stem','*.i16','*.moment'):files.extend(sorted(work25.glob(suffix)))
 files.extend(lab25/f for f in 'model25.hpp coordinates.hpp readout25.cpp replay25.cpp pack25.py make25.py emit25.py bvi25.py audit25.py code25.py train25.cpp train25.hpp stem25.cpp stem25.hpp stem25.py adaptive25.py law25.py close25.cpp chart25.cpp chart25.hpp'.split())
 files.extend(tb25/(k+'.csv')for k in 'packed cards pre audit loop loop_summary law feedback stem_train stem_select bank_train bank_select sample_train sample_select phase_address_select'.split())
 pre=tab25('pre')
 assert len(pre)==32 and sum(int(q['frames'])for q in pre)==784
 for z in cards:
  header=work25/z['model']
  assert z['digest']==sha(header)and int(z['fixed'])==46468+int(z['prog'])-int(z['removed'])
  files.append(header)
  vals={r['i']:r for r in tab25('packed')if r['label']==z['name']}
  actual=[r for r in tab25('audit')if r['label']==z['name']]
  assert {r['i']for r in actual}==set(vals)==dev and len(actual)==25
  early=[v for v in pre if v['label']==z['name']]
  assert len(early)==8 and all(all(vals[r['i']][k]==r[k]for k in ('digest','payload'))for r in early+actual)
  assert all(sha(work25/z['name']/('Read'+z['name']))==v['app']for v in early)
 record=dict(identity='SIR-D6-25-R1',models=cards,primary='Path25',secondary='Side25',small='Entry25',control='Keep25',schedule='BVI-DVC 19 sources/77 flows fit; 4/25 develop incl. 8 native controls. Keep25 reuses only the first response, Entry25 removes suffix feedback, Side25 and Path25 close once. No CTC tuning. Verify historical BVI 6/35 then 44 fixed CTC windows, all four versions including the control, six-point alternating decoder CPU against Current, 567 and Joint24 R2.',files={str(u.relative_to(root)):sha(u) for u in files})
 path=pub25/'frozen.json';text=json.dumps(record,indent=2)+'\n'
 if path.exists():assert text==path.read_text()
 else:put(path,text)
 return sha(path)
if __name__=='__main__':print(lock())
