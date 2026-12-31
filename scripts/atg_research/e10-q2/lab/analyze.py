from metrics import *
def pd(d,q,k,key,w,c):return d[real(q),real(k),w,c][key]
def costs():
 out=[];sub=[]
 use=idx(get('activity'),'case','bank','part')
 for (scope,c),s in sets.items():
  ks=sum(s.values(),[])
  regular=sum(int(use[k,'1','0']['regular'])for k in ks)
  for v in menu:
   if v['role']in ('subset','control','rest'):continue
   arms=list(map(int,v['arms'].split()))
   sel=[use[k,str(b),str(j)]for k in ks for j,b in enumerate(arms)if b]
   def total(key):return sum(int(x[key]) for x in sel)
   n=total('events');touch=total('loads')
   assert n>0
   out.append(dict(name=v['name'],id=v['id'],scope=scope,cfg=c,n06=v['n06'],n14=v['n14'],bytes=v['bytes_pair'],regular=regular,events=n,active=total('applied'),reads=touch,changed=total('changed'),per_target=touch/n,per_regular=touch/regular,peak=max(int(z['peak'])for z in sel)))
   if v['role']=='pair':
    for j,b in enumerate(arms):
     z=[use[k,str(b),str(j)]for k in ks];g=2+j//4
     tot=lambda key:sum(int(x[key])for x in z)
     sub.append(dict(name=v['name'],bank=b,f=g,part=j%4,label=parts[g][j%4],scope=scope,cfg=c,events=tot('events'),reads=tot('loads'),mean=tot('loads')/max(1,tot('events')),peak=max(int(x['peak'])for x in z),active=tot('applied'),changes=tot('changed')))
 write(tables/'cost.csv',out);write(tables/'cost_tasks.csv',sub)
 original=idx(q1('access'),'cfg','f')
 for t in out:
  if t['scope']!='main':continue
  if t['name']in ('R-06','R-14'):
   o=original[t['cfg'],str(int(t['name'][-2:]))]
   assert t['reads']==int(o['loads'])and t['events']==int(o['n'])and t['changed']==int(o['changed'])
  if t['name'].split('-')[0]in ['R','S','V','K','P']and t['role'if 'role'in t else'name'].endswith(('-06','-14','-Pair')):
   log(t['name'],t['cfg'],round(t['per_target'],3),t['peak'])
def effect():
 dd=idx(get('direct'),'trial','ref','scope','cfg')
 def bd(a,b,w,c):return pd(dd,a,b,'bd_611_pct',w,c)
 add=[];base=[]
 for tag in ['R','S','K','L','T','V','P','H','Abs','Lock','Equal','G']:
  for w,c in sets:
   for x,other in [('06','14'),('14','06')]:
    b=tag+'-'+x;control='R-'+x
    rec=dict(variant=tag,target=x,cfg=c,scope=w,standalone=bd(b,'Current',w,c),delta=bd(b,control,w,c),after_other=bd(tag+'-Pair',tag+'-'+other,w,c),last=bd(tag+'-F',tag+'-No'+x,w,c),alone_full=bd(tag+'-Only'+x,'R-F',w,c) if tag!='R'else 0,after_swap=bd(tag+'-F',tag+'-Only'+other,w,c) if tag!='R'else 0)
    add.append(rec)
 for t in ['R','S','K','L','T','V','P','A','B','J','H','O','D','G','U','Abs','Gate','Lock','Alone','Equal','Sign','SK','KS','ST','TS']:
  for w,c in sets:
   n=t+'-F';pair=t+'-Pair'
   x=dd[real(n),'R-F',w,c];a=dd[real(pair),'R-Pair',w,c]
   base.append(dict(variant=t,cfg=c,scope=w,pair=real(pair),full=real(n),pair_current=bd(pair,'Current',w,c),pair_delta=bd(pair,'R-Pair',w,c),in_full=bd(n,'Rest',w,c),full_current=bd(n,'Current',w,c),full_delta=bd(n,'R-F',w,c),wins_pair=a['wins'],wins_full=x['wins'],ties_pair=a['ties'],ties_full=x['ties'],npoint=int(x['count'])*4))
 write(tables/'increment.csv',add);write(tables/'joint.csv',base)
 b={}
 for t in get('qp'):
  z=tuple(t[k]for k in ('trial','ref','scope','cfg','qp'));b.setdefault(z,[]).append(t)
 write(tables/'qp_mean.csv',[dict(trial=u,ref=v,scope=w,cfg=c,qp=qp,n=len(q),**{s:stats.mean(float(t[s])for t in q)for s in led.BD})for (u,v,w,c,qp),q in b.items()])
def methods():
 for f in groups:
  a=idx(get('dev_summary'),'f','variant')
  for q in get('banks'):
   if q['f']!=str(f):continue
   z=model(q['name'])[3]
   if q['variant']in ['Lock','Abs','Equal','Gate','Alone','Sign']:
    v=next(x['variant']for x in get('choices')if x['f']==str(f)and x['tag']=='S')
    ref=model(f'{axis[f]}_final_'+v)[3]
    assert [x[0]for x in z]==[x[0]for x in ref]
    for j,(x,t)in enumerate(zip(z,ref)):
     assert x[1:5]==[dict(Lock=m,Abs=abs(m),Equal=1,Gate=int(m!=0),Alone=int(i==j%4),Sign=int(m>0)-int(m<0))[q['variant']]for i,m in enumerate(t[1:5])]
if __name__=='__main__':costs();effect();methods()

