from common import *
def view(tag):
 data=take(tag)
 rows=[]
 for (i,label,s),sub in by(data,lambda x:(x['i'],x['label'],x['scale'])).items():
  row={k:co[i][k]for k in ['seq','part','cfg','qp','bits','frames']};row.update(i=i,label=label,scale=s)
  assert len({x['role']for x in sub})==len(sub)==38
  assert sum(int(x['n'])for x in sub)==int(co[i]['regular'])+int(co[i]['ep'])
  w=100/int(row['bits'])
  for x in sub:row['r'+x['role']]=w*float(x['bits'])
  row.update(base=w*sum(float(x['base'])for x in sub),gain=w*sum(float(x['bits'])for x in sub),last=sum(row[f'r{j}']for j in range(10,13)),sig=row['r31'],amp=sum(row[f'r{j}']for j in range(13,17)),ep=row['r37'])
  row['total']=row['base']+row['gain'];row['focus']=row['last']+row['sig']+row['amp']+row['r30'];row['other']=row['gain']-row['focus']
  rows.append(row)
 export(tag+'_points',rows);z=report(rows,['base','gain','total','last','sig','amp','focus','other','ep']+[f'r{j}'for j in range(38)],['label','scale'])
 for q in z:
  l=[r for r in rows if r['label']==q['label']and q['scale']==r['scale']and r['cfg']==q['cfg']]
  q['wins']=sum(r['gain']>0 for r in l);q['lo']=min(x['gain']for x in l)
 export(tag+'_result',z)
 for label,arr in by(z,lambda v:v['label']).items():
  best=max(by(arr,lambda v:v['scale']).values(),key=lambda l:mean(v['gain']for v in l))
  print(label,best[0]['scale'],' | '.join(' '.join(f"{v[k]:+.5f}" for k in ('gain','last','sig','amp','other'))for v in best))
 if tag.startswith('P'):
  for cfg in ['LB','RA']:
   q={int(r['label'].split('_')[1]):r for r in z if r['cfg']==cfg and r['scale']=='0.75' and r['label'].endswith('_4')}
   print('effects',cfg,[(k,round(q[1][k]-q[0][k],5),round(q[2][k]-q[0][k],5),round(q[3][k]-q[0][k],5))for k in ('gain','last','sig','amp','other')])
if __name__=='__main__':view(sys.argv[1])
