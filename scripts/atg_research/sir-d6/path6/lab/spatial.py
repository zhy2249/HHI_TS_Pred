from six import *
def spatial():
 x=take('copy');out=[]
 for (i,k),z in by(x,lambda q:(q['i'],q['source'])).items():
  m=co[i];assert m['part']=='select' and len(z)==38
  w=100/int(m['bits']);n=int(m['regular'])+int(m['ep'])
  row=dict(i=i,source=k,cfg=m['cfg'],seq=m['seq'],q=m['qp'],gain=sum(float(t['bits'])for t in z)*w,frequency=sum(int(t['n'])for t in z)*100/n,read=sum(int(t['used'])for t in z)*100/n)
  row.update({'r'+t['role']:float(t['bits'])*w for t in z})
  out.append(row)
 export('copy_points',out)
 z=report(out,['gain','frequency','read']+['r'+str(n)for n in range(38)],['source'])
 export('copy_summary',z)
 for k,v in by(z,lambda x:x['source']).items():
  print(k,*['%.5f/%.1f'%(r['gain'],r['frequency']) for r in v])
 for u in z:
  if u['source']=='pair':
   print(u['cfg'],sorted([(round(u['r'+str(i)],5),i)for i in range(38)],reverse=True)[:9])
if __name__=='__main__':spatial()
