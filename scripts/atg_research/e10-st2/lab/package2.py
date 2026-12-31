from core import *
import ast
stage=root/'deliver'/'ST2'
docpath=Path('docs/experiments')
def cp(a,t):
 t.parent.mkdir(parents=True,exist_ok=True)
 if not t.exists()or sha(a)!=sha(t):shutil.copyfile(a,t)
def tree(p,dst):
 for f in sorted(p.rglob('*')):
  if f.is_file()and '__pycache__' not in f.parts:
   assert not f.is_symlink(),f
   cp(f,dst/f.relative_to(p))
def source():
 dest=stage/'HHI'
 host=root.parent/'e10-st1/ST1_release/HHI'
 for sub in ['cmake','scripts','tests','thirdparty','cfg','models']:tree(host/sub,dest/sub)
 for x in ('CMakeLists.txt','CMakePresets.json','README.md','Makefile','COPYING'):cp(host/x,dest/x)
 assert len(list((dest/'cfg').rglob('*.cfg')))==10
 assert sha(root/'source.zip')=='13cd6dd1e8d39b5b65e35937daf41d76e05aed0d4ccde8fe9b3a0ed3a81bd21b'
 with zipfile.ZipFile(root/'source.zip')as z:
  for f in z.namelist():
   assert f.startswith('source/') and z.read(f)==(root/'builds/universal'/f).read_bytes()
   cp(proj/f,dest/f)
   assert sha(dest/f)==sha(root/'builds/universal'/f)
 src=[]
 with zipfile.ZipFile(root.parent/'e10-st1/source.zip')as z:
  for f in z.namelist():
   orig=host/f;assert z.read(f)==orig.read_bytes()
   changed=not(dest/f).is_file()or sha(dest/f)!=sha(orig)
   if changed:cp(orig,stage/'ST1_input'/f)
   src.append(dict(path=f,sha256=sha(orig),different=int(changed)))
 (stage/'metadata').mkdir(exist_ok=True)
 write(stage/'metadata/observer_sources.csv',src)
 t=rd(meta/'inputs.json');obs=[]
 for k,d0 in t.items():
  d0['file']='Current/'+k+'.bin';d0['log']='Current/'+k+'.log'
  d0.pop('trace1_bytes',None);d0.pop('trace3_bytes',None)
  q=rd(root/'traces'/k/'ok.json')
  obs.append(dict(case=k,role=d0['role'],origin=d0['sha256'],events_sha=q['digest'],md5_frames=q['md5'],trace_bytes=q['length'],reader=q['trial']['binary']))
 write(stage/'metadata/observations.csv',obs)
 put(stage/'metadata/inputs.json',t)
 for nm in ('train.lst','catalog.csv','freeze.json','planned.sha256'):cp(meta/nm,stage/'metadata'/nm)
 for nm in ['models','ledger']:tree(root/nm,stage/nm)
 cp(root/'plan.md',stage/'plan.md')
def code():
 files='core.py jitter.py features.h snapshot.h odds.h family.h trace.h data.h read.inc writer.inc streams.py fit.cpp replay.cpp engine.py patch.py capture.py train.py ledger.py verify2.py select2.py repro2.py summ.py analyse2.py study2.py book2.py dash.py dashboard.html checkjs.cjs audit2.py native2.py measure.py compile.py batch_identity.py batch_test.py'.split()
 for nm in files:
  s=(lab/nm).read_text()
  if nm=='core.py':
   s=s.replace("stock=root.parent/'e10-st1/HHI'","stock=root/'Collector'")
   s=s[:s.index('m=p/')]+"""m=root
old=root/'inputs'
d=root/'docs/experiments'
"""+s[s.index('codes='):]
  if nm=='summ.py':
   s=s.replace("m/'scripts'","root/'ledger'")
   s=s.replace("return {(t['seq'],int(t['qp']),int(t['mask']),int(t['scope'])):t for k,q in caseindex.items() if q['config']==cfg for t in rows(root/'replay'/k/'points.csv')}","return {(t['seq'],int(t['qp']),int(t['mask']),int(t['scope'])):t for t in rows(tables/'test_bits.csv') if t['cfg']==cfg}")
  if nm=='capture.py':s=s.replace('one(k,2+4*i)','one(k,sorted(os.sched_getaffinity(0))[i%len(os.sched_getaffinity(0))])')
  if nm=='batch_test.py':s=s.replace('Path("/home/zhy/videos")','(Path.home()/"videos")')
  if nm=='streams.py':s=s.replace('Fixed E8 cohorts. Read existing Current streams only. Never run EncoderApp.','NAL byte accounting for the ST2 stream verifier.')
  if nm.endswith('.py'):ast.parse(s)
  put(stage/'lab'/nm,s)
def dtables(done=False):
 for p in tables.glob('*.csv'):
  if p.name!='draft.csv' or not done:cp(p,stage/'tables'/p.name)
def finish():
 dtables(True)
 for p in ['ST2-results.xlsx','ST2.html']:cp(root/p,stage/p)
 cp(root/'ST2.md',stage/'README.md')
 for p in ['st2_results.md','st2_methods.md']:cp(d/'atg_e10_mixed'/p,stage/docpath/'atg_e10_mixed'/p)
 tree(d/'results/atg_e10_mixed/st2',stage/docpath/'results/atg_e10_mixed/st2')
 files={p.relative_to(stage).as_posix():p for p in stage.rglob('*')if p.is_file() and p.name not in ('draft.csv','SHA256SUMS')and '__pycache__'not in p.parts}
 for key,f in files.items():
  assert f.suffix.lower()not in ('.yuv','.bin','.dat','.gz','.zip','.pem','.key','.o','.pyc','.git','.exe','.log','.xlsm','.so','.a') and not {'.git','.codex','lib','bin','build'}&set(f.relative_to(stage).parts),key
  b=f.read_bytes();assert b'/home/zhy'not in b and b'/.codex/'not in b and b'BEGIN RSA PRIVATE KEY'not in b,key
 put(stage/'SHA256SUMS',''.join(sha(f)+'  '+k+'\n'for k,f in sorted(files.items())));files['SHA256SUMS']=stage/'SHA256SUMS'
 path=root/'ST2-package.zip'
 with zipfile.ZipFile(path.with_suffix('.part'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for k,f in sorted(files.items()):
   e=zipfile.ZipInfo('ST2/'+k,(2026,12,26,0,0,0));e.external_attr=0o100644<<16
   z.writestr(e,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
 with zipfile.ZipFile(path.with_suffix('.part'))as z:assert not z.testzip()
 path.with_suffix('.part').replace(path)
 log('package',len(files),path.stat().st_size,sha(path))
if __name__=='__main__':
 if 'base'in sys.argv:source()
 if 'code'in sys.argv:code()
 if 'tables'in sys.argv:dtables()
 if 'final'in sys.argv:finish()
