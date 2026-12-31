from twentysix import *
def run(k='readout',write=True):
 source={r['i']:r for r in tab25('sample_select')};rows=[]
 for i,x in by(tab26(k),lambda r:r['i']).items():
  a=co[i];assert x[0]['model']=='-1' and x[0]['digest']==source[i]['digest']and a['part']=='select'
  for z in x[1:]:
   delta=lambda metric:(float(z[metric])-float(x[0][metric]))*100/int(a['bits'])
   rows.append(dict(i=i,seq=a['seq'],cfg=a['cfg'],qp=a['qp'],model=z['model'],style=z['style'],payload=delta('payload'),cost=delta('cost'),first=delta('first'),rest=delta('cost')-delta('first'),**{f'g{i}':delta(f'g{i}') for i in range(7)}))
 for r in rows:assert abs(sum(r[f'g{i}']for i in range(7))-r['cost'])<1.e-5
 summ=report(rows,'payload cost first rest g0 g1 g2 g3 g4 g5 g6'.split(),['model','style'])
 for key,q in [(k+'_by',rows),(k+'_roll',summ)]:
  if write:save26(key,q)
  else:assert tab26(key)==[{a:str(b)for a,b in u.items()}for u in q]
 for n,v in by(summ,lambda r:(r['model'],r['style'])).items():
  if write:print(*n,*[round(z['payload'],5)for z in v])
 return summ
if __name__=='__main__':run(sys.argv[1]if len(sys.argv)>1 else 'readout')
