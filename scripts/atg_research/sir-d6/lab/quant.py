from data import *
def report(part):
 data=load('quant_'+part)
 meta={x['i']:x for x in load('cohort') if x['part']==part}
 rows=[]
 for (label,i),z in by(data,lambda v:(v['label'],v['i'])).items():
  assert len(z)==38
  src=meta[i];den=int(src['bits'])
  terms={name:sum(float(x[name])for x in z) for name in list(z[0])[3:]}
  assert int(terms['n'])==int(src['regular'])+int(src['ep']) and not terms['err']
  sel=dict(label=label,i=i,cfg=src['cfg'],seq=src['seq'],qp=src['qp'])
  for k in ['gain','baseline','origin']:sel[k]=terms[k]*100/den
  sel.update(total=sel['baseline']+sel['gain'],loss=sel['origin']-sel['gain'],drift=100*terms['drift']/terms['n'],active=100*terms['used']/terms['n'],moved=100*terms['changed']/terms['n'],n=int(terms['n']),steps=int(terms['steps']))
  sel.update({'r'+x['mode']:float(x['gain'])*100/den for x in z})
  rows.append(sel)
 save('quant_points_'+part,rows)
 res=[]
 for (label,cfg),z in by(rows,lambda v:(v['label'],v['cfg'])).items():
  grouped=by(z,lambda x:x['seq'])
  r={k:mean(mean(a[k]for a in items) for items in grouped.values())for k in list(z[0])[5:]if k not in ('n','steps')}
  entry=dict(label=label,cfg=cfg,clips=len(grouped),pos=sum(x['gain']>0 for x in z),points=len(z),lo=min(x['gain']for x in z),hi=max(x['gain']for x in z),steps=sum(x['steps']for x in z),**r)
  res.append(entry)
  print(label,cfg,entry['pos'],entry['points'],*[round(r[k],6)for k in ('baseline','origin','gain','loss','total','active','drift')])
 save('quant_summary_'+part,res)
if __name__=='__main__':report(sys.argv[1])
