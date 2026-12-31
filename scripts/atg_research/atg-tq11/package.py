from pathlib import Path as P
import zipfile as Z,hashlib,os
d=P('pack/TQ11')
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(name,files):
 t=P('TQ11-'+name+'.zip');sums=[]
 with Z.ZipFile(t,'w')as z:
  def put(k,b):
   v=Z.ZipInfo('TQ11/'+k,(2026,12,22,12,5,0));v.compress_type=Z.ZIP_STORED if k.endswith('.npz')else Z.ZIP_DEFLATED
   z.writestr(v,b)
  for f in sorted(files):
   k=f.relative_to(d).as_posix()
   if k=='LEAN.md'and name=='Lean':k='README.md'
   b=f.read_bytes();put(k,b);sums.append(sha(b)+'  '+k+'\n')
  put('SHA256SUMS',''.join(sums).encode())
 with Z.ZipFile(t)as z:
  assert z.testzip()is None
  assert all(f.startswith('TQ11/')and '..'not in f.split('/') and not f.endswith(('.bin','.yuv','.so','.pyc'))for f in z.namelist())
  for row in z.read('TQ11/SHA256SUMS').decode().splitlines():
   s,k=row.split('  ',1);assert sha(z.read('TQ11/'+k))==s
  if name=='Lean':z.extractall('verify')
  print(name,len(z.namelist()),t.stat().st_size,flush=True)
 return t
files=[f for f in d.rglob('*')if f.is_file()and 'cache'not in f.parts and f.suffix not in ('.so','.pyc')and f.name not in ('lean-test.log','stamp.py')]
for f in P('tables').glob('*.csv'):assert f.read_bytes()==(d/f).read_bytes()
for f in P('data').iterdir():assert f.read_bytes()==(d/f).read_bytes()
l=pack('Lean',[d/'LEAN.md',d/'lean.log',d/'lab/check.sh',*list((d/'lab').glob('*.lean'))])
m=pack('models',[f for f in files if f.suffix not in ('.npz','.npy')])
r=pack('materials',files)
P('TQ11-SHA256.txt').write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n'for p in [l,m,r,P('TQ11.pdf')]))
