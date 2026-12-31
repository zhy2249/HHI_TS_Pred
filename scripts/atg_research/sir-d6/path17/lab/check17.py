from learn17 import *
def compare(codes,label='score',save=True):
 orig={r['i']:r for r in tab16('trial')if r['model']=='Z4_71'and r['engine']=='384'}
 out=[]
 for code in codes:
  known={r['i']:r for r in tab17('base_select'+code[:3])}
  spec=tab17('screen_'+code)
  for q in tab17('check_'+code):
   i=q['i'];v=co[i];num=int(q['num']);u=orig[i]
   if num<0:
    assert q['hash']==known[i]['hash']
    k='none';reg='0';prec=clocks='0'
   else:
    r=spec[num];k=r['feature'];reg=r['reg'];prec=r['prec'];clocks=r['clocks']
   rel=lambda key:100*(float(q[key])-float(u['bits' if key=='cost'else key]))/int(v['bits'])
   out.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],code=code,num=num,feature=k,reg=reg,prec=prec,clocks=clocks,loss=rel('cost'),byte=rel('payload'),ep=rel('ep')))
 if not out:raise ValueError(codes)
 names='code num feature reg prec clocks'.split();fields='loss byte ep'.split()
 agg=report(out,fields,names);clips=report(out,fields,names+['seq'])
 for r in agg:
  v=[q['byte']for q in clips if q['code']==r['code']and q['num']==r['num']and q['cfg']==r['cfg']]
  r.update(low=min(v),high=max(v),win=sum(x<0 for x in v))
 if save:
  save17(label,agg);save17(label+'_clips',clips);save17(label+'_points',out)
 for code in codes:
  rows=by([r for r in agg if r['code']==code],lambda r:r['num'])
  for k,r in sorted(rows.items(),key=lambda x:mean(y['byte']for y in x[1]))[:5]:
   print(code,k,r[0]['feature'],*[round(t[j],6)for j in ['loss','byte','high']for t in r])
 return agg
if __name__=='__main__':compare(sys.argv[1:])

