from ten import *
def summary(files,tag):
 hits=[]
 for k in files:
  for x in tab10(k):
   i=x['i'];z=co[i];assert z['part']=='select'
   r=dict(i=i,model=x['model'],seq=z['seq'],cfg=z['cfg'],qp=z['qp'])
   for j in ('bits','control','coeff','ep','tiny'):r[j]=float(x[j])*100/int(z['bits'])
   assert abs(r['bits']-r['control']-r['coeff']-r['ep'])<1e-7
   hits.append(r)
 fields=['bits','control','coeff','ep','tiny']
 q=report(hits,fields,['model']);seq=report(hits,fields,['model','seq'])
 for r in q:
  u=[x['bits']for x in hits if x['model']==r['model']and x['cfg']==r['cfg']]
  v=[x['bits']for x in seq if x['model']==r['model']and x['cfg']==r['cfg']]
  r.update(wins=sum(s>0 for s in u),min_clip=min(v),max_clip=max(v),positive=sum(s>0 for s in v))
  print(r['model'],r['cfg'],*(round(r[k],5)for k in fields),r['wins'],r['positive'])
 save10('int_grade'+tag,q);save10('int_clips'+tag,seq);save10('int_points'+tag,hits)
if __name__=='__main__':summary(sys.argv[2:],sys.argv[1])

