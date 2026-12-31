from eight import *
def roll():
 points=tab8('pressure_sweep')
 assert len(points)==300
 cases={(r['i'],r['amp']):r for t in ('sweep','scale')for r in tab8('policy_'+t)if r['id']=='2'}
 for u in points:
  m0=co[u['i']];assert m0['part']=='select'
  if int(u['id'])<2:assert u['digest']==cases[u['i'],'256'if u['id']=='0'else'352']['digest']
  u.update(cfg=m0['cfg'],seq=m0['seq'],gain=100*float(u['delta'])/int(m0['bits']),full=100*float(u['value'])/int(m0['bits']),satRate=100*int(u['sat'])/int(u['steps']))
 z=report(points,['gain','full','satRate'],['id'])
 for v in z:
  a=[u for u in points if v['cfg']==u['cfg']and u['id']==v['id']]
  v.update(win=sum(r['gain']>0 for r in a),worst=min(r['gain']for r in a))
 save8('pressure',z)
 for k,r in by(z,lambda v:v['id']).items():print(k,*[round(q[j],6)for q in r for j in ('gain','win','satRate')])
if __name__=='__main__':roll()
