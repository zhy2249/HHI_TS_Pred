from shared import *
import tempfile
def output():
 kit=pub/'NX-R1-kit.zip'
 files=[]
 def add(p,s=None):files.append((p,s or p.name))
 add(pub/'NX-R1-source.zip')
 add(proj/'Makefile')
 add(lab/'check_package.py')
 add(report/'kit.md','README.md')
 add(report/'method.md')
 add(report/'results.md')
 for cf0 in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg','per-sequence/BQMall.cfg','per-sequence/Johnny.cfg']:
  add(proj/'cfg'/cf0,'cfg/'+cf0)
 for p0 in sorted((root/'models').glob('*.txt')):add(p0,'models/'+p0.name)
 for p0 in sorted((root/'ledger').glob('*.py')):add(p0,'ledger/'+p0.name)
 for s in ['fit.cpp','nx.py','replay.cpp','core.py','observer.py','capture.py','measure.py','rd.py','diagnose.py','meter.py','price.py','family.h','pack.py','streams.py','writer.inc','read.inc','variants.py','batch_test.py','batch_identity.py','native.py','check_input.cpp']:
  add(lab/s,'lab/'+s)
 for s in ['freeze.json','catalog.csv',*[f'train{g}.lst'for g in order]]:add(meta/s,'metadata/'+s)
 for key in ['points','summary','curves','qp','qp_mean','clock_summary','clock_points','clock_rounds','clock_jitter','timings','schedule','effects','selected','direct','direct_curves','symbols','resources','pairs','programs','sources','models','overview','trace','native','work','banks','fields','bvi_sources','training','fit_count','audit','recon','reject','pop','catalog_models']:
  add(tables/(key+'.csv'),'tables/'+key+'.csv')
 with zipfile.ZipFile(kit,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for f,s in files:z.write(f,s)
  for nm in ['bvi','inputs']:
   d0=rd(meta/(nm+'.json'))
   for key,t in d0.items():
    t['log']='archive/'+key+'/enc.log';t['file']='archive/'+key+'/input.bin'
   z.writestr('metadata/'+nm+'.json',json.dumps(d0,ensure_ascii=False))
 with zipfile.ZipFile(kit)as z:
  assert len(z.namelist())==len(set(z.namelist()))and not z.testzip()
  with tempfile.TemporaryDirectory(dir=root/'log')as tmp:
   z.extractall(tmp)
   subprocess.run([sys.executable,'-B','check_package.py'],cwd=tmp,check=True)
   if not (Path(tmp)/'HHI').exists():
    with zipfile.ZipFile(Path(tmp)/'NX-R1-source.zip')as src:src.extractall(Path(tmp)/'HHI')
    (Path(tmp)/'bin').mkdir()
    shutil.copy(root/'bin/fit',Path(tmp)/'bin/fit')
    subprocess.run([sys.executable,'-B','lab/nx.py'],cwd=tmp,check=True)
    assert sha(Path(tmp)/'HHI/source/Lib/CommonLib/NXForest.inl')==sha(cm/'NXForest.inl')
 print('kit OK',kit.stat().st_size,sha(kit))
if __name__=='__main__':output()
