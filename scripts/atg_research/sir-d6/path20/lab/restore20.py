from twenty import *
import numpy as np
import tempfile,shutil
import project20 as prep,residual20 as design,cofit20 as refit,encode20 as publish
names=['lower.npz','grams.npz','select.joint','train.joint']
def compact(split):
 with np.load(work20/'lower.npz')as f:
  ids=[str(x)for x in f[split+'_ids']]
  H=f[split]
  assert H.shape[-3:]==(37,57,57)
  assert {i for i,r in co.items()if r['part']==split}==set(ids)
 return ids,H[None,...]if split=='train'else H,None
def restore():
 record=json.loads((pub20/'choices.json').read_text())['files']
 assert sha(pub20/'choices.json')=='ece1d079bec7be6666875fe75501123c8a72932ecb71cb5c85d161fa9bffa605'
 def tables(k,v):
  exp=tab20(k)
  assert len(v)==len(exp),k
  for x,y in zip(exp,v):
   assert x.keys()==y.keys()
   for j in x:
    if x[j]==str(y[j]):continue
    assert abs(float(x[j])-float(y[j]))<1.e-8*(1+abs(float(y[j]))),(k,j)
 import sparseprice20
 areas=[prep,design,refit,publish,sparseprice20];old=[(z,z.work20,z.save20)for z in areas]
 before=prep.mats
 with tempfile.TemporaryDirectory(dir=work20)as td:
  out=Path(td)
  for k in names:shutil.copyfile(work20/k,out/k)
  try:
   for q in areas:q.work20=out;q.save20=tables
   prep.mats=compact;prep.calc()
   design.budget();refit.train()
   for k in publish.cases:
    z=publish.pack(k)
    (out/(k+'.model')).write_bytes(z)
   for f in ['projection.bin','sparse.bin','realloc.bin']+[k+'.model'for k in publish.cases]:
    g=out/f;q=work20/f
    if f=='sparse.bin':expected=tab20('artifacts')[0]['sha']
    else:expected=record[str(q.relative_to(root))]
    assert sha(g)==expected
    if q.is_file():assert g.read_bytes()==q.read_bytes()
    else:
     with q.open('xb')as h:h.write(g.read_bytes());h.flush();os.fsync(h.fileno())
    print('exact',f,expected)
  finally:
   prep.mats=before
   for z,w,s in old:z.work20=w;z.save20=s
if __name__=='__main__':restore()
