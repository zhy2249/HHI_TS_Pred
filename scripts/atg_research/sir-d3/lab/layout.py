from base import *
def prepare():
 a=(meta/'E10Models.inl').read_text().split('State::additive(',1)[1].split('default:',1)[0]
 n45=loadfile(meta/'n45.csv');q0=loadfile(meta/'q.csv');n1=loadfile(meta/'n1.csv')
 indices={int(r['name'][1:]):int(r['slot'])for r in n45 if r['gate'].upper()=='C'}
 seg=(meta/'ZeroLayout.inc').read_text().split('Segment group3[]')[1]
 scales=[1]*354;centers=[0]*354
 for i,b,x in re.findall(r'\{\s*(\d+),\s*(\d+),\s*"(\d+)"',seg):
  centers[int(i)]=int(b)
  for k,s in enumerate(x,int(i)):scales[k]=int(s)
 formula={};cuts={}
 for g0,part in re.findall(r'case (\d+):(.+?)(?=  case |\Z)',a,re.S):
  g0=int(g0)
  m1=re.findall(r'weight<(\d+)>\((\d+), (.*)\);',part)
  m2=re.findall(r'fullScore\[(\d+)\]\[(.*)\];',part)
  for step,key,expr in m1:
   assert scales[int(key)]==int(step);formula[int(key)]=expr
  for key,expr in m2:formula[int(key)+292]=expr
  cuts[g0]=sum(re.search(r'weight<|fullScore\[',l)!=None for l in part.split('if (shortPath)')[0].splitlines())
 assert len(formula)==354 and len(indices)==148
 fr=[0,30,56,86,112,134,292,302,156,171,324,193,-1,342,211,229,350,244,259,274]
 wd=[30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18]
 mrows=[]
 pm=[list(map(int,re.findall('-?[0-9]+',s))) for s in (meta/'m30.h').read_text().splitlines()if s.strip().startswith('{')and s.count(',')>55]
 assert len(pm)==56
 for f,n in enumerate(wd):
  if n==0:continue
  if f in (6,14,10,13):
   fn={6:'Q06_final_Positive',14:'Q14_final_Positive',10:'N4_final_Wide',13:'N5_final_Free'}[f]
   header,*tbl=[list(map(int,x.split()))for x in (meta/fn).read_text().splitlines()];assert len(tbl)==n
   origin=q0 if f in (6,14) else n45
   rules=[r for r in origin if int(r['family'])==header[0]]
  for j in range(n):
   flag='all';cohort='';oid=fr[f]+j;expr=formula[oid]
   if f in (0,1):
    u=pm[fr[f]+j][0]
    ix=u+f*20 if u<20 else (40 if not f else 72)+u-20 if u<52 else (88 if not f else 118)+u-52
    expr=n1[ix]['pred'];cohort=n1[ix]['name'];flag='N1'
   elif f in (6,14,10,13):
    key=tbl[j][0];rule=rules[key];expr=rule['formula'];cohort=rule['name'];flag=rule['gate']
   mrows.append(dict(group=f,local=j,original=oid,field=cohort,condition=flag,expression=expr))
 save('dictionary',mrows)
 lines=[' '.join(map(str,v))for v in (scales,centers,[indices.get(i,-1)for i in range(354)])]
 write(meta/'basis.txt','\n'.join(lines)+'\n')
 k0=idx(at(g,'bvi'),'case')
 counts={};cols=by(nj3('bvi'),lambda r:r['case'])
 addresses=by(at(z,'addresses_bvi3'),lambda v:v['case'])
 qd=idx(q2('inputs'),'case')
 vals=[]
 for i0,x in enumerate(get('bvi')):
  k=x['case'];t0=k0[k,]
  for f in range(20):
   if f==12:continue
   if f<2:pop=keep=[int(t0['SplitFlag'])]if f==0 else list(map(int,[t0[h]for h in ['SplitQtFlag','SplitHvFlag','Split12Flag']]))
   elif f in (10,13):
    subset=[r for r in cols[k]if int(r['family'])==(4 if f==10 else 5)]
    pop=[int(r['count'])for r in subset];keep=[int(r['kept'])for r in subset]
   elif f in [6,14]:
    pop,keep=[list(map(int,qd[k,][a+('2' if f==6 else '3')].split()))for a in ['count','kept']]
   else:
    rr=[r for r in addresses[k]if int(r['first'])==fr[f]]
    pop=[int(rr[0]['events'])if rr else 0];keep=[int(rr[0]['kept'])if rr else 0]
   if f<2:
    assert sum(pop)==sum(int(r['events'])for r in addresses[k]if int(r['first'])==fr[f])
   for slot,(n,b)in enumerate(zip(pop,keep)):
    vals.append(dict(case=k,num=i0,group=f,task=slot,population=n,samples=b,cfg=x['cfg'],role=x['role']))
 save('train_index',vals)
 print(co.Counter(r['group']for r in mrows),sum(r['samples']for r in vals))
if __name__=='__main__':prepare()
