from six import *
def calc(tag,part):
 arr=[]
 for (i,v),rs in by(take(tag+'_'+part),lambda z:(z['i'],z['variant'])).items():
  m=co[i];assert m['part']==part and len(rs)==38
  total=lambda k:sum(float(t[k])for t in rs)
  tot=int(total('n'));assert tot==int(m['regular'])+int(m['ep'])
  den=100/int(m['bits'])
  q=dict(i=i,variant=v,cfg=m['cfg'],seq=m['seq'],qp=m['qp'],gain=total('bits')*den,early=total('early')*den,change=100*total('changed')/tot,peak=max(int(t['peak'])for t in rs))
  q.update({'r'+u['task']:float(u['bits'])*den for u in rs});arr.append(q)
 export(tag+'_'+part+'_points',arr)
 z=report(arr,['gain','early','change']+['r'+str(k)for k in range(38)],['variant'])
 for u in z:
  group=[q for q in arr if (q['variant'],q['cfg'])==(u['variant'],u['cfg'])]
  u.update(wins=sum(q['gain']>0 for q in group),worst=min(q['gain']for q in group),best=max(q['gain']for q in group),peak=max(q['peak'] for q in group))
 export(tag+'_'+part+'_summary',z)
 for v,ls in by(z,lambda r:r['variant']).items():print(v,*[f"{r['gain']:+.5f}({r['wins']})"for r in ls])
if __name__=='__main__':calc(sys.argv[1],sys.argv[2])
