from portable33 import mean,median,by,Path,sha,csv,json,os,root
tb34=root/'path34/tables';pub34=root/'path34/release';wk34=root/'path34/work'
def read34(k):
 with (tb34/(k+'.csv')).open()as x:return list(csv.DictReader(x))
def send34(k,v,save):
 f=tb34/(k+'.csv')
 if save:
  w=f.with_suffix('.part')
  with w.open('w')as z:
   d=csv.DictWriter(z,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v);z.flush();os.fsync(z.fileno())
  w.replace(f)
 assert read34(k)==[{t:str(m)for t,m in r.items()}for r in v],k
labels=['Current','567','Slim30','Refit34','Radius34','Offset34']
def account34(part,save=False):
 b=read34('native_'+part)
 assert len(b)==6*(35 if part=='check'else 8)
 each=[];grouped=[];summary=[]
 for i,rows in by(b,lambda r:r['i']).items():
  d={v['label']:v for v in rows}
  assert list(d)==labels
  den=int(d['Current']['fileBits'])
  def diff(n,r,k):return 100*(float(d[r][k])-float(d[n][k]))/den
  for n,v in d.items():
   ref=['Current','567','Slim30','Refit34']
   assert all(v[k]==d['Current'][k]for k in ['seq','cfg','qp','frames','events'])
   if n in labels[3:]:assert v['checked']==v['frames']and len(v['program'])==len(v['log'])==64
   assert int(v['fileBits'])-int(v['bits'])==den-int(d['Current']['bits'])
   r={t:v[t]for t in ('i','seq','cfg','qp','frames','label')}
   r.update({f'vs{a}':diff(n,a,'fileBits')for a in ref})
   r.update(nominal=diff(n,'Slim30','nominal'),payload=diff(n,'Slim30','payload'),fileGap=int(d['Slim30']['fileBits'])-int(v['fileBits']))
   each.append(r)
 cols=['vsCurrent','vs567','vsSlim30','vsRefit34','nominal','payload']
 for (n,c,s),u in by(each,lambda v:(v['label'],v['cfg'],v['seq'])).items():
  grouped.append(dict(label=n,cfg=c,seq=s,n=len(u),**{key:mean(v[key]for v in u)for key in cols},wins=sum(v['vsSlim30']>0 for v in u),tie=sum(v['vsSlim30']==0 for v in u)))
 for (n,c),u in by(grouped,lambda x:(x['label'],x['cfg'])).items():
  gains=[v['vsSlim30']for v in u];omit=[mean(gains[:i]+gains[i+1:])for i in range(len(gains))]
  summary.append(dict(label=n,cfg=c,points=sum(v['n']for v in u),clips=len(u),**{key:mean(v[key]for v in u)for key in cols},wins=sum(v['wins']for v in u),ties=sum(v['tie']for v in u),clipsWon=sum(x>0 for x in gains),worst=min(gains),best=max(gains),dropLow=min(omit),dropHigh=max(omit)))
 for k,v in [('fee_',each),('seq_',grouped),('net_',summary)]:send34(k+part,v,save)
 return summary
def clock34(save=False):
 rows=read34('pilot_time');assert len(rows)==168 and sum(int(v['checked'])for v in rows)==4116
 points=[];out=[]
 for i,items in by(rows,lambda r:r['i']).items():
  q=by([r for r in items if int(r['cycle'])],lambda r:r['label'])
  for n in labels:
   assert sorted(int(r['order'])for r in q[n])==list(range(6))
   def sec(n,d=0):return median(float(r['cpu'])for r in q[n]if int(r['cycle'])!=d)
   for j in range(7):
    f=sec(n,j)
    points.append(dict(label=n,i=i,cfg=q[n][0]['cfg'],drop=j,seconds=f,time=f/sec('Current',j)*100,vsSlim=f/sec('Slim30',j)*100,vs567=f/sec('567',j)*100,vsRefit=f/sec('Refit34',j)*100))
 for c in ('LB','RA','all'):
  for n in labels:
   sub=[v for v in points if v['label']==n and c in ('all',v['cfg'])]
   def a(k,j=0):return mean(v[k]for v in sub if v['drop']==j)
   z=[a('vsSlim',j)for j in range(1,7)]
   out.append(dict(label=n,cfg=c,**{k:a(k)for k in ('time','vsSlim','vs567','vsRefit')},lo=min(z),hi=max(z),worst=max(v['time']for v in sub if v['drop']==0)))
 for k,v in [('sensitivity',points),('timecheck',out)]:send34(k,v,save)
 return out
if __name__=='__main__':
 for p in ('select','check'):
  for r in account34(p,True):print(p,r['cfg'],r['label'],*[round(r[k],5)for k in ('vsCurrent','vs567','vsSlim30','vsRefit34','wins','clipsWon')])
 for r in clock34(True):
  if r['cfg']=='all':print(r)
