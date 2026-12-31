from proj import *
def results(part,label):
 x=take(label+'_'+part);out=[]
 prior={v['i']:v for v in take('ticks_'+part)}
 for (i,key,mode),data in by(x,lambda v:(v['i'],v['model'],v['scope'])).items():
  orig=co[i];assert orig['part']==part
  assert len(data)==len(set(v['role']for v in data))==38 and len({v['digest']for v in data})==1
  y={k:orig[k]for k in ('i','cfg','seq','qp','frames','bits')}
  def amount(k):return sum(float(v[k])for v in data)
  assert int(amount('n'))==int(prior[i]['n'])
  if mode=='0':assert prior[i]['rowhash']==data[0]['digest']
  den=int(y['bits'])
  y.update(key=key,scope=mode,n=int(amount('n')),total=100*(amount('current')-amount('cost'))/den,vs567=100*(amount('host')-amount('cost'))/den,gain=100*(float(prior[i]['flux'])-amount('cost'))/den,change=100*amount('delta')/amount('n'),sat=int(data[0]['sat']),digest=data[0]['digest'])
  out.append(y)
 export(label+'_'+part+'_points',out)
 z=report(out,['total','vs567','gain','change'],['key','scope'])
 for q in z:
  l=[u for u in out if all(u[k]==q[k]for k in ('key','scope','cfg'))]
  q.update(wins=sum(u['gain']>0 for u in l),lo=min(u['gain']for u in l),hi=max(u['gain']for u in l),sat=sum(u['sat']for u in l))
 export(label+'_'+part+'_rollup',z)
 for name,arr in by(z,lambda v:v['key']).items():
  print(name,*[f"{r['cfg']} {r['scope']} {r['gain']:+.5f}({r['wins']})"for r in arr if r['scope']!='0'])
if __name__=='__main__':results(sys.argv[1],sys.argv[2])
