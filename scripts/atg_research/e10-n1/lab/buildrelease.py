from details import *
import zipfile
cm=proj/'source/Lib/CommonLib'
def source():
 zipped=pub/'N1-R2-source.zip'
 def fix(file,froms,to):
  t=file.read_text()
  if froms in t:put(file,t.replace(froms,to))
 fix(cm/'TypeDef.h','// N1-R1: 0 = retrained Current.','// N1-R2: 0 = retrained Current.')
 v=rd(meta/'freeze.json')
 for n,key in [('N1Tables.inl','tables'),('N1Engine.inl','inputs'),('N1Refs.inl','context'),('N1Score.h','form')]:assert sha(cm/n)==v[key]
 items=[f for f in (proj/'source').rglob('*') if f.is_file()]
 elected=sorted(p.relative_to(proj) for p in items)
 for f in elected:
  assert not f.name.endswith(('.o','.a','.exe','.cmd','.log','.pyc','.dat','.yuv'))
  assert (proj/f).stat().st_size<45*(1<<20)
 with zipfile.ZipFile(zipped,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for f in elected:z.write(proj/f,f.as_posix())
 with zipfile.ZipFile(zipped)as z:
  assert z.testzip()==None and z.namelist()==[f.as_posix()for f in elected]
  for f in elected:assert sha(proj/f)==hashlib.sha256(z.read(f.as_posix())).hexdigest()
  assert not any('0x6e00' in z.read(f.as_posix()).decode(errors='ignore') for f in elected if f.name in ['VLCReader.cpp','VLCWriter.cpp'])
 versions=[('Current','MA1 independent original',ab/'bin/Current'),('N1-R2','0x6F01..20',root/'bvi'),('N1-R1','0x6E01..20',root/'prior'),('N1-off','0',root/'off')]
 entries=[]
 for n,identity,path in versions:
  for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp','replay_n1'):
   file=path/app
   if file.is_file():entries.append(dict(version=n,identity=identity,artifact=app,sha256=sha(file)))
 for n,identity,file in [('N1-R2','source',zipped),('N1-R2','make',proj/'Makefile'),('N1-R2','tables',cm/'N1Tables.inl'),('N1-R1','tables',root/'prior/N1Tables.inl'),('training','observer',root/'bin/Observer'),('N1-R2','training',root/'bin/fitb'),('N1-R1','training',root/'bin/fit'),('N1-R2','BD',root/'ledger/ts_results_ledger.py')]:
  entries.append(dict(version=n,identity=identity,artifact=file.name,sha256=sha(file)))
 write(tables/'programs.csv',entries)
 print(len(elected),sha(zipped))
if __name__=='__main__':source()
