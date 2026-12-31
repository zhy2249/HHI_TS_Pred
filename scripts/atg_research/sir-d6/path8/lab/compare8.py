from eight import *
def calc(part):
 a=tab8('route_'+part)
 blank={t['i']:t for t in tab8('blank_'+part)}
 for r in a:
  k=r['i'];d=co[k];ref=blank[k];assert d['part']==part and int(r['n'])==int(d['regular'])+int(d['ep'])
  if r['mode']=='-1':assert r['digest']==ref['hash']and float(r['value'])==0
  assert abs(float(ref['cost'])-float(ref['original'])-float(r['value'])+float(r['delta']))<.001
  r.update(cfg=d['cfg'],seq=d['seq'],qp=d['qp'],gain=100*float(r['delta'])/int(d['bits']),total=100*float(r['value'])/int(d['bits']),visits=float(r['reads'])/int(r['n']),coverage=float(r['moves'])/int(r['n']))
 pts=report(a,['gain','total','visits','coverage'],['mode','scope','budget'])
 for b in sorted(pts,key=lambda r:(r['cfg'],int(r['mode']))):
  q=[r for r in a if r['mode']==b['mode']and r['cfg']==b['cfg']]
  b.update(wins=sum(r['gain']>0 for r in q),worst=min(r['gain']for r in q),best=max(r['gain']for r in q),clips_hit=sum(int(r['clip'])for r in q))
  print(b['cfg'],b['mode'],*[round(b[k],5)for k in ('gain','total','visits','wins')])
 save8('route_'+part+'_roll',pts)
if __name__=='__main__':
 for k in sys.argv[1:]:calc(k)
