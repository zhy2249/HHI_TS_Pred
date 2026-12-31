from four import *
def probe():
 a=take("probe");arr=[]
 for (i,label),v in by(a,lambda x:(x['i'],x['label'])).items():
  b=co[i];assert b['part']=='select' and len(v)==8
  row=dict(i=i,cfg=b['cfg'],seq=b['seq'],label=label);arr.append(row)
  parts=[float(q['bits'])*100/float(b['bits'])for q in sorted(v,key=lambda w:w['stage'])]
  row.update(total=sum(parts),sig=parts[0],gt=sum(parts[1:]),gt1=parts[1],gt2=sum(parts[2:]))
 export('probe_points',arr)
 roll=report(arr,['total','sig','gt','gt1','gt2'],['label']);export('probe_gain',roll)
 for cfg in ['LB','RA']:
  print(cfg)
  for q in sorted([r for r in roll if r['cfg']==cfg],key=lambda s:-s['total'])[:12]:
   print(q['label'],*[round(q[k],5)for k in ['total','sig','gt']])
if __name__=='__main__':probe()
