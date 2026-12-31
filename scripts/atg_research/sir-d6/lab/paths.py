from data import *
def tables(part):
 md={x['i']:x for x in load('cohort') if x['part']==part}
 counts=load('counts_'+part)
 assert len(counts)==len(md)
 fields=list(counts[0])[2:8]
 print(dict((k,sum(int(a[k]) for a in counts))for k in fields))
 inputs=load('paths_'+part)
 rows=[]
 for (scope,scale),data in by(inputs,lambda r:(r['span'],r['scale'])).items():
  assert len(data)==len(md)
  for cfg in ('LB','RA'):
   group=by([x for x in data if md[x['i']]['cfg']==cfg],lambda x:md[x['i']]['seq'])
   rates={k:{t:mean(100*float(r[k])/float(md[r['i']]['bits']) for r in z)for t,z in group.items()}for k in list(data[0])[4:]}
   row=dict(span=scope,scale=scale,cfg=cfg,n=len(group),**{k:mean(s.values())for k,s in rates.items()})
   row.update(vs_solo=row['joint']-row['solo'],wins=sum(x>0 for x in rates['joint'].values()),neg_wins=sum(x>0 for x in rates['negative'].values()),solo_wins=sum(x>0 for x in rates['solo'].values()),shared_better=sum(v>rates['solo'][t]for t,v in rates['joint'].items()))
   assert abs(row['joint']-sum(row[k+'_j']for k in ('skip','cbf','coef')))<1e-8
   rows.append(row)
 save('paths_summary_'+part,rows)
 for k,v in by(rows,lambda q:(q['span'],q['scale'])).items():
  print(*k,' '.join(f"{d['joint']:+.5f} {d['negative']:+.5f} {d['solo']:+.5f} {d['wins']}/{d['n']}" for d in v))
 print('base',cohort(counts,lambda r:md[r['i']],lambda r:100*float(r['raw_gain'])/int(md[r['i']]['bits'])))
if __name__=='__main__':tables(sys.argv[1])
