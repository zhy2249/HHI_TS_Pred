from source6 import *
from pathlib import Path
def basezip():
 return root/'38P.zip'if(root/'38P.zip').exists()else v5/'release/N1-V5-38-source.zip'
def diff(i):
 assert i in selected()
 a={'source/'+n:v.encode()for n,v in basefiles(bool(width(i))).items()}
 a['source/Lib/CommonLib/E10Models.inl']=compile_source(i,banks(i)).encode()
 a['source/Lib/CommonLib/ContextModelling.cpp']=armfront(i).encode()
 for enc,fn in [(True,'EncoderLib/BinEncoder.cpp'),(False,'DecoderLib/BinDecoder.cpp')]:
  a['source/Lib/'+fn]=binunit(enc,bool(mask(i)&16)).encode()
 return a
def render(i,path):
 if i not in selected():raise ValueError(i)
 z=basezip();assert sha(z)=='71115dc4ad5a0dc52d6b23c02a0a0ad5251314ac1c6f7bc323f4f441e720a118'
 path=Path(path);subs=diff(i)
 with zipfile.ZipFile(z)as base,zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=3)as output:
  assert set(subs)<=set(base.namelist()) and len(base.namelist())==373
  for k in sorted(base.namelist()):
   assert k.startswith('source/')and '..' not in k
   output.writestr(k,subs[k] if k in subs else base.read(k))
 print('mode',i,name(i),hex(version(i)),path,sha(path))
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('python3 -B lab/export6.py MODE OUTPUT.zip')
 render(int(sys.argv[1]),sys.argv[2])
