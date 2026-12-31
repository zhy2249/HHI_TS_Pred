from twentyeight import *
def summarize(name='pilot',save=True):
 x=tab28(name);out=[]
 orig={v['i']:v for v in tab25('loop')if v['model']=='-1'}
 for i,rows in by(x,lambda s:s['i']).items():
  a=co[i];assert a['part']=='select'
  u=rows[0];assert u['id']=='-3'and rows[1]['id']=='-2'
  m=rows[1]
  for z in rows:
   val=lambda r,k:100*(float(r[k])-float(z[k]))/int(a['bits'])
   out.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],id=z['id'],ar=z['ar'],coarse=z['coarse'],gain=val(u,'payload'),nominal=val(u,'cost'),first=val(u,'first'),later=val(u,'cost')-val(u,'first'),vs567=val(m,'payload'),vs24=val(orig[i],'payload')))
 assert len(orig)==len(set(r['i'] for r in x))==25
 q=report(out,'gain nominal first later vs567 vs24'.split(),['id','ar','coarse'])
 for k,v in [(name+'_points',out),(name+'_roll',q)]:
  if save:save28(k,v)
  else:assert tab28(k)==[{a:str(b)for a,b in row.items()}for row in v]
 if save:
  for key,v in by(q,lambda z:(z['id'],z['coarse'])).items():print(*key,*[round(r['gain'],5)for r in v])
 return q
if __name__=='__main__':summarize(sys.argv[1]if len(sys.argv)>1 else 'pilot')
