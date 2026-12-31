from pathlib import Path as P
import hashlib,os,zipfile
root=P(__file__).resolve().parents[1];d=root/'data';archive=P(os.environ['H'])/'TQ13-materials.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='910b254a0b99d8d4b1bc377327547fe5ae634ffa9efa89e8da81ff293062a17f'
with zipfile.ZipFile(archive)as z:
 hashes={k:h for h,k in (line.split('  ')for line in z.read('TQ13/SHA256SUMS').decode().splitlines())}
 for name in hashes:
  if name.startswith('data/') and (P(name).name in ['inputs_q.csv','costs.csv','inputs.csv','points.csv','sources.csv','evidence.npz','cosine.npz','exact.npy','signs.csv']or P(name).name.startswith(('q','s1','s2','s3','s6','s7','s8','s9','audit','epq','wide','orbit'))):pass
  elif name not in ['lab/base.py','lab/array13.py','lab/dataset.py','lab/stamp.py']:continue
  else:pass
  b=z.read('TQ13/'+name);assert hashlib.sha256(b).hexdigest()==hashes[name];(root/name).write_bytes(b)
