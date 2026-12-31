import os,csv,hashlib,zipfile,shutil
from pathlib import Path as P
import numpy as np
rt=P(__file__).resolve().parents[1]
old=P(os.getenv('T8',rt.parent/'atg-tq8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=old/'TQ8-materials.zip'
assert digest(p)=='530e4cf31c2cb8539f3c1e014fe620ef11a451906da0cfe26a23a727ec03ee0d'
m={s.split('  ')[1]:s.split('  ')[0] for s in zipfile.ZipFile(p).read('TQ8/SHA256SUMS').decode().splitlines()}
(rt/'data').mkdir(exist_ok=True)
for k in ['cosine.npz','evidence.npz','tables/points.csv','tables/sources.csv','tables/inputs_q.csv','tables/long_coverage.csv']:
 assert digest(old/k)==m[k];shutil.copy(old/k,rt/'data'/P(k).name)
with (rt/'data/inputs.sha256').open('w')as f:
 for k in sorted((rt/'data').glob('*')):
  if k.suffix in ['.csv','.npz']:print(digest(k),' '+k.name,file=f)
