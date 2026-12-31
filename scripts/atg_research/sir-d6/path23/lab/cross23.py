from twentythree import *
def reportcross(save=True):
 a=tab23('cross_select');assert len(a)==16*25
 ref={(v['i'],v['model']):v for v in tab21('mix')if v['idx']=='9'}
 base={i:sum(int(z['splitBits'])for z in g[:2])for i,g in by(tab22('frames_select'),lambda z:z['i']).items()}
 d={};points=[]
 for q in a:
  ix=(q['id'],q['period'],q['variable'])
  if ix not in d:d[ix]={v['i']:v for v in tab23(f'root_r{ix[1]}_{ix[2]}_select')if v['id']==ix[0]}
  i=q['i'];r=co[i];u=ref[i,'0'];b=q['base'];p=ref[i,b]
  if b=='0'and q['mean']=='1':
   v=d[ix][i];assert all(q[k]==v[k]for k in ['cost','digest','payload']),(i,v,q)
  rate=lambda t,s:100*(float(t)-float(s))/int(r['bits'])
  tag=f"{q['id']}-r{q['period']}-m{q['mean']}-p{q['pack']}"
  fixed=int(tab20('realloc')[int(b)]['fixed'])+int(q['bank'])+int(q['width'])*47*3+272+637+796+45+108
  points.append(dict(tag=tag,id=q['id'],i=i,base=b,seq=r['seq'],cfg=r['cfg'],qp=r['qp'],fixed=fixed,adapt=int(q['adapt']),obj=int(q['object']),cost=rate(u['cost'],q['cost']),payload=rate(u['payload'],q['payload']),first=rate(u['first'],q['first']),start2=rate(base[i],q['anchor']),same=rate(p['payload'],q['payload']),sameCost=rate(p['cost'],q['cost'])))
 res=report(points,['cost','payload','first','start2','same','sameCost'],['tag','base','fixed','obj','adapt'])
 for (k,tag),v in by(res,lambda r:(r['base'],r['tag'])).items():
  if save:print(k,tag,v[0]['fixed'],v[0]['adapt'],*[round(r[t],5)for t in ['payload','same']for r in v])
 for key,z in [('cross_points',points),('cross_summary',res)]:
  if save:save23(key,z)
  else:assert tab23(key)==[{k:str(v)for k,v in r.items()}for r in z]
if __name__=='__main__':reportcross()
