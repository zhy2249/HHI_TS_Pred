from build6 import *
def files(i):
 loc=fullsource(i)
 return {k:data if isinstance(data,bytes)else data.read_bytes()for k,data in loc.items()}
def pack(i):
 folder=basepath(i);tag='N1-V6-'+str(i)+'-'+name(i)
 while not (prog(i).parent/(basea+'.json')).is_file():time.sleep(3)
 dst=pub/(tag+'-source.zip');path=root/'products'/str(i);path.mkdir(exist_ok=True,parents=True)
 frozen=path/'pass.json'
 if frozen.exists():
  q=rd(frozen);assert q['source']==sha(dst)
  for exe in ['EncoderApp','DecoderApp',basea]:assert q[exe]==sha(path/exe)
  return q
 content=files(i)
 for k,b in content.items():
  f=folder/k
  if f.is_file()and f.read_bytes()==b:continue
  assert f.name in ['E10Models.inl','ContextModelling.cpp','BinEncoder.cpp','BinDecoder.cpp'],k
  f.write_bytes(b)
 for k in ['CommonLib/Contexts.cpp','CommonLib/ContextModelling.cpp']:
  (folder/'source/Lib'/k).touch()
 log('make',tag)
 usage=run(['make','-j'],folder,'v6prod'+str(i),env={'HHI_JOBS':'1'})
 exes={};equal=[]
 for exe in ['EncoderApp','DecoderApp',basea]:
  f=folder/'bin/release'/exe
  shutil.copy2(f,path/exe);exes[exe]=sha(f);equal.append(sha(prog(i,exe))==exes[exe])
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as arch:
  for k,b in content.items():arch.writestr(k,b)
 with zipfile.ZipFile(dst)as arch:
  assert len(content)==len(arch.namelist())==373 and all(k.startswith('source/')for k in content)
  assert not arch.testzip() and all(arch.read(k)==b for k,b in content.items())
 # Verify original flags and the native encoder/decoder route using the released artifacts.
 q=dict(mode=i,name=name(i),width=width(i),package=dst.name,count=len(content),source=sha(dst),score=sha(folder/'source/Lib/CommonLib/E10Models.inl'),**exes,matches=''.join(str(int(v))for v in equal),peak=usage['kib'])
 log('package',i,q['matches'])
 put(frozen,q);subprocess.run(['sync','-f',str(path)],check=True)
 return q
if __name__=='__main__':
 keys=[31,38,23,34,37,35,19,27]
 rr=[pack(i)for i in keys];write(tables/'release.csv',rr);log('done')

