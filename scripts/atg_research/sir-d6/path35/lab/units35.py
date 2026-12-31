from out35 import *
def modelinfo(save=True):
 plan=json.loads((pub35/'frozen.json').read_text())
 matrix=json.loads((pub35/'matrix35.json').read_text());ids=[];stats=[]
 for n in labels:
  meta=next((r for r in read35('versions')if r['label']==n),None)
  rows=[r for r in read35('ctc')if r['label']==n]
  assert len(rows)==44 and len({r['identity']for r in rows})==1
  ids.append(dict(label=n,code=rows[0]['identity'],app=matrix['apps'][n],model=meta['packed']if meta else 'prior',freeze=matrix['plan'],matrix=sha(pub35/'matrix35.json'),status='new'if meta else'reused',points=len(rows),frames=sum(int(z['frames'])for z in rows)))
  if n in ['Current','567']:continue
  size=26540 if n=='Radius34'else int(meta['fixed'])
  aux=592 if n=='Radius34'else 544
  slopes=544 if n=='Line35'else 592
  z=66 if n=='Line35'else 0
  assert size==13918+196+20+9042+aux+slopes+296+1884+z
  assert int(meta['model']if meta else 12432)>size-14134
  stats.append(dict(label=n,base=13918,odds=196,dispatch=20,records=9042,adapt=aux,slope=slopes,feedback=296,book=1884,tail=z,logical=size,file=size-14134,object=int(meta['model']if meta else 12432),live=640,all=1744))
 send35('catalog',ids,save);send35('resources',stats,save)
def pilot(save=False):
 summary=[]
 for k in ('flat','pilot'):
  count=6 if k=='flat'else 8
  a=read35(k+'_time');assert len(a)==4*count*(count+1)
  assert all(r['checked']==r['frames']for r in a)
  batch=by([r for r in a if r['cycle']!='0'],lambda r:(r['i'],r['label']))
  def metric(i,n,d):
   q=batch[i,n]
   assert sorted(int(r['order'])for r in q)==list(range(count))
   return median(float(v['cpu'])for v in q if int(v['cycle'])!=d)
  def ratio(i,n,d):return 100*metric(i,n,d)/metric(i,'Radius34',d)
  for x in read35(k+'_roll'):
   ids=list({r['i']for r in a if x['cfg']in ('all',r['cfg'])})
   z=[mean(ratio(i,x['label'],d)for i in ids)for d in range(count+1)]
   assert abs(float(x['vsRadius'])-z[0])<1e-9
   summary.append(dict(batch=k,label=x['label'],cfg=x['cfg'],cpu=z[0],lo=min(z[1:]),hi=max(z[1:]),wins=x['pair'],cases=count*len(ids)))
 send35('sensitivity',summary,save)
if __name__=='__main__':pilot(True);modelinfo(True)
