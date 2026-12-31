from fourteen import *
def analyze():
 rows=tab14('shape')
 y={r['i']:r for r in tab13('verified_select')if r['label']=='PrismS'}
 meta=[];desc=[]
 for t,key in enumerate(['original','round','SIMD','both','rank','rank-fast','index','index-fast']):
  typ=[0,0,0,0,1,1,2,2][t];core=[94952,76870,86516][typ];flag=typ*65536+[0,8192,16384,24576,0,24576,0,24576][t]
  desc.append(dict(key=key,flag=flag,vbytes=core,full=124686+core-94952,saved=94952-core))
 for i,l in by(rows,lambda v:v['i']).items():
  z=by(l,lambda v:int(v['off']));assert set(z)==set(d['flag']for d in desc)
  assert all(v['hash']==y[i]['digest'] and abs(float(v['bits'])-float(y[i]['cost']))<.0001 and v['n']==y[i]['n']for v in l),[(i,v['off'],v['hash'],y[i]['digest'])for v in l if v['hash']!=y[i]['digest']][:4]
  if len(z[0])==1:continue
  v=co[i]
  times=lambda group:median(1e9*float(r['secs'])/int(r['n'])for r in z[group]if int(r['cycle']))
  for d in desc:
   assert len(z[d['flag']])==5
   t=times(d['flag']);q=times(0);meta.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],**d,ns=t,original=q,ratio=100*t/q))
 assert len(meta)==64
 r=report(meta,['ns','ratio'],list(desc[0]))
 for d in desc:
  vals=[q['ratio']for q in meta if d['key']==q['key']]
  d.update(lb=mean(vals[0::2]),ra=mean(vals[1::2]),ratio=mean(vals),win=sum(x<100 for x in vals),slowest=max(vals))
  assert abs(d['lb']-next(u['ratio']for u in r if u['key']==d['key'] and u['cfg']=='LB'))<1e-8
  print(d['key'],d['full'],*[round(d[t],3)for t in ('lb','ra','ratio','win','slowest')])
 save14('shape_times',meta);save14('shape_summary',desc)
if __name__=='__main__':analyze()
