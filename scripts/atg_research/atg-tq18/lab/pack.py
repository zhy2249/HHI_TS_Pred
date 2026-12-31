from freeze import *
def pack(final=False):
 z=root/('TQ18-engineering.zip'if final else'TQ18-precheck.zip');host=repo
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as f:
  def add(p,ref=None):
   assert not p.is_symlink()
   assert p.suffix.lower() not in ['.yuv','.bin','.pyc','.key','.pem','.crt','.p12','.pfx','.log','.so','.dll','.exe','.o']
   assert not any(x in p.parts for x in ('.git','keystore','__pycache__'))
   f.write(p,ref or p.relative_to(root))
  for k in ['cfg/encoder_intra_nx2High.cfg','cfg/encoder_lowdelay_nx2High.cfg','cfg/encoder_randomaccess_nx2High.cfg','cfg/per-sequence/RaceHorsesC.cfg','cfg/per-sequence/FourPeople.cfg','scripts/batch_identity.py','scripts/batch_test.py','CMakeLists.txt','CMakePresets.json','Makefile','README.md','COPYING']:add(host/k)
  for k in ['cmake','thirdparty','models','source']:
   for _,p in paths(host/k):add(p)
  for x in ['TQ18-vs-Current.patch','TQ18-B0-original.patch','TQ18.sha256','Current.sha256','B0.sha256']:add(root/x)
  for file in 'rebuild.sh short.sh codecheck.cpp codecheck.sh verify_inputs.py proof.py smoketest.sh runner.py long.py paired.py follow.py next_stage.py progress.py results.py smoke.py check.py bench.py same.py analysis.py variability.py portable.py'.split():add(root/'lab'/file)
  for file in 'xlsm_table_fill ts_fixed_analyze ts_fixed_workbook_analysis ts_predictor_naming ts_results_ledger'.split():add(P(os.environ['U'])/'scripts'/(file+'.py'),'ledger/'+file+'.py')
  if final:
   add(root/'USAGE.md','README.md')
   for p in (P(os.environ['S'])/'atg_tq18').glob('*.md'):add(p,'docs/experiments/atg_tq18/'+p.name)
   for p in (P(os.environ['S'])/'results/atg_tq18').glob('*'):
    if p.is_file():
     if p.suffix=='.csv':add(p,'reference/'+p.name)
     elif p.suffix=='.md':add(p,'docs/experiments/results/atg_tq18/'+p.name)
   for p in sorted((root/'tables').glob('*.csv')):
    if 'reference/'+p.name not in f.namelist():add(p,'reference/'+p.name)
 with tempfile.TemporaryDirectory(dir=root)as t,zipfile.ZipFile(z)as f:
  a=P(t);assert len(f.namelist())==len(set(f.namelist()))
  f.extractall(t);assert sourcehash(a/'HHI/source')==sourcehash(host/'source')
  subprocess.run(['cmake','-S','HHI','-B','cfgtest','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],cwd=a,check=True,stdout=subprocess.DEVNULL)
  subprocess.run([sys.executable,'-B','-c','import results;results.led.self_test()'],cwd=a/'lab',check=True)
  if final:subprocess.run([sys.executable,'-B','lab/portable.py'],cwd=a,check=True)
 print(z.name,z.stat().st_size,sha(z))
if __name__=='__main__':pack('final'in sys.argv)
