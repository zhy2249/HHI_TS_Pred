import zipfile as z,hashlib
from pathlib import Path as P
d=P('pack/TQ10')
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(name,files):
 path=P('TQ10-'+name+'.zip')
 with z.ZipFile(path,'w',compression=z.ZIP_DEFLATED)as f:
  def put(n,b):
   j=z.ZipInfo('TQ10/'+n,(2026,12,22,10,0,0));j.compress_type=z.ZIP_DEFLATED
   f.writestr(j,b)
  sums=[]
  for p in sorted(files):
   k=p.relative_to(d).as_posix();buf=p.read_bytes()
   if k=='LEAN.md' and name=='Lean':k='README.md'
   put(k,buf);sums.append(sha(buf)+'  '+k+'\n')
  put('SHA256SUMS',''.join(sums).encode())
 with z.ZipFile(path)as f:
  assert f.testzip()is None
  assert all(n.startswith('TQ10/')and '..'not in n.split('/')and not n.endswith(('.bin','.yuv','.so','.pyc'))for n in f.namelist())
  f.extractall(P('audit')/name)
  print(str(path),len(f.namelist()),path.stat().st_size)
 return path
a=pack('Lean',[*list((d/'lab').glob('*.lean')),d/'lab/check.sh',d/'LEAN.md',d/'lean.log'])
b=pack('materials',[x for x in d.rglob('*') if x.is_file()and 'cache'not in x.parts and x.suffix not in ('.so','.pyc')and x.name!='lean-test.log'])
P('TQ10-SHA256.txt').write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n' for p in [a,b,P('TQ10.pdf')]))
