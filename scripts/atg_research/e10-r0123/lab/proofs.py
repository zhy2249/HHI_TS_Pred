from dashboard import *
study=root/'study'
from validate import exe,title
def gather_provenance():
 binaries=[]
 def entry(f,scope,tech):
  assert f.is_file(),str(f)
  binaries.append(dict(variant=scope,object=tech,name=f.name,bytes=f.stat().st_size,sha256=sha(f)))
 for z,g in [('Current',0),('off',0),*[(z,g)for z in full_names0 for g in gs]]:
  for app in ['DecoderApp','EncoderApp']:
   if z=='off' and app!='DecoderApp':continue
   f=exe(z,g,app)
   if f.is_file():entry(f,z+('_G'+str(g)if g else''),app)
 for key,fn in [('R2-R3-NT','DecoderApp'),('R2-R3-NT','DecoderAnalyserApp'),('R2','E27'),('R3','E37'),('NT','E47'),('Open','Observer'),('Open','Audit'),('Open','integer'),('Fixed','compress'),('Fixed','struct_train')]:
  entry(root/'bin'/fn,key,fn)
 for name0 in ('DecoderApp','EncoderApp','DecoderAnalyserApp'):entry(root/'light'/name0,'R3-only',name0)
 entry(ab/'bin/replay_ma','R0/R1/H','replay_ma')
 entry(root/'ledger/ts_results_ledger.py','metrics','ts_results_ledger.py')
 for src in sorted(pub.glob('*source.zip')):entry(src,'source',src.name)
 for src in ['ERFields.h','ERForest.inl','ERLite.inl','ERScorer.inl','EROdds.h','ERCollect.h']:entry(proj/'source/Lib/CommonLib'/src,'Open',src)
 write(tables/'programs.csv',binaries)
 changes=[]
 for nm in ['R1','R2-R3','R3-only']:
  with zipfile.ZipFile(pub/f'ER1-{nm}-source.zip')as z:
   assert not z.testzip()and all(q.startswith('source/')for q in z.namelist())
   for k in z.namelist():
    old=root/'m1'/k;before=sha(old)if old.is_file()else''
    now=hashlib.sha256(z.read(k)).hexdigest()
    if before!=now:changes.append(dict(model=nm,path=k,before=before,after=now))
 write(tables/'changes.csv',changes)
 a=[]
 for g in (1,2,3):
  for k in cat:
   t=root/'work'/f'R1_{g}'/k
   trc=ab/'traces'/str(g)/(k+'.cmt')
   ref=s2/'traces'/k/'events.dat'
   assert f"verified {cat[k]['frames']} frames 25 profiles"in(t/'measure.log').read_text()
   a.append(dict(group=g,case=k,kind='fixed',source=cat[k]['source'],trace=rd(ref.parent/'ok.json')['digest'],observed=rd(trc.with_suffix('.json'))['hash'],frames=cat[k]['frames'],arms=24,raw='exact',inverse='pass'))
 for k in cat:
  q=rd(root/'open'/k/'ok.json');assert q['id']['raw']==cat[k]['source']
  a.append(dict(group=0,case=k,kind='open',source=q['id']['raw'],trace=q['id']['trace'],observed=q['scores'],frames=q['frames'],arms=21,raw='exact',inverse='pass'))
 write(tables/'audit.csv',a)
 aa=[]
 for k in range(14):
  z=rd(study/str(k)/'freeze.json')
  for key in ('NT','R2','R3'):
   assert sha(study/str(k)/(key+'.json'))==z[key]
 for group in gs:
  for name0 in ('legacy','bvi'):
   model=root/'models'/f'{name0}{group}.inl'
   for r in rows(model.with_suffix('.inl.csv')):
    aa.append(dict(corpus=name0,group=group,**r))
 write(tables/'struct_banks.csv',aa)
 v=read('verified')+read('open_sha')
 checks=[]
 for q in v:
  if q['recon']:checks.append(q)
  assert q['status']=='0' and q['verified']==cat[q['case']]['frames']
 write(tables/'recon.csv',checks)
 sizes=[]
 for q in binaries:
  if q['object']!='DecoderApp' or q['variant']in ('off',):continue
  if q['variant']=='R3-only':f=root/'light/DecoderApp'
  elif q['variant']=='R2-R3-NT':f=root/'bin/DecoderApp'
  elif q['variant']=='Current':f=exe('Current',0)
  else:f=exe(q['variant'].split('_')[0],int(q['variant'][-1]))
  line=subprocess.check_output(['size',f]).decode().splitlines()[1].split()
  sizes.append(dict(version=q['variant'],file_B=q['bytes'],text_B=line[0],data_B=line[1],bss_B=line[2]))
 write(tables/'size.csv',sizes)
 log('records',len(checks),len(v),len(binaries),len(changes))
if __name__=='__main__':gather_provenance()
