import zipfile, pathlib as pl,hashlib
P=pl.Path;root=P(__file__).resolve().parent;src=root/'pack/TQ9'
def digest(b):return hashlib.sha256(b).hexdigest()
def bundle(tag,files):
 p=root/('TQ9-'+tag+'.zip')
 with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as f:
  def put(k,b):
   info=zipfile.ZipInfo('TQ9/'+k,(2026,12,21,21,0,0));info.compress_type=zipfile.ZIP_DEFLATED
   f.writestr(info,b)
  m=[]
  for x in sorted(files):
   b=x.read_bytes();k=x.relative_to(src).as_posix()
   if k=='LEAN.md'and tag=='Lean':k='README.md'
   put(k,b);m.append(digest(b)+'  '+k+'\n')
  put('SHA256SUMS',''.join(m).encode())
 with zipfile.ZipFile(p)as f:
  assert f.testzip()==None
  for line in f.read('TQ9/SHA256SUMS').decode().splitlines():
   h,k=line.split('  ',1);assert digest(f.read('TQ9/'+k))==h
  print(p.name,len(f.namelist()),p.stat().st_size)
 return p
l=bundle('Lean',[*list((src/'lab').glob('*.lean')),src/'lab/check.sh',src/'proofs.log',src/'LEAN.md'])
m=bundle('materials',[s for s in src.rglob('*')if s.is_file()and s.suffix not in ('.so','.pyc') and s.name!='lean-test.log'])
(root/'TQ9-SHA256.txt').write_text(''.join(digest(p.read_bytes())+'  '+p.name+'\n'for p in [root/'TQ9.pdf',l,m]))
