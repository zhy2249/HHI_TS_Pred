from means import *
def evidence():
 x=get('posterior');a=by(x,lambda q:q['case']);d=idx(get('points'),'case','method')
 keys=list(x[0])[2:]
 data=[];out=[]
 for k,v in a.items():
  assert len(v)==int(cases[k]['frames'])
  r={j:100*sum(float(q[j])for q in v)/exp(k) for j in keys}
  assert abs(r['quarter']-float(d[k,'all']['weak']))<1.e-8
  assert abs(r['fixed_two']-float(d[k,'all']['extra567']))<1.e-8
  data.append(dict(case=k,**r))
 for (w,c),ks in scopes().items():
  wt=weights(ks)
  z={j:sum(wt[q['case']]*q[j]for q in data if q['case']in ks)for j in keys}
  out.append(dict(**head(w,c,ks),**z))
  if w in ('LB7','RAC','outside','main'):
   print(w,c,*(round(z[j],5)for j in ('fixed_two','one_state','two_state','nine','private37','tree','best_one','best_nine','best_private')))
 save('evidence',out);save('evidence_points',data)
if __name__=='__main__':evidence()
