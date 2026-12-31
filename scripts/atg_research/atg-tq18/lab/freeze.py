from runner import *
import zipfile,hashlib,os,difflib,tempfile
def paths(folder):
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  assert not p.is_symlink()
  rel=p.relative_to(folder)
  if rel==P('Lib/CommonLib/version.h'):continue
  assert rel.suffix not in ['.key','.pem','.bin','.yuv','.o','.exe','.so','.a','.log','.pyc']
  assert not any(w in rel.parts for w in ('.git','__pycache__'))
  yield rel,p
def sourcehash(folder):
 return {str(r):sha(p)for r,p in paths(folder)}
def treehash(mp):
 return hashlib.sha256(''.join(f'{y}  source/{x}\n'for x,y in sorted(mp.items())).encode()).hexdigest()
def main():
 old,new=root/'Current/source',repo/'source'
 a,b=sourcehash(old),sourcehash(new)
 assert not(a.keys()-b.keys())
 diff=[];changes=[]
 for x in sorted(b):
  if a.get(x)==b[x]:continue
  v=(new/x).read_bytes()
  u=(old/x).read_bytes() if x in a else b''
  delta=list(difflib.diff_bytes(difflib.unified_diff,u.splitlines(1),v.splitlines(1),fromfile=('a/source/'+x if u else '/dev/null').encode(),tofile=('b/source/'+x).encode()))
  changes.append(dict(file='source/'+x,base=a.get(x,''),candidate=b[x],added=sum(z.startswith(b'+')for z in delta[2:]),deleted=sum(z.startswith(b'-')for z in delta[2:])))
  diff+=delta
 patch=root/'TQ18-vs-Current.patch'
 patch.write_bytes(b''.join(diff));write(root/'tables/source_change.csv',changes)
 for m,db in [('Current',a),('TQ18',b)]:
  (root/(m+'.sha256')).write_text(''.join(f'{y}  source/{x}\n'for x,y in sorted(db.items())))
  print(m,len(db),treehash(db))
 z=root/'TQ18-source.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as f:
  for k in b:f.write(new/k,'source/'+k)
 with tempfile.TemporaryDirectory(dir=root)as t:
  with zipfile.ZipFile(z)as f:f.extractall(t)
  assert sourcehash(P(t)/'source')==b
  for flag,target in [('-R',a),('-N',b)]:
   st=subprocess.run(['patch',flag,'--batch','-s','-p1','-i',str(patch)],cwd=t)
   st.check_returncode()
   assert sourcehash(P(t)/'source')==target
 print('verified reversible patch',len(changes),sha(patch),sha(z))
 if 'S' in os.environ:
  assert sourcehash(P(os.environ['U'])/'source')==a
 for m,mode in [('off',0),('B0',1),('D0',2)]:
  folder=root/'compile'/m/'source'
  v=sourcehash(folder)
  for k in v:
   if k.endswith('/TypeDef.h'):
    v[k]=hashlib.sha256((folder/k).read_bytes().replace(b'#define JVET_BJUT_TQ18 '+str(mode).encode()+b'\n',b'#define JVET_BJUT_TQ18 0\n')).hexdigest()
  print(m,'deltas',sorted(x for x in set(v)|set(b) if v.get(x)!=b.get(x)))
 bins=[]
 for m,src in [('Current',old),('off',root/'compile/off/source'),('B0',root/'compile/B0/source'),('D0',root/'compile/D0/source')]:
  h=treehash(sourcehash(src))
  for codec in ['Encoder','Decoder']:
   app=exe(m,codec)
   bins.append(dict(version=m,program=app.name,SHA256=sha(app),size=app.stat().st_size,tree=h))
 write(root/'tables/binaries.csv',bins)
if __name__=='__main__':main()
