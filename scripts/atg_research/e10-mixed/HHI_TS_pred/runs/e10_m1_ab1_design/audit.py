from fields import *
def audit():
 part=read(R/'partition.csv');rows=read(R/'catalog.csv');check=read(R/'streams.csv')
 assert len(rows)==16 and len({a['case']for a in rows})==16
 assert Counter(x['role']for x in part)==Counter(fit=32,dev=7,test=16,incomplete_excluded=3)
 tested={x['case']:x for x in rows}
 for x in part:
  if x['role']=='incomplete_excluded':continue
  for y in part:
   if x['seq']==y['seq'] and y['role']!=x['role']and y['role']!='incomplete_excluded':
    assert int(x['start'])+int(x['frames'])<=int(y['start'])or int(y['start'])+int(y['frames'])<=int(x['start'])
  if x['role']=='test':assert x['sha256']==tested[x['case']]['source']
 print('known streams')
 hashes=defaultdict(list)
 for p in X.rglob('*.bin'):
  if not p.is_file() or 'build' in p.parts or 'source'in p.parts:continue
  if p.stat().st_size<=5000000:hashes[sha(p)].append(p.relative_to(X))
 for m in ['ref','old1','old2','prod1','prod2','old3','prod3']:
  a=[i for i in check if i['method']==m]
  print(m,len(a),sum(x['stream']in hashes for x in a),str(hashes.get(a[0]['stream']))[:86])
  assert len(a)==16 and all(x['rec']==next(i['rec']for i in check if i['case']==x['case']and i['method']=='ref')for x in a)
 assert all(next(x['stream']for x in check if x['case']==k and x['method']=='old2')==next(x['stream']for x in check if x['case']==k and x['method']=='prod2')for k in tested)
 for cfg in ['LB','RA']:
  y=[u for u in part if u['config']==cfg and u['role']=='fit'];print(cfg,len(y),sum(int(u['frames'])for u in y))
 for m in [1,3]:
  data=[s.split()for s in (X/f'm{m}.lst').read_text().splitlines()]
  used={u['case']:u for u in part if u['role'] in ['fit','dev']}
  assert set(used)=={j[2]for j in data} and len(used)==len(data)
  for cfg,role,n,path in data:
   a=used[n];assert [a['role'],a['config']]==[role,cfg]
   if Path(path).stat().st_size!=int(a[f'trace{m}_bytes']):print('mismatch',m,n)
  print(m,'records',len(data))
if __name__=='__main__':audit()
def checkanchors():
 lookup={x.split()[1]:Path(x.split()[3])/'input.bin'for x in (P/'e10-additive/HHI_TS_pred/runs/e10_add/files.txt').read_text().splitlines()}
 anchors=[]
 for rec in read(R/'catalog.csv'):
  key=rec['case']
  if rec['anchor']=='legacy':file=lookup[key]
  elif rec['anchor']=='RA_reference':
   home=Path.home()/'.codex/worktrees/ts-r85/HHI_TS_pred/runs/ts_r85/points'/key/'reference'
   file=home/json.loads((home/'ok.json').read_text())['attempt']/'stream.bin'
  elif rec['anchor']=='readOnlyCurrent':file=P/'atg-dq8-closed/HHI_TS_pred/runs/atg_dq8_closed/round/Current/RA_Johnny_s64_f33_q22/stream.bin'
  else:file=X/'anchors'/key/'stream.bin'
  assert file.is_file()and sha(file)==rec['source'],file
  for tag in ['prod1','prod2','prod3','old1','old3']:
   row=next(x for x in read(R/'streams.csv')if x['case']==key and x['method']==tag)
   assert sha(X/'tapes'/(tag+'_Original')/key/'test.bin')==row['stream']
  anchors.append(key)
 print('anchors',len(anchors),'candidates',len(anchors)*5)
if __name__=='__main__':checkanchors()
