from parts import *
from functools import lru_cache
import statistics as stats
import math
tasks={4:'末非零系数位置'}
previous={6:'合并标志、索引与高级合并',2:'块跳过标志',5:'变换系数幅值阈值',3:'分量残差与联合色度标志'}
group3={4:'G3_O10',6:'G3_Merge',2:'G3_A2',5:'G3_O13',3:'G3_O09'}
def load(n):return rows(tables/(n+'.csv'))
def groupn(n):return sum((load(f'N{t}_{n}') for t in tasks),[])
def rms(q):return round(q,8)
def table_rows():
 cc0={}
 for x in groupn('summary'):
  key=x['method'],x['ref'],x['cfg']
  if key in cc0:assert cc0[key]==x
  cc0[key]=x
 return cc0
modes=groupn('modes');mode={q['name']:q for q in modes}
assert len(mode)==len(modes)==len(set(r['number']for r in modes))==70
labels={q['name']:q['number']for q in modes}
cfgs=['LB','RA']
for t in tasks:labels[f'R0_G3_N{t}']='G3-N'+str(t)
labels['Current']='Current'
def labkey(x):return labels[x]
def ttag(t,m):return f'N{t}_{m:02}'
def parent(t):return f'R0_G3_N{t}'
def full(t):return ttag(t,63)
def branchname(t,mask):
 if mask==0:return '公共基点'
 if mask<=63:
  return '＋'.join(s for j,s in enumerate(terms[t])if mask&(1<<j))
 return encode(t,mask)[2]
def nmask(t):return (1<<len(targets[t]))-1
def refname(t,m):
 if m==63:return parent(t)
 if m==0:return 'Current'
 if m<=62:
  if m.bit_count()==1:return 'Current'
  if m.bit_count()==5:return full(t)
  return ttag(t,m&(m-1))
 x=m-70
 if x.bit_count()==1:return 'Current'
 if x.bit_count()==nmask(t).bit_count()-1:return full(t)
 return ttag(t,70+(x&(x-1)))
summ=table_rows()
def score(a,b,c):return float(summ[a,b,c]['bd_611_pct'])
def timer():
 f=tables/'timer.csv'
 if not f.exists():return [],[]
 cards=[q for q in rows(f) if q['round']!='warm']
 assert len(cards)==352 and all(q['status']=='0'for q in cards)
 from collections import defaultdict
 z=defaultdict(list);pcs=[];times=[]
 for r in cards:z[r['method'],r['case']].append(r)
 names=sorted(set(a for a,b in z))
 assert len(names)==6
 for m in names:
  for c in cfgs:
   tkeys=[k for k in cat if cat[k]['config']==c]
   n=4 if (m.startswith('R0') or m=='Current'or m.endswith('_63'))else 2
   a0=[]
   for k in tkeys:
    r=z[m,k];s=z['Current',k]
    assert len(set(x['core']for x in r+s))==1 and (len(r)==n or m=='Current')and len(s)==8
    tm=stats.median(float(x['cpu'])for x in r);tr=stats.median(float(x['cpu'])for x in s)
    a=dict(id=labels[m],cfg=c,case=k,sequence=cat[k]['sequence'],qp=cat[k]['qp'],rounds=len(r),core=r[0]['core'],time=tm,ref=tr,ratio=100*tm/tr,peak_kib=max(int(x['kib'])for x in r))
    a0.append(a);pcs.append(a)
   tm=sum(q['time']for q in a0);tr=sum(q['ref']for q in a0)
   arr=[]
   for j in range(1,n+1):
    cpu=lambda lab:sum(stats.median(float(x['cpu'])for x in z[lab,k]if int(x['round'])==j)for k in tkeys)
    arr.append(100*cpu(m)/cpu('Current'))
   top=max(a0,key=lambda q:q['ratio'])
   times.append(dict(id=labels[m],cfg=c,rounds=a0[0]['rounds'],time=tm,ref=tr,ratio=100*tm/tr,low=min(arr),high=max(arr),peak=top['ratio'],worst=top['case'],peak_kib=max(t['peak_kib']for t in a0),**{v:100*sum(q['time']for q in a0 if q['sequence']==v)/sum(q['ref']for q in a0 if q['sequence']==v)for v in ('BQMall','Johnny')}))
 write(tables/'timing.csv',times);write(tables/'clock_points.csv',pcs)
 return times,pcs
