from play import *
import rate
def post():
 # Retest: relative usefulness of complementary tables, no changes to stored cells.
 base=fixed(members['T9-C',]['keys'])|fixed('A08 A09')
 subs={'U1':'','U2':'C16','U3':'C12 C16','U4':'C16 C21','U5':'A15','U6':'A15 C16','U7':'C15 C16'}
 zs=[]
 for k,l in subs.items():
  for j,title in enumerate(['SF','N1','Six','Full']):
   q=arm(187+len(zs),k if j==0 else title+'-'+k,base|fixed(l),scope=j,role='posthoc')
   q=dict(**q,screen=0,sps='0x%04X'%(0xb900+len(zs)),scope_name=title,parent='C'if j==0 else title+'-C',origin='')
   zs.append({x:str(v)for x,v in q.items()})
 write(tables/'post_plan.csv',zs)
 sm=meta/'post.list';emit([arm(65535,'Current',set())]+zs,sm)
 def lane(i):return sum((play(k,5+i*2,zs,'follow',sm,lambda q:q['scope']=='0')for k in list(windows)[i::2]),[])
 with cf.ThreadPoolExecutor(2)as th:points=sum(th.map(lane,range(2)),[])
 write(tables/'post_points.csv',points)
 orig=[t for t in plans if t['short'] in ('A','B','C','N1-C','Six-C','Full-C','T9','N1-T9','Six-T9','Full-T9')]
 rate.calculate(get('post_points')+[s for s in get('points')if s['short']in {t['short']for t in orig}],zs+orig,[],'post_')
 for q in get('post_overview')[:28]:
  if q['scope'] in ('0','3'):print(q['short'],*[round(float(q[d+'_'+c+'_extra']),5)for d in rate.wds for c in rate.cfgs])
if __name__=='__main__':post()
