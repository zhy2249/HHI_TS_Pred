from metrics import *
d4=p/'sir-d4'
def verify():
 refs=idx([r for r in at(d4,'points')if r['model']=='B8'],'case')
 assert at(d4,'checked')==get('checked')and len(refs)==64
 cost=get('coverage');tokens=get('counts');shape=get('spatial');contacts=get('contact')
 assert len(cost)==len(tokens)==len(shape)==len(contacts)==64
 rows=[]
 for ref,c,x,r,s in zip(panel,cost,tokens,shape,contacts):
  case=ref['case'];k=ref['cid']
  assert case==s['case'] and k==c['id']==x['cid']==r['cid'] and c['blocks']==ref['frames']
  m=refs[case,];ep=int(c['ep']);reg=int(c['events']);z=int(x['events'])
  assert z==ep+reg and r['regular']==s['count']==c['events']==ref['n']==x['regular']and r['ep']==x['ep']==c['ep']
  assert abs(float(m['after'])-float(c['b8']))<1.e-5 and abs(float(m['reference'])-float(c['parent']))<1.e-5
  assert abs(float(m['total'])-100*(float(c['reference'])-float(c['b8']))/float(ref['ref_bits']))<1.e-7
  rows.append(dict(cid=k,case=case,regular=reg,ep=ep,total=z,ref=ref['ref_bits'],original=m['base'],B8=m['total'],present=s['matched'],reads=s['address_reads']))
 save('quality',rows)
 print(*[sum(int(x[k])for x in rows)for k in ['regular','ep','total','present','reads']])
def snapshot():
 logs=[]
 for row in get('quality'):
  for tag in ['rich','extra']:
   path=work/(row['case']+'.'+tag)
   if tag=='rich':assert path.stat().st_size==int(row['total'])*42
   logs.append(dict(case=row['case'],tag=tag,size=path.stat().st_size,sha256=sha(path)))
 save('sources',logs)
if __name__=='__main__':verify();snapshot()

