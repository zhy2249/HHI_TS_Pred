from flexibility import *
import statistics as st
from pathlib import Path
import math
D=here.parents[1]/'docs/experiments/atg_sir_shared';D.mkdir(parents=True,exist_ok=True)
baseD=here.parents[1]/'docs/experiments/results/atg_sir_shared'
def avg(r,i):return st.mean(float(x[i])for x in r)
def matching(rows,**v):return [x for x in rows if all(str(y)==x[f] for f,y in v.items())]
def cost_example():
 k=lb[1]
 a,b=subset(lb[0]),subset(k)
 U,T=get(a,b);_,T1=more(a,b,U,T,alternate(a)['wire'],alternate(b)['wire'])
 r0,r1=rates2(T),rates2(T1)
 j=np.flatnonzero(b['num']==6483)[0];row=b[j]
 y=[row['y'+str(i)]for i in range(3)];p=[row['p'+str(i)]for i in range(3)]
 gridq=gridset(b[j:j+1])[0]
 assert gridq[50]>np.linalg.norm(y)+20
 save(F8/'example.json',dict(title='PartyScene',start=320,qp=32,poc=int(row['poc']),tu=6483,order='coordinates 0,1,2',axes=y,pred=p,levels=gridq[:51].tolist(),state=int(row['st']),addr=int(alternate(b)['wire'][j]),old=r0[j].tolist(),new=r1[j].tolist()))
def outputs():
 agg=[]
 for k in cohorts:
    z=next(v for v in csvread(legacy/'catalog.csv')if v['title']==lbl(k)['title']and int(v['start'])==lbl(k)['start']and int(v['qp'])==lbl(k)['qp'])
    agg.append(dict(**z,usage='existing data only, offline analysis',priorBins='Sig,gt1'if k in dev+test else'none'))
 write(F8/'catalog.csv',agg)
 e=csvread('early.csv');p=csvread('partitions.csv');tab=[]
 for k in paths:
    for phase in ['opposite','chronology']+(['noParty']if k==ra else[]):
        for n in [1,2,4,8]:
            d=matching(p,title=lbl(k)['title'],channel=lbl(k)['channel'],fold=phase,classes=n)
            assert len(d)==5
            z=dict(**lbl(k),fold=phase,budget=n,map=d[0]['tag'],mean=avg(d,'common'),private=avg(d,'separate'),training=avg(d,'train_common'),best=avg(d,'train_single'),**{r['target']:float(r['common'])for r in d})
            tab.append(z)
            if phase=='opposite'and n>=4:print(z['title'],n,'%.7f %.7f'%(z['mean'],z['private']))
 write('compact.csv',tab)
 active=csvread('bin_sum.csv');rows=[]
 for s in ('raw','w1','p3'):
    for k in ('all','inter0','intra0','first'):
        for name in ['wire','base','rawCount','last','space','orient','mass','shared','joint','dummy']:
            sub=matching(active,scope=k,startmodel=s,label=name);assert len(sub)==6
            val=[v for v in sub if v['fold']=='transfer']
            rows.append(dict(origin=s,scope=k,cue=name,overall=avg(sub,'change'),dev=avg(sub[2:],'change'),transfer=avg(val,'change'),BQ=float(val[0]['change']),Johnny=float(val[1]['change']),BQvsLog=float(val[0]['vs_logged']),JohnnyvsLog=float(val[1]['vs_logged']),positive=sum(float(r['change'])>0 for r in sub)))
 write('entropy.csv',rows)
 z=csvread('choice_bills.csv');fields=['title','start','frames','qp','bits','channel','fit','template','source','tariff']
 q=list(k for k in z if k['template']=='contrast' and k['source']=='wire')
 write('unit_price.csv',q)
 rows=[]
 for u in csvread('pricing.csv'):
    a={n:u[n]for n in fields}
    if a['template']!='contrast' or a['source']!='wire':continue
    t=matching(q,**a);assert len(t)==int(u['n'])
    for j in sorted(set(int(r['poc'])for r in t)):
        xx=matching(t,poc=j);N=len(xx)
        col={v:sum(float(r[v])for r in xx)for v in ['before','bill','after_q','after_pq','after_tq','after']}
        qsum=(col['bill']-col['after_q']);ps=(col['after_q']-col['after_pq']+col['after_tq']-col['after'])/2
        ts=(col['after_q']-col['after_tq']+col['after_pq']-col['after'])/2
        rows.append(dict(**a,poc=j,n=N,E=col['before']-col['bill'],Q=qsum,P=ps,T=ts,search=col['bill']-col['after'],joint=col['before']-col['after']))
 write('byframe.csv',rows)
 for k in ['pricing','cascades','scores','bin_sum','bin_cost','early']:
    t=csvread(k+'.csv');q=[x for x in t if k=='cascades' or (k=='pricing' and x['template']=='contrast'and x['source']in ['prior','wire','total','mass','density','dq','axis','extent','dummy'])or(k=='scores'and x['source']=='wire')or(k.startswith('bin_')and x['scope']=='all'and x['label']in ['wire','base','shared','dummy','mass'])or(k=='early'and x['features']in ['G','F','GF'])]
    write(k+'_short.csv',q)
if __name__=='__main__':cost_example();outputs()
