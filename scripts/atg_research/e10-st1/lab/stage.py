from core import *
import ast
stage=root/'ST1_release'
def sync(f,t):
 t.parent.mkdir(parents=True,exist_ok=True)
 if not t.is_file()or sha(f)!=sha(t):shutil.copyfile(f,t)
def transfer(base,folder,into):
 for f in sorted((base/folder).rglob('*')):
  if '.git'in f.parts or '__pycache__' in f.parts:continue
  if f.is_file():sync(f,into/f.relative_to(base))
def bundle(path,files):
 with zipfile.ZipFile(path.with_suffix('.part'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for name,f in sorted(files.items()):
   assert f.is_file() and not name.startswith('/') and '..'not in Path(name).parts
   ent=zipfile.ZipInfo(name,(2026,12,26,0,0,0));ent.external_attr=0o100644<<16
   z.writestr(ent,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
 with zipfile.ZipFile(path.with_suffix('.part'))as z:assert z.namelist()==sorted(files)and not z.testzip()
 path.with_suffix('.part').replace(path);log('package',path.name,len(files),path.stat().st_size,sha(path))
def source():
 aux=stage/'HHI'
 for name in ('cmake','thirdparty','tests','models'):transfer(proj,name,aux)
 for cf0 in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg','per-class/classC_randomaccess.cfg']+['per-sequence/'+seq+'.cfg' for seq in ('BQMall','Johnny','RaceHorsesC','KristenAndSara','FourPeople','BasketballDrill','PartyScene')]:
  sync(proj/'cfg'/cf0,aux/'cfg'/cf0)
 transfer(stock,'scripts',aux)
 for item in ('CMakeLists.txt','CMakePresets.json','COPYING','Makefile','README.md'):sync(proj/item,aux/item)
 index=[];ss=set()
 with zipfile.ZipFile(p/'e10-mixed/source.zip') as z:
  for entry in z.namelist():
   if entry.endswith('/'):continue
   assert entry.startswith('source/')
   osrc=stock/entry
   assert z.read(entry)==osrc.read_bytes()
   changed=not (proj/entry).exists() or sha(osrc)!=sha(proj/entry)
   if changed:sync(osrc,stage/'M1_input'/entry)
   index.append(dict(path=entry,sha256=sha(osrc),overlay=int(changed)))
   if not entry.endswith('E10Models.inl'):ss.add(entry)
 write(stage/'metadata/m1_files.csv',index)
 ss.update('source/Lib/CommonLib/'+i for i in ['ST1Scoring.inl','ST1Odds.h','ST1Calibration.h'])
 assert len(ss)==326
 for entry in ss:
  assert sha(proj/entry)==sha(root/'builds/clean-H'/entry),entry
  sync(proj/entry,aux/entry)
 # Verify the release tree against every dependency recorded by a clean build.
 absent={f.relative_to(proj).as_posix()for f in (proj/'source').rglob('*') if f.is_file()}-ss
 assert len(absent)==49 and all(y.endswith('.h') and ('Ts' in y or 'tsaudit' in y)for y in absent)
 for mode in ('clean-H','off'):
  top=root/'builds'/mode;orig=str(top.resolve())+'/'
  uses=set()
  for dep in (top/'build').rglob('*.o.d'):
   for nm in dep.read_text().split():
    if nm.startswith(orig+'source/'):
     path=str(Path(nm).resolve().relative_to(top))
     if path.startswith('source/'):uses.add(path)
     else: assert path.startswith('thirdparty/') and sha(top/path)==sha(aux/path)
  assert len(uses)>100 and not uses-ss,sorted(uses-ss)[:9]
  log('deps',mode,len(uses),len(uses-ss))
 for x in ('models','ledger'):transfer(root,x,stage)
 for key in ('plan.md','metadata/allowed.csv','metadata/catalog.csv','metadata/definitions.json','metadata/selection.json','metadata/table_bits.csv','metadata/before_screen.sha256','metadata/train.lst'):
  sync(root/key,stage/key)
 q=rd(meta/'inputs.json')
 for k,v in q.items():
  v['file']='Current/'+k+'.bin';v['log']='Current/'+k+'.log'
  for attr in ('trace1_bytes','trace3_bytes'):v.pop(attr,None)
 put(stage/'metadata/inputs.json',q)
 for item in ('core.py','emit.py','features.py','capture.py','reprice.py','streams.py','train.py','train.cpp','price.cpp','attribution.cpp','trace.h','schema.h','extract.inl','writer.inc','odds.h','cal.h','sim.h','observer_st.py','st_book.py','verify.py','select_st.py','reproduce.py','build_alts.py','audit_st.py','metrics.py','decode.py','bench_st.py','report.py','attribution.py','contexts_st.py'):
  a=(lab/item).read_text()
  if item=='streams.py':
   a='"""NAL and RBSP handling for existing Current streams."""\nimport hashlib,re\nfrom pathlib import Path\n'+a[a.index('def sha('):a.index('def read(prog,')]
  if item=='core.py':a=a[:a.index('m=p/')]+'m=root\n'+a[a.index('codes='):]
  if item=='report.py':a=a.replace("m/'scripts'","root/'ledger'")
  if item=='observer_st.py':a=a.replace('ThreadPoolExecutor(3)','ThreadPoolExecutor(2)')
  if item=='capture.py':a=a.replace('one(k,2+4*i)','one(k,sorted(os.sched_getaffinity(0))[i%len(os.sched_getaffinity(0))])')
  if item.endswith('.py'):ast.parse(a)
  put(stage/'lab'/item,a)
 bundle(root/'source.zip',{u:aux/u for u in ss})
def t0():
 for file in sorted(tables.glob('*.csv')):
  if '.partial'in file.name or file.name in ('pilot.csv',):continue
  sync(file,stage/'tables'/file.name)
def final():
 t0()
 sync(tables/'experiments.csv',stage/'tables/experiments.csv')
 for item,target in [('ST1-results.xlsx','ST1-results.xlsx'),('ST1.md','README.md')]:sync(root/item,stage/target)
 for t in ('st1_results.md','st1_methods.md'):sync(d/'atg_e10_mixed'/t,stage/'docs/experiments/atg_e10_mixed'/t)
 for t in ('allowed.csv','tools.csv','schedule.csv'):sync(meta/t,stage/'docs/experiments/atg_e10_mixed/standalone'/t)
 target=stage/'docs/experiments/results/atg_e10_mixed/st1';target.mkdir(exist_ok=True,parents=True)
 rr=d/'results/atg_e10_mixed/st1'
 sync(rr/'README.md',target/'README.md')
 for file in rr.glob('*.csv'):sync(file,target/file.name)
 sync(meta/'selection.json',target/'selection.json')
 sync(root/'plan.md',target/'plan.md')
 files={str(f.relative_to(stage)):f for f in stage.rglob('*')if f.is_file() and f.name!='SHA256SUMS'and '__pycache__'not in f.parts}
 for n,f in files.items():
  assert f.suffix.lower() not in ('.bin','.yuv','.log','.exe','.so','.git','.xlsm','.gz','.zip','.o','.a','.trace','.raw','.pem','.dat','.pyc','.key'),n
  assert not {'.git','.ssh','.vscode','build','bin','lib'}&set(f.relative_to(stage).parts),n
  assert b'/home/zhy/'not in f.read_bytes()and b'/.codex/'not in f.read_bytes(),n
 put(stage/'SHA256SUMS',''.join(sha(f)+'  '+n+'\n' for n,f in sorted(files.items())))
 files['SHA256SUMS']=stage/'SHA256SUMS'
 bundle(root/'ST1-package.zip',{'ST1/'+n:f for n,f in files.items()})
if __name__=='__main__':
 (stage/'metadata').mkdir(parents=True,exist_ok=True)
 if 'source'in sys.argv:source()
 if 'tables'in sys.argv:t0()
 if 'final'in sys.argv:final()
