from config import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
cat={x['case']:x for x in rows(meta/'catalog.csv')}
def src(g,stage,role='test'):return rows(tables/f'{stage}{g}_{role}.csv')
def pair(r,a=None):
 c=cat[r['case']];q=dict(qp=int(r['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
 for n,b in [('anchor',int(a['bits']if a else r['ref_bits'])),('test',int(r['bits']))]:
  q[n+'_rate_kbps']=b*int(c['fps'])/(1000*int(c['frames']))
  for v in 'yuv':q[n+'_psnr_'+v+'_db']=float(c[v])
 return q
def mean(z,k='bd_611_pct'):return stats.mean(float(t[k])for t in z)
def quick(g,stage):
 p=src(g,stage)
 for c in ['LB','RA']:
  z0={}
  for x in dict.fromkeys(int(t['id'])for t in p):
   zz=[t for t in p if int(t['id'])==x and t['cfg']==c]
   z0[x]=mean([led.sequence_result([pair(w)for w in zz if w['seq']==s])for s in ['BQMall','Johnny']])
  print(c,g,[(label(g,x)[3:],round(v,4)) for x,v in z0.items()if x<8 or x>=50])
  if stage=='A':print('best',[(x-10,round(z0[x],4))for x in sorted(range(10,30),key=z0.get)[:5]])
if __name__=='__main__':
 for s in sys.argv[1:]:quick(int(s[1:]),s[0])
