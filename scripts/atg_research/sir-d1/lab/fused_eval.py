from means import *
def main():
 data=get('fusions');methods=idx(get('models'),'name');u=by(data,lambda x:(x['case'],x['method']))
 assert len(data)==64*10*len(methods)
 obs=[];asets=idx(get('scales'),'case');qs=idx(get('availability'),'case')
 for (k,name),items in u.items():
  assert len(items)==10
  c=cases[k];t0=sum(int(r['events']) for r in items);assert t0==int(asets[k,]['n'])
  old=dict(case=k,seq=c['seq'],cfg=c['cfg'],window=c['window'],method=name,frames=c['frames'],qp=c['qp'],start=c['start'],current=exp(k),events=t0)
  for y in ('seen','queries','family','fold','nonzero','y_sensitive','corrected','moved','amb508','amb567','single_row'):
   old[y]=sum(int(r[y])for r in items)
  for y in ('seq508','low508','high508','seq567','low567','high567','sig','shared'):old[y]=100*sum(float(r[y])for r in items)/exp(k)
  if methods[name,]['early']=='1':assert not old['y_sensitive']
  if methods[name,]['known']=='1'or qs[k,]['full']=='1':assert old['amb508']==old['amb567']==0
  assert old['amb567']+old['single_row']==old['corrected']
  if old['amb567']==0:assert abs(old['sig']+old['shared']-old['low567'])<1e-8
  obs.append(old)
 base=idx(get('points'),'case','method')
 for r in obs:
  if (r['case'],r['method'])in base:
   prv=base[r['case'],r['method']]
   for k in ('508','567'):assert abs(float(prv['extra'+k])-r['seq'+k])<1e-8
  if r['method']=='all':assert r['queries']==int(base[r['case'],'all']['queries'])
 save('fused_points',obs);out=[];sep=[];comp=[]
 for (w,c),ks in scopes().items():
  v=weights(ks)
  for (n,),model in methods.items():
   a=[z for z in obs if z['method']==n and z['case']in ks]
   den=sum(q['events']for q in a)
   u0=dict(**head(w,c,ks),model=n,slots=model['slots'],records=model['records'],events=den)
   for k0 in 'seen queries family fold y_sensitive nonzero corrected moved'.split():u0[k0]=sum(q[k0]for q in a)/den
   for ver in ['508','567']:
    lo='low'+ver;hi='high'+ver;seq='seq'+ver
    missing=sum(q['amb'+ver]for q in a)
    u0['amb'+ver]=missing
    for key in (lo,hi,seq):u0[key]=sum(v[q['case']]*q[key]for q in a)
    u0['gain'+ver]=u0[lo]if not missing else''
    u0['pos'+ver]=sum(q[lo]>0 for q in a);u0['neg'+ver]=sum(q[hi]<0 for q in a)
   for key in ('sig','shared'):u0[key]=sum(v[q['case']]*q[key]for q in a)if not u0['amb567'] else''
   ss=by(a,lambda q:q['seq'])
   vals=[mean(i['low567']for i in y)for y in ss.values()]
   u0['winseq']=sum(z>0 for z in vals);u0['worst']=min(vals);u0['best']=max(vals)
   if len(vals)>1:
    l=[mean(vals[:i]+vals[i+1:])for i in range(len(vals))]
    u0['leave_min']=min(l);u0['leave_max']=max(l)
   else:u0['leave_min']=u0['leave_max']=''
   out.append(u0)
   if w in ['main','LB7','RAC','outside']:
    for seq,rows0 in ss.items():sep.append(dict(scope=w,cfg=c,model=n,sequence=seq,points=len(rows0),avg_lo=mean(x['low567']for x in rows0),avg_hi=mean(x['high567']for x in rows0),wins=sum(x['low567']>0 for x in rows0)))
    for qp,rows0 in by(a,lambda q:q['qp']).items():
     bys=by(rows0,lambda q:q['seq'])
     comp.append(dict(scope=w,cfg=c,model=n,qp=qp,points=len(rows0),**{z:mean(mean(x[z]for x in b)for b in bys.values())for z in ['low567','high567','low508','high508']}))
 save('unified',out);save('sequence',sep);save('slices',comp)
 for (n,) in methods:
  print(n,' / '.join('%.5f:%.5f %d/%d %.3f'%(y['low567'],y['high567'],y['pos567'],y['points'],y['fold']) for y in out if y['model']==n and y['scope']in ['LB7','RAC']))
if __name__=='__main__':main()
