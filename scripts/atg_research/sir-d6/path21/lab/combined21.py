from twentyone import *
def review(write=True):
 x={(r['i'],r['idx']):r for r in tab21('shared_raw')}
 old={(r['i'],r['id']):r for r in tab20('realloc_raw')}
 mix=tab21('mix');assert len(mix)==300
 panels={(v['i'],v['model'],v['idx']):v for v in mix}
 roles={v['idx']:v for v in tab21('controls')}
 names={'-1':'Wave18','1':'total','5':'reuse','9':'dual'}
 rows=[]
 for r in mix:
  j,i,k=r['model'],r['i'],r['idx'];d=co[i];assert d['part']=='select'
  if j=='0' or k=='-1':
   z=x[i,k]if j=='0'else old[i,j]
   assert r['hash']==(z.get('hash')or z['digest'])and r['payload']==z['payload']and abs(float(r['cost'])-float(z['cost']))<1.e-6
  full=panels[i,'0','-1'];host=panels[i,j,'-1'];same=panels[i,'0',k]
  den=int(d['bits'])
  loss=lambda b,w:100.*(float(b[w])-float(r[w]))/den
  inter=loss(host,'payload')-100.*(float(full['payload'])-float(same['payload']))/den
  rows.append(dict(i=i,cfg=d['cfg'],seq=d['seq'],qp=d['qp'],base=j,idx=k,name=names[k],nominal=loss(full,'cost'),byte=loss(full,'payload'),gain=loss(host,'payload'),interaction=inter))
 metrics=['nominal','byte','gain','interaction']
 out=report(rows,metrics,['base','idx','name']);clips=report(rows,metrics,['base','idx','name','seq'])
 for u in out:
  values=[y['byte']for y in clips if all(y[k]==u[k]for k in ['base','idx','cfg'])]
  idx=int(u['base']);k=u['idx'];n=tab20('realloc')[idx]
  u['bytes']=int(n['size'])+(int(roles[k]['fixed'])-47412 if k!='-1'else 0);u['cases']=sum(y>0 for y in values)
  u['lo']=min(values);u['hi']=max(values)
 for tag,rr in [('summary',out),('points',rows),('sources',clips)]:
  if write:save21('mix_'+tag,rr)
  else:assert tab21('mix_'+tag)==[{k:str(v)for k,v in z.items()}for z in rr]
 for (base,n),v in by(out,lambda x:(x['base'],x['name'])).items():print(base,n,v[0]['bytes'],*[round(x[t],6)for x in v for t in ('byte','gain')],sum(x['cases']for x in v))
 return out
if __name__=='__main__':review()
