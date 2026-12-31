from five import *
def view(tag):
 vals=take(tag);rows=[]
 for (i,label,scale),x in by(vals,lambda q:(q['i'],q['label'],q['scale'])).items():
  assert len(x)==38
  m=co[i];den=int(m['bits'])
  v={k:m[k]for k in ('i','cfg','seq','qp','frames')}
  v.update(label=label,scale=scale,extra=sum(float(a['bits'])for a in x)*100/den,baseline=sum(float(a['base'])for a in x)*100/den)
  v['total']=v['extra']+v['baseline'];v.update({'r'+u['role']:float(u['bits'])*100/den for u in x})
  rows.append(v)
 export(tag+'_points',rows);z=report(rows,['extra','total','baseline']+['r'+str(k)for k in range(38)],['label','scale'])
 export(tag+'_summary',z)
 for label,all0 in by(z,lambda v:v['label']).items():
  best=max(by(all0,lambda r:r['scale']).values(),key=lambda l:mean(q['extra']for q in l))
  print(label,best[0]['scale'],*[round(v['extra'],6)for v in best])
if __name__=='__main__':view(sys.argv[1])
