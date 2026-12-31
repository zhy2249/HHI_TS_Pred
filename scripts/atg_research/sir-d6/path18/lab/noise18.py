from eighteen import *
wk=work18;dist=pub18;srcdir=lab18;take=tab18;export=save18;tb=tb18
def run():
 a=take('times');v=[]
 for cid,data in by(a,lambda q:q['cid']).items():
  d={(x['label'],int(x['cycle'])):float(x['cpu'])for x in data}
  for mode in ['Byte18','Wave18','Swift18']:
   base='Pair17'
   ratios=[100*d[mode,n]/d[base,n]for n in range(1,7)]
   loo=[]
   for l in range(1,7):
    s=lambda method:median(d[method,k]for k in range(1,7)if k!=l)
    loo.append(100*s(mode)/s(base))
   s=lambda method:median(d[method,k]for k in range(1,7))
   q=data[0]
   v.append(dict(cid=cid,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],label=mode,ratio=100*s(mode)/s(base),median_ratio=median(ratios),min_ratio=min(ratios),max_ratio=max(ratios),min_loo=min(loo),max_loo=max(loo),faster=sum(x<100 for x in ratios)))
 export('sensitivity',v)
 for label,data in by(v,lambda q:q['label']).items():
  print(label,len(data),*[round(mean(q[k]for q in data),4)for k in ('ratio','median_ratio','min_loo','max_loo')],sum(q['faster']for q in data))
 c=take('ctc');d0={(x['label'],x['cid']):int(x['bits'])for x in c}
 rows=[]
 for c1 in c:
  if c1['label']not in ('Byte18','Wave18','Swift18'):continue
  for k in ['Current','567','A4','Sum512','Pair17']:
   ref=d0[k,c1['cid']];rl=int(c1['bits'])
   rows.append(dict(cfg=c1['cfg'],seq=c1['seq'],qp=c1['qp'],variant=c1['label'],ref=k,ref_bits=ref,new_bits=rl,saved=ref-rl,pct=100.*(rl/ref-1)))
 export('point_differences',rows)
if __name__=='__main__':run()
