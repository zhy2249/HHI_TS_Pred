"""Small, self-contained validation of manifests, frozen choices and independent cost aggregation."""
from base import *
def close(a,b,eps=1.e-7):
 assert math.isfinite(float(a)) and abs(float(a)-float(b))<eps,(a,b)
def verify():
 freeze=pointer(meta/'bv_freeze.json')
 for k,v in freeze['provenance'].items():
  assert sha(root/k)==v,k
 assert sha(models/'BV_A4.net')!=sha(models/'BV_D4.net')
 assert len(get('bvi'))==137
 fit,dev=([v for v in get('bvi') if v['fold']==k]for k in ('fit','dev'))
 assert (len(fit),len(dev))==(102,35)
 assert len({v['seq']for v in fit})==23 and len({v['seq']for v in dev})==6
 assert not ({v['seq'] for v in fit}&{v['seq']for v in dev})
 assert len({v['source'] for v in fit+dev})==137
 assert all(v['frames']==v['frames_ok']==v['frames_parsed'] for v in fit+dev)
 assert sum(int(v['frames_ok'])for v in fit+dev)==3110
 assert not ({v['source']for v in get('panel')}&{v['source']for v in fit+dev})
 for i in range(1,5):
  h=get('bv_fit_'+str(i));assert len(h)==102 and {v['id']for v in h}=={v['i']for v in fit}
  assert all(int(v['charged'])<=int(v['available']) and int(v['blocks'])<=3600 for v in h)
 assert {k for k in ['A','D']}==set(freeze['models'])
 active=[r for r in get('bv_selection')if r['picked']=='1'];assert len(active)==1
 pick=active[0]['mix'];assert int(pick)==freeze['mix']
 best=max(get('bv_selection'),key=lambda r:float(r['score']))
 mono=max([r for r in get('bv_selection')if r['mix']in ('0','4')],key=lambda r:float(r['score']))
 assert active[0]==(mono if float(best['score'])-float(mono['score'])<.03 else best)
 for w in get('bv_selection'):
  z={x['id']:sum(float(v['original'])-float(v['c'+w['mix']]) for v in q) for q in by(get('bv_full'),lambda v:v['id']).values()for x in q[:1]}
  for cfg in ['LB','RA']:
   scope=by([x for x in dev if x['cfg']==cfg],lambda v:v['seq'])
   close(w[cfg],mean(mean(100*z[v['i']]/int(v['bits'])for v in group)for group in scope.values()))
  close(w['score'],.5*(float(w['LB'])+float(w['RA'])))
 raw=by(get('bv_test'),lambda v:v['id']);panel=idx(get('panel'),'cid');stats=idx(get('bv_guard'),'id');pts=idx(get('bv_primary'),'cid')
 assert len(raw)==len(pts)==len(panel)==len(stats)==64 and len(get('bv_points'))==320
 for (cid,),r in pts.items():
  xx=raw[cid];p0=panel[cid,];guard=stats[cid,]
  assert len(xx)==38 and len({v['task']for v in xx})==38
  assert sum(int(w['n'])for w in xx)==int(guard['n'])
  den=int(p0['ref_bits'])
  for a,b,key in [('current','original','base'),('current','c'+pick,'total'),('original','c'+pick,'inc')]:
   close(sum(float(v[a])-float(v[b])for v in xx)*100/den,r[key])
  close(float(r['inc']),float(r['first'])+float(r['later']))
  close(float(r['inc']),sum(float(r['N0'+str(k)])for k in range(1,10))+float(r['EP']))
 core={r['cid']for r in get('bv_scope')if r['scope']=='core'}
 for cfg,count in [('LB',28),('RA',16)]:
  rows=[r for r in pts.values() if r['cfg']==cfg and r['cid']in core]
  assert len(rows)==count and all({v['qp']for v in group}=={'22','27','32','37'}for group in by(rows,lambda r:r['seq']).values())
  result=next(x for x in get('bv_show')if x['cfg']==cfg and x['scope']=='core')
  for tag in ['total','inc','base','reg','ep','first','later']:
   close(result[tag],mean(float(r[tag])for r in rows))
  print('nominal',cfg,count,active[0]['tag'],*[round(float(result[k]),6)for k in ['base','total','inc']])
 print('PASS','137 BVI / 3110 frames, 64 historical points, 38 destinations; no BD-rate')
if __name__=='__main__':verify()
