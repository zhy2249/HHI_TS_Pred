from coordinate16 import *
from grid16 import pressure
from further16 import bundle
import compile16 as compiler
import pack16
def restore():
 choices={**grid,**pressure,**bundle}
 if not (compiler.cl/'E10Models.inl').is_file():compiler.cl=work16/'definition'
 for label,(key,_,_)in compiler.vers.items():
  r=[x for x in tab16('decisions')if x['name']==key];w=[];info=[]
  assert len(r)==int((width>0).sum())==19
  for x in r:
   g=int(x['g']);z=Target(g,'train')
   a, layout=z.fit(x['key'],*choices[x['key']])
   w.append(a)
   info.extend([{h:str(v)for h,v in {**row,'key':key,'plan':x['key']}.items()}for row in layout])
  assert info==[u for u in tab16('mixed_layout')if u['key']==key]
  data=np.concatenate(w).astype('i1').tobytes()
  if sig(key).exists():assert sig(key).read_bytes()==data
  else:writearr(key,data)
  source=compiler.generate(key);dest=lab16/(label+'.inl')
  if dest.exists():assert source==dest.read_text()
  else:put(dest,source)
  print(label,sha(dest),sha(sig(key)),flush=True)
 pack16.run(False)
if __name__=='__main__':restore()
