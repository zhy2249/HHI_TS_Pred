from play import *
import play as actor,rate
def measure():
 m=idx(get('all_modes'),'short');cores=fixed(m['U6',]['keys']);t9=fixed(m['T9',]['keys'])
 groups={'U6-A':cores&ai,'U6-O':ci-cores,'T9-O':ci-t9,'U6-K':cores&ci,'T9-K':t9&ci,'T9-A':t9&ai}
 deck=[]
 for n,(tag,q)in enumerate(groups.items(),301):
  z=arm(n,tag,q,role='account')
  z=dict(**z,sps='0x%04X'%(0xBA00+n-300),scope_name='SF',origin='',screen=0,parent='C')
  deck.append({k:str(t)for k,t in z.items()})
 write(tables/'factor_plan.csv',deck)
 f=meta/'factor.list';emit([arm(65535,'Current',set())]+deck,f)
 pt=idx(get('rd'),'short','case');meta0=get('cases');extra=get('check_capture');doc=rd(S/'metadata/inputs.json')
 prev=files;prepath=path0
 def getfiles(k):
  if k not in doc or k in windows:return prev(k)
  return Path(doc[k]['file']),S/'traces'/k/'events.dat',doc[k]['md5'],'extra'
 actor.files=getfiles;actor.path0=lambda k:prepath(k)if k in windows else root/'work'/k/'banks.dat'
 for v in extra:
  k=v['case'];source0[k,]=v;catalog0[k,'N1.1-C']=pt['C',k]
 def lane(i):
  return sum((play(q['case'],i+1,deck,'factor',f,lambda z:False)for q in meta0[i::2]),[])
 with cf.ThreadPoolExecutor(2)as th:data=sum(th.map(lane,range(2)),[])
 write(tables/'factor_points.csv',data)
 for q in data:
  k=q['case']
  s={'U6-K':'out4','T9-K':'T9-C','T9-A':'T9-A'}.get(q['short'],'')
  if s and (s,k)in pt:assert int(q['bits'])==int(pt[s,k]['bits'])
 rate.windows={r['case']:r for r in meta0};rate.wds=['main','hold','extra']
 arms=deck+[m[k,]for k in ('A','B','C','T9','U6')]
 df=[dict(name=h,A=h+'-A',B='Current',C=h+'-K',AB=h+'-A',AC=h,BC=h+'-K',ABC=h)for h in ('T9','U6')]
 df+=[dict(name=h+'-original',A=h+'-O',B='Current',C=h+'-K',AB=h+'-O',AC='C',BC=h+'-K',ABC='C')for h in ('T9','U6')]
 rate.calculate(get('factor_points')+[q for q in get('rd')if q['short']in ('A','B','C','T9','U6')],arms,df,'factor_')
if __name__=='__main__':measure()
