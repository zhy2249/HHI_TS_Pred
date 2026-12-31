from portable33 import mean,median,by,Path,sha,csv,json,os,root
tb35=root/'path35/tables';pub35=root/'path35/release';wk35=root/'path35/work'
def read35(k):
 with (tb35/(k+'.csv')).open()as x:return list(csv.DictReader(x))
def send35(k,v,save):
 f=tb35/(k+'.csv')
 if save:
  w=f.with_suffix('.part')
  with w.open('w')as z:
   d=csv.DictWriter(z,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v);z.flush();os.fsync(z.fileno())
  w.replace(f)
 assert read35(k)==[{t:str(m)for t,m in r.items()}for r in v],k
labels=['Current','567','Radius34','Pool35','End35','Line35']
def account35(part,save=False):
 b=read35('native_'+part)
 assert len(b)==6*(35 if part=='check'else 8)
 each=[];grouped=[];summary=[]
 for i,rows in by(b,lambda r:r['i']).items():
  d={v['label']:v for v in rows}
  assert list(d)==labels
  den=int(d['Current']['fileBits'])
  def diff(n,r,k):return 100*(float(d[r][k])-float(d[n][k]))/den
  for n,v in d.items():
   ref=['Current','567','Radius34','Pool35']
   assert all(v[k]==d['Current'][k]for k in ['seq','cfg','qp','frames','events'])
   if n in labels[3:]:assert v['checked']==v['frames']and len(v['program'])==len(v['log'])==64
   assert int(v['fileBits'])-int(v['bits'])==den-int(d['Current']['bits'])
   r={t:v[t]for t in ('i','seq','cfg','qp','frames','label')}
   r.update({f'vs{a}':diff(n,a,'fileBits')for a in ref})
   r.update(nominal=diff(n,'Radius34','nominal'),payload=diff(n,'Radius34','payload'),fileGap=int(d['Radius34']['fileBits'])-int(v['fileBits']))
   each.append(r)
 cols=['vsCurrent','vs567','vsRadius34','vsPool35','nominal','payload']
 for (n,c,s),u in by(each,lambda v:(v['label'],v['cfg'],v['seq'])).items():
  grouped.append(dict(label=n,cfg=c,seq=s,n=len(u),**{key:mean(v[key]for v in u)for key in cols},wins=sum(v['vsRadius34']>0 for v in u),tie=sum(v['vsRadius34']==0 for v in u)))
 for (n,c),u in by(grouped,lambda x:(x['label'],x['cfg'])).items():
  gains=[v['vsRadius34']for v in u];omit=[mean(gains[:i]+gains[i+1:])for i in range(len(gains))]
  summary.append(dict(label=n,cfg=c,points=sum(v['n']for v in u),clips=len(u),**{key:mean(v[key]for v in u)for key in cols},wins=sum(v['wins']for v in u),ties=sum(v['tie']for v in u),clipsWon=sum(x>0 for x in gains),worst=min(gains),best=max(gains),dropLow=min(omit),dropHigh=max(omit)))
 for k,v in [('fee_',each),('seq_',grouped),('net_',summary)]:send35(k+part,v,save)
 return summary
if __name__=='__main__':
 for p in ('select','check'):
  for r in account35(p,True):print(p,r['cfg'],r['label'],*[round(r[k],5)for k in ('vsCurrent','vs567','vsRadius34','vsPool35','wins','clipsWon')])
