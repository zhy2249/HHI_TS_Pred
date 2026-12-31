from twentyfour import *
def collect(save=True):
 x=tab24('post')
 ref={r['i']:r for r in tab24('probe')if r['id']=='0'}
 prev={(r['i'],r['f']):r for r in tab24('addr')if r['w']=='0'and r['r']=='1'and r['rule']=='1'}
 points=[]
 for i,rows in by(x,lambda u:u['i']).items():
  assert len(rows)==34,(i,len(rows))
  assert rows[0]['digest']==ref[i]['digest']
  base={r['f']:r for r in rows if r['idx']=='-1'}
  for f,v in base.items():
   if f!='-1':assert v['digest']==prev[i,f]['digest']
  for r in rows:
   meta=co[i];terms={k:r[k] for k in ('id','f','idx','off')}
   dec=lambda a,key:100*(float(a[key])-float(r[key]))/int(meta['bits'])
   points.append(dict(**terms,i=i,cfg=meta['cfg'],seq=meta['seq'],qp=meta['qp'],**{k:dec(rows[0],k)for k in ('cost','payload','first','head','coeff','opening')},add=dec(base[r['f']],'payload'),direct=dec(base[r['f']],'cost')))
 agg=report(points,'cost payload first head coeff opening add direct'.split(),'id f idx off'.split())
 for name,data in [('post_summary',agg),('post_points',points)]:
  if save:save24(name,data)
  else:assert tab24(name)==[{k:str(v)for k,v in r.items()}for r in data]
 if save:
  for k,v in by(agg,lambda t:t['id']).items():
   print(k,v[0]['f'],v[0]['idx'],v[0]['off'],*[round(z[t],5) for t in ['cost','payload','add']for z in v])
if __name__=='__main__':collect()
