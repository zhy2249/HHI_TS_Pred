from metrics import *
def calc(label):
 data=get(label)
 records=[]
 for (cid,name),v in by(data,lambda w:(w['cid'],w['model'])).items():
  assert len(v)==38 and len(set(r['role']for r in v))==38
  p0=panel[int(cid)];den=int(p0['ref_bits']);amount=lambda k:100*sum(float(q[k])for q in v)/den
  raw=amount('raw');old=amount('old');w=amount('b8');k=amount('cost')
  x=dict(trial=label,cid=cid,model=name,cfg=p0['cfg'],seq=p0['seq'],window=p0['window'],start=p0['start'],qp=p0['qp'],current_bits=den,old567=raw-old,b8=raw-w,total=raw-k,extra=w-k,vs567=old-k,first=amount('first'),rest=amount('rest'))
  for c in ['N0'+str(j)for j in range(1,10)]+['EP']:
   x[c]=sum((float(r['b8'])-float(r['cost']))*100/den for r in v if (targets[int(r['role'])]['unit'] if int(r['role'])!=37 else 'EP')==c)
  x['regular']=x['extra']-x['EP']
  assert abs(x['extra']-x['rest']-x['first'])<1e-7 and abs(sum(x[t]for t in list(x)[-11:-1])-x['extra'])<1e-7
  records.append(x)
 return records
def tab(records):
 cols=list(records[0])[9:]
 return dict(n=len(records),**{k:mean(x[k]for x in records)for k in cols},low=min(x['total']for x in records),high=max(x['total']for x in records),win=sum(x['extra']>1e-8 for x in records),target=sum(x['total']>=3 for x in records))
def stats(label):
 rec=calc(label);save(label+'_points',rec)
 out=[]
 for (name,cf),z in by(rec,lambda q:(q['model'],q['cfg'])).items():
  q=tab(z);out.append(dict(model=name,cfg=cf,**q))
 save(label+'_summary',out)
 for n,x in by(out,lambda v:v['model']).items():print(n,*(round(q[k],4)for q in x for k in ['total','extra','EP']))
if __name__=='__main__':stats(sys.argv[1])
