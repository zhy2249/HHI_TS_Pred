from freeze import *
def emit():
 b=root/'compile/B0/source'
 files=sourcehash(b)
 (root/'B0.sha256').write_text(''.join(f'{y}  source/{x}\n'for x,y in sorted(files.items())))
 diff=[]
 for x,p in paths(b):
  a=(repo/'source'/x).read_bytes();v=p.read_bytes()
  if a==v:continue
  diff.extend(difflib.diff_bytes(difflib.unified_diff,a.splitlines(1),v.splitlines(1),fromfile=('a/source/'+str(x)).encode(),tofile=('b/source/'+str(x)).encode()))
 patch=root/'TQ18-B0-original.patch'
 patch.write_bytes(b''.join(diff))
 with tempfile.TemporaryDirectory(dir=root)as t:
  with zipfile.ZipFile(root/'TQ18-source.zip') as z:z.extractall(t)
  subprocess.run(['patch','--batch','-s','-N','-p1','-i',str(patch)],cwd=t,check=True)
  assert sourcehash(P(t)/'source')==files
 print('B0 independent replica',treehash(files),sha(patch))
if __name__=='__main__':emit()
