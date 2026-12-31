from law35 import *
def more(save=True):
 s=(lab35/'chain35.cpp').read_text().replace('formula.i16','fit.i16').replace('tables/chain.csv','tables/more.csv')
 if save:put(lab35/'more35.cpp',s)
 assert (lab35/'more35.cpp').read_text()==s
 chart.update(Lite=list(range(1,16)),Together=list(range(1,25)),Both=list(range(1,24)),Ordinate=[1,2,3,24,25,26,27,28,29,30,31])
 train=read35('train')[1].sum(0)
 data=[];params=[]
 for group in ('Lite','Latent','Both','Together','Ordinate','All'):
  for power in ('share','line','full'):
   for local in [1,2]:
    x,b,n=fit(train,group,power,local,.25)
    assert abs(b).max()<128
    key=group+'_'+power+str(local)
    data.append(dict(id=len(data),label=key,group=group,power=power,raw=local,n=n,peak=int(abs(b).max())))
    params.append(b.astype('<i2').tobytes())
 raw=b''.join(params)
 if save:save35('fit',data);deposit(work35/'fit.i16',raw)
 assert (work35/'fit.i16').read_bytes()==raw
 assert tab35('fit')==[{k:str(v)for k,v in r.items()}for r in data]
def tot(save=True):
 v=tab35('more');arm=tab35('fit');groups=by(v,lambda row:int(row['id']))
 ref={v['i']:v for v in groups[len(arm)]};rad={v['i']:v for v in tab35('score')if v['label']=='Radius34'}
 rows=[]
 for ix,m in enumerate(arm):
  for cfg in ('LB','RA'):
   xs=[u for u in groups[ix]if co[u['i']]['cfg']==cfg]
   def avg(a):return mean(mean(a(r)*100/int(co[r['i']]['bits'])for r in g) for g in by(xs,lambda z:co[z['i']]['seq']).values())
   r=lambda v:(int(rad[v['i']]['bits'])-int(v['payload']))
   rows.append(dict(**m,cfg=cfg,increment=avg(lambda a:int(ref[a['i']]['payload'])-int(a['payload'])),nominal=avg(lambda a:float(ref[a['i']]['cost'])-float(a['cost'])),vsRadius=avg(r),wins=sum(r(x)>0 for x in xs)))
 if save:
  save35('more_total',rows)
  for k,z in by(rows,lambda u:u['label']).items():
   if z[0]['power']=='line'or k in ('All_full2','Together_full2'):print(k,z[0]['n'],*[round(a['vsRadius'],6)for a in z])
 assert tab35('more_total')==[{k:str(v)for k,v in r.items()}for r in rows]
if __name__=='__main__':more()
