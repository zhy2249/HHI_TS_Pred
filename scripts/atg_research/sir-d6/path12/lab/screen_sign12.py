from twelve import *
def summary():
 rows=[]
 for (i,j),v in by(tab12('ml_select'),lambda r:(r['i'],r['j'])).items():
  n=co[i];assert n['part']=='select'
  def gain(field,condition):return 100*sum(float(r[field])for r in v if condition(r))/int(n['bits'])
  take=lambda r:True
  rows.append(dict(i=i,cfg=n['cfg'],seq=n['seq'],qp=n['qp'],j=j,gain=gain('bits',take),outside=gain('bits',lambda r:(int(r['group'])&4)==0),early=gain('early',take)))
 save12('ml_points',rows);m=['gain','outside','early']
 s=report(rows,m,['j']);save12('ml_test',s)
 q=report(rows,m,['j','seq']);save12('ml_clips',q)
 for k,v in by(s,lambda r:r['j']).items():print(k,*[round(r['gain'],5)for r in v],*[round(r['outside'],5)for r in v])
if __name__=='__main__':summary()
