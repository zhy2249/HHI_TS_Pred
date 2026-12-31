from config import *
import ast
stage=root/'delivery/MA1'
docroot=Path('docs/experiments')
def copy(f,t):
 t.parent.mkdir(parents=True,exist_ok=True)
 if not t.exists()or sha(f)!=sha(t):shutil.copyfile(f,t)
def tree(orig,dst):
 for f in sorted(orig.rglob('*')):
  if f.is_file()and '__pycache__'not in f.parts:
   assert not f.is_symlink()
   copy(f,dst/f.relative_to(orig))
def base():
 host=s1/'ST1_release/HHI'
 for sub in ['models','cfg','cmake','scripts','thirdparty','tests']:tree(host/sub,stage/'HHI'/sub)
 for name in ('COPYING','CMakeLists.txt','CMakePresets.json','Makefile','README.md'):copy(host/name,stage/'HHI'/name)
 assert len(list((stage/'HHI/cfg').rglob('*.cfg')))==10
 assert sha(root/'source.zip')=='8152f2b426f9921112eb6bb25696c4881b9c479178932fa4f7a2eda05ac0d908'
 (stage/'metadata').mkdir(exist_ok=True)
 index=[]
 with zipfile.ZipFile(m1)as prev,zipfile.ZipFile(root/'source.zip')as out:
  assert prev.namelist()==out.namelist()
  for n in out.namelist():
   if n.endswith('/'):continue
   x=prev.read(n);y=out.read(n);changed=x!=y
   assert (proj/n).read_bytes()==y and (root/'builds/3'/n).read_bytes()==y,n
   copy(proj/n,stage/'HHI'/n)
   if changed:
    f=stage/'M1_original'/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(x)
   index.append(dict(file=n,input_sha=hashlib.sha256(x).hexdigest(),output_sha=hashlib.sha256(y).hexdigest(),changed=int(changed)))
 assert len(index)==324 and sum(x['changed']for x in index)==6
 write(stage/'metadata/source_index.csv',index)
 for sub in ['models','ledger']:tree(root/sub,stage/sub)
 for f in sorted(meta.iterdir()):
  if f.name not in ('inputs.json','archived.csv'):copy(f,stage/'metadata'/f.name)
 data=rd(meta/'inputs.json')
 for k,t in data.items():
  t['file']='Current/'+k+'.bin';t['log']='Current/'+k+'.log'
 put(stage/'metadata/inputs.json',data)
 copy(root/'plan.md',stage/'plan.md')
def code():
 keep='core.py verify_ma.py select_ma.py reproduce_ma.py config.py make_ma.py front.py analysis_ma.py clocks.py prices.py train_edits.py train_ma.py fit_ma.py replay_ma.cpp fit_ma.cpp ma_cost.inc ma_solver.inc Zero.cpp Zero.h ZeroLayout.inc Model.cpp Model.h Trace.cpp Trace.h Training.cpp Training.h Format.h E10ModelWeights.inl E10ModelFingerprint.h E10Probability.h family.h streams.py writer.inc read.inc gcc.cmd build.py audit_ma.py alts.py mix.py clock_ma.py native.py batch_test.py batch_identity.py restore.py dash_ma.py dashboard.html check.cjs book_ma.py guard.py'.split()
 for nm in keep:
  if nm=='train_ma.py':continue
  v=(lab/nm).read_text()
  if nm=='core.py':
   v=v[:v.index("stock=root.parent")]+"stock=root/'observations'; tables=root/'tables';meta=root/'metadata'\nmeta.mkdir(exist_ok=True)\np=root.parent\nm=root\nold=root/'inputs'\nd=root/'docs/experiments'\n"+v[v.index('codes=['):]
  if nm=='batch_test.py':v=v.replace('Path("/home/zhy/videos")','(Path.home()/"videos")')
  if nm.endswith('.py'):ast.parse(v)
  put(stage/'lab'/nm,v)
def records(timed):
 for v in sorted(tables.glob('*.csv')):
  if v.name.endswith('_rd.csv')or v.name in ['timing.csv']and not timed:continue
  copy(v,stage/'tables'/v.name)
def finish():
 records(True);code()
 for f in ['MA1-results.xlsx','MA1.html']:copy(root/f,stage/f)
 copy(root/'MA1.md',stage/'README.md')
 for f in ['ma1_results.md','ma1_methods.md']:copy(d/'atg_e10_mixed'/f,stage/docroot/'atg_e10_mixed'/f)
 copy(meta/'table_bits.csv',stage/docroot/'atg_e10_mixed/ablation/table_bits.csv')
 tree(d/'results/atg_e10_mixed/ma1',stage/docroot/'results/atg_e10_mixed/ma1')
 files={str(f.relative_to(stage)):f for f in stage.rglob('*')if f.is_file() and f.name!='SHA256SUMS'and '__pycache__'not in f.parts}
 for n,f in files.items():
  assert f.suffix.lower()not in ('.bin','.cmt','.yuv','.log','.tmp','.key','.pem','.dat','.tar','.zip','.gz','.so','.pyc','.o','.a','.xlsm','.exe') and not set(f.relative_to(stage).parts)&{'.git','__pycache__','.codex','build','lib','bin'},n
  data=f.read_bytes()
  assert b'/home/zhy'not in data and b'/.codex/'not in data and b'BEGIN RSA PRIVATE'not in data,n
 put(stage/'SHA256SUMS',''.join(sha(f)+'  '+n+'\n'for n,f in sorted(files.items())))
 files['SHA256SUMS']=stage/'SHA256SUMS'
 file=root/'MA1-package.zip'
 with zipfile.ZipFile(file.with_suffix('.part'),'w')as out:
  for k,f in sorted(files.items()):
   e=zipfile.ZipInfo('MA1/'+k,(2026,12,26,0,0,0));e.external_attr=0o100644<<16
   out.writestr(e,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
 with zipfile.ZipFile(file.with_suffix('.part'))as out:assert not out.testzip()
 file.with_suffix('.part').replace(file);log('delivery',file.name,len(files),file.stat().st_size,sha(file))
if __name__=='__main__':
 if 'base'in sys.argv:base()
 if 'code'in sys.argv:code()
 if 'records'in sys.argv:records(False)
 if 'finish'in sys.argv:finish()