def summary():
 times,pc=timer()
 tm=uniq(times,'id','cfg')
 def cpu(id,c,what='ratio'):return tm.get((id,c),{}).get(what,'')
 resources=uniq(load('size'),'name')
 overview=[];regs=[];keep=[];branch=[];combo=[];amount=[];spend=[]
 for t in tasks:
  r=full(t);p0=parent(t)
  chosen=[q for q in modes if int(q['task'])==t]
  for m0 in chosen:
   m=int(m0['mask']);u=m0['name'];g=m0['number'];s=resources[u,]
   d0=refname(t,m)
   q=dict(id=g,family='N'+str(t),scope=m0['scope'],kind={'全':'完全实验','合':'部分联合','单':'单开','减':'删项','对':'基点'}[m0['kind']],on=m0['active'],meaning=branchname(t,m),full=labels[r],ref=labels[d0],mode=m0['mode'],sps='0x%04X'%int(m0['identity']),tables=s['tables'],max_tables=s['max_tables'],bytes=s['model_B'],pixels=s['pixels'],labels=s['labels'],motion=s['motion'])
   for c in cfgs:
    z=summ[u,'Current',c];v=score(u,p0,c)
    q.update({c+'_bd':float(z[metrics[-1]]),c+'_ref':score(u,d0,c),c+'_g3':v,c+'_time':cpu(g,c),c+'_wins':z['wins'],c+'_vs_full':score(u,r,c)if u!=r else 0.})
    regs.append(dict(id=g,cfg=c,model=m0['active'],**{k:z[k]for k in metrics},BQMall=z['BQMall'],Johnny=z['Johnny'],wins=z['wins'],vs_G3=v,vs_full=score(u,r,c) if u!=r else 0.,time=cpu(g,c),peak=cpu(g,c,'peak')))
    if m==63:
     old=score(p0,'Current',c)
     assert v<=0 and float(z[metrics[-1]])<=old
     keep.append(dict(task='N'+str(t),syntax=tasks[t],id=g,cfg=c,old=labels[p0],old_bd=old,new_bd=z[metrics[-1]],direct=v,check='pass',wins=summ[u,p0,c]['wins'],native_time=cpu(g,c),group3_time=cpu(labels[p0],c),tables=q['tables'],model_B=q['bytes']))
   overview.append(q)
  for plane,ls in [('语法',targets[t]),('来源',terms[t])]:
   lim=63 if plane=='来源'else nmask(t)
   def key(n):
    if n==lim:return r
    if not n and plane=='语法':return 'Current'
    return ttag(t,n+(0 if plane=='来源'else 70))
   for j,feature in enumerate(ls):
    bit=1<<j;single=key(bit);drop=key(lim-bit)
    x=dict(task='N'+str(t),scope=plane,branch=groups[t][j]if plane=='来源'else feature.split()[0],meaning=feature,solo=labels[single],without=labels[drop],full=labels[r])
    for c in cfgs:
     cond=[]
     for b in range(lim):
      if b&bit:continue
      u,v=key(b|bit),key(b);value=score(u,v,c)
      cond.append(value)
      combo.append(dict(task='N'+str(t),scope=plane,branch=feature,cfg=c,after=labels[u],before=labels[v],direct=value))
     x.update({c+'_alone':score(single,'Current',c),c+'_add':score(r,drop,c),c+'_remove':score(drop,r,c),c+'_median':stats.median(cond),c+'_wins':sum(d<0 for d in cond),c+'_pairs':len(cond),c+'_time':cpu(labels[single],c)})
    branch.append(x)
  # Real and worst lookup counts for the full family; software tasks retain common collection paths.
  stats0=load(f'N{t}_costs');bb=getbase(t)
  for c in cfgs:
   use=[v for v in stats0 if int(v['mode'])==100*t+63 and v['cfg']==c]
   total=sum(int(v['regular']) for v in {v['case']:v for v in use}.values())
   events=sum(int(v['events'])for v in use if int(v['head'])in bb)
   nreads=sum(int(v['events'])*len(bb[int(v['head'])]['tables'])for v in use if int(v['head'])in bb)
   maxread=max(len(x['tables'])for x in bb.values())
   spend.append(dict(task='N'+str(t),cfg=c,regular=total,events=events,coverage=100*events/total,avg_target=nreads/events,avg_regular=nreads/total,peak=maxread,tests_target=6*nreads/events,tests_regular=6*nreads/total,tests_peak=6*maxread))
 for k,v in [('overview',overview),('results',regs),('acceptance',keep),('branch',branch),('margins',combo),('work',spend)]:write(tables/(k+'.csv'),v)
 print(len(overview),len(regs),len(keep),len(branch),len(combo),len(spend),len(times))
 return overview,regs,keep,branch,combo,spend
if __name__=='__main__':summary()

