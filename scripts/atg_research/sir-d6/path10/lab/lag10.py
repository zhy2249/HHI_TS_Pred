from ten import *
import math
def totals():
 train=tab10('trans_train');dev=tab10('trans_select')
 f=lambda r:(r['feature'],r['axis'],r['scope'])
 taps={}
 for k,v in by(train,f).items():
  assert all(co[x['i']]['part']=='train'for x in v)
  g=sum(float(x['num'])for x in v);h=sum(float(x['den'])for x in v)
  taps[k]=max(-1.5,min(1.5,g/(h+24.)))
 b=[]
 for u in dev:
  q=co[u['i']];assert q['part']=='select'
  a=taps[f(u)];v=lambda a:100*(a*float(u['num'])-.5*a*a*float(u['den']))/(math.log(2)*int(q['bits']))
  b.append(dict(i=u['i'],seq=q['seq'],cfg=q['cfg'],feature=u['feature'],axis=u['axis'],scope=u['scope'],alpha=a,gain=v(a),direct=v(1)))
 x=report(b,['alpha','gain','direct'],['feature','axis','scope']);save10('transfer',x)
 for i in range(4):
  for cfg in ['LB','RA']:
   a=sorted([r for r in x if r['scope']==str(i)and r['cfg']==cfg],key=lambda t:-t['gain'])
   print(i,cfg,' '.join(r['feature']+r['axis']+'=%+.4f(%+.2f)'%(r['gain'],r['alpha'])for r in a[:6]))
if __name__=='__main__':totals()
