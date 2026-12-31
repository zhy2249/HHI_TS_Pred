from hold32 import *
def evaluate(tag,save=True):
 anchor={(v['i'],v['base']):v for v in tab32('hold')if v['online']=='0'}
 raw=tab32(tag);v={(q['i'],q['label']):q for q in raw};out=[]
 assert len(raw)==len(v)and len(raw)==25*len({q['label']for q in raw})
 for (i,m),q in v.items():
  a=co[i];assert a['part']=='select'
  if m in ('Cold30','Slim30'):
   assert all(q[t]==anchor[i,m][t]for t in ['digest','payload','first']),(i,m)
  delta=lambda k,x='payload':100*(float(anchor[i,k][x])-float(q[x]))/int(a['bits'])
  inc=delta('Slim30')
  f=delta('Slim30','first')
  out.append(dict(i=i,seq=a['seq'],cfg=a['cfg'],qp=a['qp'],label=m,total=delta('Current'),vs567=delta('567'),vsLean=delta('Lean29'),vsCold=delta('Cold30'),vs24=delta('Joint24'),increment=inc,first=f,later=inc-f,nominal=delta('Slim30','nominal')))
 return group32(out,tag+'_points','total vs567 vsLean vsCold vs24 increment first later nominal'.split(),['label'],tag+'_summary',save)
if __name__=='__main__':
 for k,q in by(evaluate(sys.argv[1]),lambda z:z['label']).items():
  print(k,*[round(v[t],5) for t in ['increment','nominal']for v in q],*[v['win'] for v in q])
