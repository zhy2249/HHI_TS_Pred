from native33 import *
import observations33,resource33,rd33,portable33,paper33
def catalog33(save=False):
 ref={x['label']:x for x in tab30('catalog')}
 compact={r['label']:r['digest']for r in tab33('compression')}
 out=[]
 for k in phases:
  b=base33(k);old=ref[b]
  assert old['program']==sign[b]
  out.append(dict(label=k,curve=b,signal=old['signal'],program=sign[k],plan=sha(pub33/'frozen.json'),status='checked'if k!=b else 'reused',points=44,frames=1424,weights=compact[b]if k!=b else old['weights']))
 if save:save33('catalog',out)
 assert tab33('catalog')==[{a:str(b)for a,b in v.items()}for v in out]
def verify():
 catalog33()
 assert lock33()==sha(pub33/'frozen.json')
 for src in [False,True]:jobs33(src,True)
 observations33.audit(None,True);resource33.account(False);rd33.rd33(False);portable33.check33();paper33.write(False)
 print('passed')
if __name__=='__main__':verify()
