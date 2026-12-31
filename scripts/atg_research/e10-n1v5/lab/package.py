from kernel import *
def clean(g,shape):
 path=(root/'work'/f'layout{g}_{shape}')if shape else bin0/str(g)
 x=(path/'E10Models.inl').read_text()
 assert x==(compact(g,shape)if shape else compile_source(g,entry(g)))
 put(cm/'E10Models.inl',x);(cm/'Contexts.cpp').touch()
 dest=bin0/(f'{g}C'if shape else f'{g}P')
 dest.mkdir(exist_ok=True)
 q=run(['make','-j'],proj,f'pack{g}_{shape}',env={'HHI_JOBS':'3'})
 dig={}
 for exe in ['DecoderApp','EncoderApp','DecoderAnalyserApp']:
  binary=proj/'bin/release'/exe
  dig[exe]=sha(binary);shutil.copy2(binary,dest/exe)
  if not shape:log(g,exe,'identical link',dig[exe]==sha(path/exe))
 archive=pub/('N1-V5-'+str(g)+('C'if shape else'')+'-source.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for f in sorted((proj/'source').rglob('*')):
   if f.is_file():z.write(f,f.relative_to(proj).as_posix())
 with zipfile.ZipFile(archive)as z:
  assert not z.testzip()and all(f.startswith('source/')for f in z.namelist())
  for k in z.namelist():assert hashlib.sha256(z.read(k)).hexdigest()==sha(proj/k)
  count=len(z.namelist())
 record=dict(mode=g,layout=shape,dir=dest.name,package=archive.name,count=count,src=sha(archive),score=sha(cm/'E10Models.inl'),**dig)
 put(meta/(dest.name+'.json'),record)
 log('pack',g,shape,count,archive.stat().st_size)
 return record
if __name__=='__main__':
 r=[clean(g,j)for g,j in [(45,0),(45,3),(38,0),(38,3)]]
 write(tables/'release.csv',r)

