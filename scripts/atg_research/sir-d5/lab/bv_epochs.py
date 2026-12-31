from bv_choose import *
def summary():
 d=devdata();res=[]
 for f in sorted(t.glob('bv_pre?.csv')):
  z=idx(loadfile(f),'id','task')
  den={i:sum(float(z[i,q]['current']) for q in ('0','1'))for i in d}
  for branch,k in [('A',0),('D',6)]:
   parts=[]
   for role in ('0','1'):
    trials=[]
    for u in range(6):
     measures=poolmean({i:100*(float(z[i,role]['original'])-float(z[i,role]['c'+str(k+u)]))/den[i]for i in d},d)
     trials.append((*measures,amp[u]))
    parts.append(max(trials,key=lambda t:t[0]))
   r,e=parts;res.append(dict(method=branch,epoch=int(f.stem[-1]),reg=r[-1],ep=e[-1],cr=r[0],ce=e[0],score=r[0]+e[0],LB=r[1]+e[1],RA=r[2]+e[2]))
 for x in res:
  x['chosen']=int(x==max((v for v in res if v['method']==x['method']),key=lambda b:b['score']))
  print(x['method'],x['epoch'],*[round(x[k],5)for k in ['score','cr','ce','LB','RA']],x['chosen'])
 if len(res)==8:save('bv_epochs',res)
if __name__=='__main__':summary()
