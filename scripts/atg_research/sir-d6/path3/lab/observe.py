from proj import *
def review():
 data=take('angle')
 out=[]
 for (i,tgt,k),v in by(data,lambda r:(r['i'],r['target'],r['method'])).items():
  m=co[i];assert m['part']=='select';w=100/int(m['bits'])
  x={k:m[k]for k in ('i','cfg','seq','qp')}
  x.update(target=tgt,key=k,n=sum(int(z['n'])for z in v),calls=sum(int(z['total'])for z in v))
  x.update({j:w*sum(float(q[j])for q in v)for j in ['saved','alignment','quad']})
  out.append(x)
 export('angles_points',out)
 z=report(out,['saved','alignment','quad'],['target','key'])
 export('angles_summary',z)
 for (tgt,key),pair in by(z,lambda v:(v['target'],v['key'])).items():
  print(tgt,key,*['%.5f'%v['saved']for v in pair],*[round(v['alignment']/max(1.e-10,v['quad']),3)for v in pair])
if __name__=='__main__':review()
