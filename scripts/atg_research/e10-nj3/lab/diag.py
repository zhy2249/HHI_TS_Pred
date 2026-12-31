from play import *
from train import fit
def go():
 b=idx(get('final_training'),'f','variant')
 def one(g,v,pin):
  q=b[str(g),v];f,cap,bits,z=model(q['name']);rec=[];seen={}
  for tag in ['locked','abs','sign','gate','one']:
   rows1=[]
   for j,x in enumerate(z):
    r=x[:]
    r[1:5]=[{'locked':t,'abs':abs(t),'sign':(t>0)-(t<0),'gate':int(t!=0),'one':int(j%ntag[g]==i)}[tag] for i,t in enumerate(x[1:5])]
    rows1.append(r)
   if g==6 and tag=='one':continue
   seed=f'N{g}_lock_{v}_{tag}'
   put(models/seed,f'{g} {cap} {bits} {len(z)}\n'+''.join(' '.join(map(str,x))+'\n'for x in rows1))
   sig=sha(models/seed)
   if sig not in seen:seen[sig]=fit(g,'D'+v+tag,len(z),cap,-1,q['field'],float(q['smooth']),int(q['balance']),bits,'final',1,6,seed,pin)
   a=seen[sig]
   assert [x[:5] for x in model(a['name'])[3]]==[x[:5]for x in rows1]
   rec.append(dict(f=g,label=v,base=real(key(g,v)),kind=tag,source=a['name'],digest=a['model'],seed=a['seed']))
  log(g,v,len(seen));return rec
 def worker(lst,j):return sum([one(g,v,j)for g,v in lst],[])
 with cf.ThreadPoolExecutor(2)as t:
  a=t.submit(worker,[(5,'Free'),(5,'Rich'),(5,'M'),(5,'Wide'),(2,'M')],1)
  b0=t.submit(worker,[(4,'Wide'),(4,'M'),(3,'Free'),(6,'Limit')],5)
  res=a.result()+b0.result()
 text=(meta/'net.list').read_text();actual={};reg=[]
 for r in res:
  label=r['source'];f=int(r['f'])
  if label not in actual:
   bank=82+len(actual);text+=str(bank)+' '+str(models/label)+'\n'
   z=[0]*21;z[atom0[f]:atom0[f]+ntag[f]]=[bank]*ntag[f];actual[label]=dict(id=str(500+bank),name=label,sps='0xADEF',route=' '.join(map(str,z)),parent='')
  reg.append(dict(**r,id=actual[label]['id']))
 put(meta/'diag.list',text);write(tables/'diagnostics.csv',reg);write(tables/'diagplan.csv',list(actual.values()))
if __name__=='__main__':go()
