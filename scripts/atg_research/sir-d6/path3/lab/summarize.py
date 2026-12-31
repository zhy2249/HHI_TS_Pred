from proj import *
def process(tag,expected):
 a=take(tag);rows=[]
 for (i,key),vs in by(a,lambda x:(x['i'],x['key'])).items():
  m=co[i];den=int(m['bits'])
  assert len(vs)==38 and sum(int(x['n'])for x in vs)==int(m['regular'])+int(m['ep'])
  row={k:m[k]for k in ['i','cfg','seq','qp','bits','frames']}
  row['key']=key
  row['gain']=sum(float(q['extra'])for q in vs)*100/den
  row['early']=sum(float(q['early'])for q in vs)*100/den
  row['late']=sum(float(q['late'])for q in vs)*100/den
  row['affected']=sum(int(q['altered'])for q in vs)*100/sum(int(q['n'])for q in vs)
  row.update({'r'+q['role']:float(q['extra'])*100/den for q in vs})
  rows.append(row)
 assert len(rows)==expected*len({v['key']for v in rows})
 groups=report(rows,['gain','early','late','affected']+['r'+str(j)for j in range(38)],['key'])
 for v in groups:
  chosen=[q for q in rows if (q['cfg'],q['key'])==(v['cfg'],v['key'])]
  v['wins']=sum(q['gain']>0 for q in chosen);v['min']=min(q['gain']for q in chosen);v['max']=max(q['gain']for q in chosen)
 export(tag+'_points',rows);export(tag+'_summary',groups)
 for g in sorted(by(groups,lambda x:x['key']).values(),key=lambda group:-mean(x['gain']for x in group)):
  print(g[0]['key'],*(f"{v['cfg']} {v['gain']:+.5f} {v['wins']}/{v['n']}" for v in g))
if __name__=='__main__':process(sys.argv[1],int(sys.argv[2]))
