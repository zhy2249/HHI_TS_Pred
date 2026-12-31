from eight import *
def survey():
 a=[]
 titles={int(r['id']):r for r in read(d5/'tables/targets.csv')}
 ctrl={r['i']:r for r in tab7('ptfusion')if r['model']=='one'}
 old={r['i']:r for r in tab7('integrity')}
 for k in ['train','select']:
  for i,rows in by(tab8('trace_'+k),lambda r:r['i']).items():
   assert len(rows)==98 and co[i]['part']==k and all(r['foldhash']==old[i]['digest']for r in rows)
   if k=='select':assert all(r['digest']==ctrl[i]['digest']for r in rows)
   assert abs(float(rows[0]['cost'])-sum(float(z['edge'])for z in rows))<1.e-10 * float(rows[0]['cost'])
   v=co[i];den=int(v['bits'])
   for t,records in by(rows,lambda r:int(r['role'])).items():
    u=titles.get(t,dict(key='B'+str(t-37),label='EP'+str(t-37),unit='EP'))
    s=lambda f:sum(float(z[f])for z in records)/den*100
    a.append(dict(i=i,part=k,seq=v['seq'],cfg=v['cfg'],role=t,name=u['label'],unit=u['unit'],original=s('current'),base=s('current')-s('base'),extra=s('base')-s('edge'),remain=s('edge'),initial=float(records[0]['edge'])*100/den,later=float(records[1]['edge'])*100/den,gap=s('entropy')-s('edge')))
 cols=['original','base','extra','remain','initial','later','gap']
 save8('span8',report(a,cols,['part','role','name','unit']))
 units=[]
 for (i,k),v in by(a,lambda r:(r['i'],r['unit'])).items():
  z=v[0];units.append(dict(unit=k,i=i,part=z['part'],cfg=z['cfg'],seq=z['seq'],**{col:sum(r[col]for r in v)for col in cols}))
 save8('family8',report(units,cols,['part','unit']))
 for c in ('LB','RA'):
  for z in sorted((q for q in tab8('span8')if q['part']=='select'and q['cfg']==c),key=lambda q:-float(q['remain']))[:16]:
   print(c,z['role'],z['name'],*[round(float(z[k]),3)for k in ('remain','base','extra','initial','gap')])
if __name__=='__main__':survey()
