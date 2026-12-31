from base import *
import zipfile as z,shutil
for key,tag,dig in [('X','TQ12','db40aeff325640d337dca0ff3feaec0bf6e701197fcd3f82cea2eb2995e52ab7'),('TT','TQ9','7befc178d3a7de3827801dad574c005b89f93423e2a9f0c116f219278c004fcd')]:
 p=P(os.environ[key])/(tag+'-materials.zip');assert sha(p)==dig
 with z.ZipFile(p)as f:
  names=f.namelist()
  for path in names:
   if not path.startswith(tag+'/data/'):continue
   a=P(path).name
   if key=='X'and (a in ('inputs.csv','inputs_q.csv','costs.csv','signs.csv','active.csv') or a.startswith(('audit','epq','q','s'))and a.endswith(('.npz','.npy'))):
    (data/a).write_bytes(f.read(path))
   if key=='TT'and a in ['evidence.npz','cosine.npz','points.csv','exact.npy','sources.csv']: (data/a).write_bytes(f.read(path))
print(len(src()),len(list(data.iterdir())))
