from twentytwo import *
def mass(save=True):
 data=[];summary=[]
 c=by(tab22('ctc_segments'),lambda q:(q['seq'],q['qp']))
 for (seq,qp),v in c.items():
  u={(r['cfg'],r['segment']):r for r in v};assert len(v)==len(u)
  if len(v)==6:continue
  assert len(v)==12
  for k in ('567','21'):
   for cut,groups in [('pair',['start2','rest']),('single',['first','second','rest'])]:
    rec=dict(seq=seq,qp=qp,tag=k,cut=cut)
    for key in ('first','second','start2','rest'):
     l=u['LB',key];r=u['RA',key]
     a,b=float(l['weight'])/100,float(r['weight'])/100
     x,y=float(l['local'+k]),float(r['local'+k])
     rec[key+'Mix']=0.5*(a-b)*(x+y)
     rec[key+'Rate']=0.5*(x-y)*(a+b)
    rec['mix']=sum(rec[g+'Mix']for g in groups)
    rec['within']=sum(rec[g+'Rate']for g in groups)
    diff=lambda key:float(u['LB',key]['charge'+k])-float(u['RA',key]['charge'+k])
    rec['header']=diff('nonVCL')
    rec['gap']=diff('total');assert abs(rec['mix']+rec['within']+rec['header']-rec['gap'])<1.e-9
    data.append(rec)
 for (k,cut),ss in by(data,lambda r:(r['tag'],r['cut'])).items():
  assert len(ss)==16
  for unit,group in [*by(ss,lambda r:r['seq']).items(),('C',ss)]:
   rec=dict(tag=k,cut=cut,scope=unit,n=len(group),**{t:mean(r[t]for r in group)for t in list(ss[0])[4:]})
   summary.append(rec)
   if unit=='C':print(k,cut,*[round(rec[n],6)for n in ('gap','mix','within','header','start2Rate','restRate')])
 for key,rows in [('mix_segments',data),('mix_scope',summary)]:
  if save:save22(key,rows)
  else:assert tab22(key)==[{k:str(v)for k,v in r.items()}for r in rows]
if __name__=='__main__':mass()
