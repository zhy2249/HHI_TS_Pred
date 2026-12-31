from thirtyfive import *
def check(save=False):
 col=tab35('chain');orig={v['i']:v for v in col if v['id']=='20'};plain={v['i']:v for v in tab35('score')if v['label']=='Radius34'}
 data={v['i']:v for v in tab35('moment_select')};names=[v['label'] for v in tab35('formula')]+['Direct']
 assert len(col)==25*21
 for i,r in orig.items():assert (r['digest'],r['payload'])==(data[i]['digest'],data[i]['payload'])
 rows=[]
 for (k,c),z in by(col,lambda v:(int(v['id']),co[v['i']]['cfg'])).items():
  def avg(fn):return mean(mean(100*fn(v)/int(co[v['i']]['bits'])for v in x)for x in by(z,lambda v:co[v['i']]['seq']).values())
  def delta(key):return avg(lambda v:float(orig[v['i']][key])-float(v[key]))
  rows.append(dict(label=names[k],cfg=c,id=k,n=len(z),vsRadius=avg(lambda v:int(plain[v['i']]['bits'])-int(v['payload'])),payload=delta('payload'),cost=delta('cost'),first=delta('first'),gt1=avg(lambda v:float(v['k1'])),gt2=avg(lambda v:float(v['k2'])),later=avg(lambda v:sum(float(v[f'k{j}'])for j in range(3,8))),peak=max(int(v['peak'])for v in z)))
 if save:
  save35('chain_total',rows)
  for n,z in by(rows,lambda r:r['label']).items():print(n,*[round(v[k],6)for k in ('payload','vsRadius')for v in z])
 assert tab35('chain_total')==[{k:str(v)for k,v in q.items()}for q in rows]
if __name__=='__main__':check(True)
