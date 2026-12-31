from ledger import *
sys.path.insert(0,str(m/'scripts'))
import ts_results_ledger as led
from functools import lru_cache
caseindex={r['case']:r for r in rows(meta/'catalog.csv')}
def rdrow(r,a,q):
 out=dict(qp=int(r['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
 for k,v in [('anchor',a),('test',r)]:
  out[k+'_rate_kbps']=int(v['bits'])*int(q['fps'])/(int(q['frames'])*1000)
  for comp in 'yuv':out[k+'_psnr_'+comp+'_db']=float(q[comp])
 return out
def load(cfg):
 return {(t['seq'],int(t['qp']),int(t['mask']),int(t['scope'])):t for k,q in caseindex.items() if q['config']==cfg for t in rows(root/'replay'/k/'points.csv')}
def pair(data,m0,parent,f,title):
 arr=[]
 for qp in (22,27,32,37):
  t=data[title,qp,m0,f];a=data[title,qp,parent,f if parent else -1]
  assert t['case']==a['case'] and t['reference']==a['reference']==caseindex[t['case']]['source']
  vals=rdrow(t,a,caseindex[t['case']]);arr.append(vals)
 return arr
def quick(cfg):
 v=load(cfg)
 def metric(test,ref,f):
  return stats.mean(led.sequence_result(pair(v,test,ref,f,t))['bd_611_pct']for t in ('BQMall','Johnny'))
 for m0 in [1,2,4,8,15]:
  b=0 if m0==15 else 15-m0
  a=[metric(m0,0,g) for g in range(20)]
  c=[metric(15,b,g)for g in range(20)]
  print(cfg,codes[m0],*[round(k,4)for k in (metric(m0,0,-1),metric(15,b,-1),a[12],c[12])],[(g,round(a[g],4))for g in sorted(range(20),key=lambda g:a[g])[:4]],[(g,round(c[g],4))for g in sorted(range(20),key=lambda g:c[g])[:4]])
if __name__=='__main__':
 for c in sys.argv[1:]:quick(c)
