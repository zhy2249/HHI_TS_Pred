from means import *
def stats():
 x=get('joint');z=idx(x,'case','method','reader')
 labels=['filter','joint','sig','last','pred','lfnst']
 n0={x['case']:int(x['n'])for x in get('scales')}
 methods=get('designs');records=[];views=[];slice0=[];series=[];eff=[]
 totals=idx(get('parts'),'case','version','task')
 for m0 in methods:
  mid=m0['method']
  u={}
  for k,cs in cases.items():
   v=[z[k,mid,str(i)]for i in range(6)];n=n0[k]
   sums=lambda f:sum(int(x[f])for x in v)
   item=dict(case=k,method=mid,seq=cs['seq'],cfg=cs['cfg'],start=cs['start'],qp=cs['qp'],frames=cs['frames'],reference=exp(k),regular=n)
   for name in ['enabled','rows','filter','nonzero','changes','removed','late']:item[name]=sums(name)
   if m0['early']=='1':assert not item['late']
   assert item['filter']>=item['nonzero']and item['rows']>=item['filter']
   item.update(peak=max(int(r['peak'])for r in v),net=item['filter']-item['removed'])
   for a in ['508','567']:item['gain'+a]=100*sum(float(r['save'+a])for r in v)/exp(k)
   for i,w in enumerate(labels):item['share_'+w]=100*float(v[i]['save567'])/exp(k)
   assert int(v[1]['n'])==int(totals[k,'567','9']['n'])and int(v[0]['n'])==int(totals[k,'567','35']['n'])
   for i,j in [(0,35),(1,9),(2,31)]:
    p=totals[k,'567',str(j)]
    if mid=='off':assert abs(float(v[i]['save567'])+float(p['parent_vs_raw']))<1.e-7
    if mid=='replace'and i<2:assert abs(float(v[i]['save567'])+float(p['parent_vs_raw'])-float(p['hist_vs_raw']))<1.e-7
   u[k]=item;records.append(item)
  for (w,c),ks in scopes().items():
   h=head(w,c,ks);mass=weights(ks)
   a=[u[k]for k in ks];den=sum(item['regular'] for item in a)
   r=dict(**h,method=mid,n=den,peak=max(v['peak']for v in a))
   for key in ['enabled','rows','filter','nonzero','changes','removed','late','net']:r[key]=sum(v[key]for v in a)/den
   for key in ['gain508','gain567',*['share_'+l for l in labels]]:r[key]=sum(u[k][key]*mass[k]for k in ks)
   for f in ['508','567']:
    r['improved'+f]=sum(int(v['gain'+f]>1.e-12)for v in a)
    r['equal'+f]=sum(int(abs(v['gain'+f])<=1.e-12)for v in a)
   s0=by(a,lambda q:q['seq']);lst=[mean(y['gain567'] for y in vv)for vv in s0.values()]
   r.update(winseq=sum(q>1e-12 for q in lst),minseq=min(lst),maxseq=max(lst),weakest=min(s0,key=lambda i:mean(x['gain567']for x in s0[i])),minpoint=min(t['gain567']for t in a),maxpoint=max(t['gain567']for t in a))
   sh=[mean(lst[:i]+lst[i+1:])for i in range(len(lst))if len(lst)>1]
   r.update(leave_lo=min(sh)if sh else'',leave_hi=max(sh)if sh else'')
   views.append(r)
   for seq,y in s0.items():series.append(dict(scope=w,cfg=c,method=mid,name=seq,n=len(y),**{k:mean(x[k]for x in y)for k in ['gain508','gain567']},wins=sum(x['gain567']>1e-12 for x in y)))
   for qp,yy in by(a,lambda x:x['qp']).items():
    gg=by(yy,lambda x:x['seq'])
    slice0.append(dict(scope=w,cfg=c,method=mid,qp=qp,n=len(yy),**{k:mean(mean(x[k]for x in ls)for ls in gg.values())for k in ['gain508','gain567']}))
 save('replacement_points',records);save('replacement',views);save('replacement_qp',slice0);save('replacement_seq',series)
 for a in methods:
  g=[q for q in views if q['method']==a['method']and q['scope']in ('LB7','RAC')]
  print(a['method'],a['records'],a['slots'],' / '.join("%.5f %.5f %d/%d %.4f > %.4f net%+.4f"%(q['gain508'],q['gain567'],q['improved567'],q['points'],q['rows'],q['filter'],q['net'])for q in g))
if __name__=='__main__':stats()
