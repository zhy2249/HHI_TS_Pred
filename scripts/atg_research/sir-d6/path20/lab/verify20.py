from twenty import *
import confirm20,price20,sparseprice20,charge20,merge20
def verify():
 assert all(sha(work20/r['name'])==r['sha']and (work20/r['name']).stat().st_size==int(r['size'])for r in tab20('artifacts'))
 assert (work20/'index.u16').read_bytes()==merge20.coords()[0].astype('<u2').tobytes()
 for x in ['train','select']:
  d={r['i']:r for r in tab20('stats_'+x)if r['stream']=='1'and r['task']=='0'}
  assert all(int(z['n'])==int(co[z['i']]['regular'])and z['digest']==d[z['i']]['hash']for z in tab20('joint_'+x))
 assert len(tab20('trial'))==675 and len(tab20('realloc_raw'))==775 and len(tab20('recover'))==350
 assert len(tab20('confirm_select'))==125 and len(tab20('confirm_check'))==175
 price20.score('recover',False);sparseprice20.price(False);charge20.rate('realloc',False)
 confirm20.verify(False)
 print('recovery, joint costs, storage and frozen replay summaries verified')
if __name__=='__main__':verify()
