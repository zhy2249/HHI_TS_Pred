from thirtyfive import *
def assay(save=False):
 q=tab35('assay_select');ref={z['i']:z for z in tab34('orbit')if z['label']=='R2p0'}
 orig={r['i']:r for r in q if r['id']=='0'}
 assert len(q)==600 and all((x['digest'],x['payload'])==(ref[i]['digest'],ref[i]['payload'])for i,x in orig.items())
 rows=[];use=[]
 for (k,c),x in by(q,lambda a:(a['id'],co[a['i']]['cfg'])).items():
  grp=by(x,lambda a:co[a['i']]['seq'])
  def avg(fn):return mean(mean(fn(u)for u in v)for v in grp.values())
  def frac(z):return avg(lambda u:100*(float(orig[u['i']][z])-float(u[z]))/int(co[u['i']]['bits']))
  r={n:x[0][n]for n in ('base','bind','thinH','thinD')}
  rows.append(dict(id=k,cfg=c,**r,**{z:frac(z)for z in ('payload','fee','rest','sig','gt1','gt23','gt47')},wins=sum(int(v['payload'])<int(orig[v['i']]['payload'])for v in x)))
  if k=='0':
   def stat(a):return avg(lambda u:int(u[a])*100/int(co[u['i']]['regular']))
   use.append(dict(cfg=c,**{a:stat(a)for a in ('paths','count','first','gt','repeats','implied','overlap','changed')},multi=avg(lambda u:(int(u['count'])/int(u['paths'])))))
 for k,r in [('policy',rows),('use',use)]:
  if save:save35(k,r)
  assert tab35(k)==[{a:str(v)for a,v in z.items()}for z in r]
 if save:
  for t,v in by(rows,lambda r:r['id']).items():
   if t in ['0','1','2','3','4','5','6','7','8','9','10','11','12','18','21']:print(t,*[round(a['payload'],5)for a in v])
if __name__=='__main__':assay(True)
