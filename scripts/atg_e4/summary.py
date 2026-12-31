"""Organize the primary CE figures without oversampling a sequence or counting diagnostics twice."""
from pathlib import Path
from statistics import mean,median
import argparse
import math
import json
from collections import defaultdict
from jcost import rows,balance
from evaluate import check,save,RUN,QPS,sha
from report import ts
from ce import CE

def summary(run,out,partial=False):
    raw=rows(out/'CE_points.csv')
    costs=rows(out/'CE_flow.csv')
    check(len({x['case'] for x in raw})==len(raw)==len(costs),'duplicate')
    scored=[r for r in rows(out/'J.csv') if r['cohort']=='CEnew'] if (out/'J.csv').exists() else []
    jf={x['case']:x for x in scored}
    by=defaultdict(list)
    for p,v in zip(raw,costs):
        name=p['case']
        check(name==v['case'],'order')
        entry=dict(**p,flow=v,j=jf.get(name))
        if entry['j']:
            dest=(run/p['test_source']).parent
            entry['per_pic']=rows(dest/'J.csv')
            entry['bytes']=rows(dest/'detail.csv')
        check((entry['j'] is None)==(p['reuse']=='True'),'audit source')
        by[p['sequence']].append(entry)
    if not partial:
        check(len(raw)==56 and len(scored)==45,'matrix')
        check(sum(x['native_pair']=='True' for x in raw)==2,'native count')
    groups=[]
    for s in ['C','E','CE','unseen_title','same_title',*CE]:
        if s in CE:seqs=[s]
        elif s in ['C','E','CE']:seqs=[name for name,c in CE.items() if c[0] in s]
        else:seqs=[t for t in CE if (t in ['FourPeople','RaceHorsesC','BQMall'])==(s=='unseen_title')]
        base=[v for z in seqs for v in by[z]]
        for side in (['A','B','AB'] if s in ('C','E','CE') else ['AB']):
            for qp in (['all',*map(str,QPS)] if s=='CE' and side=='AB' else ['all']):
                x=[r for r in base if r['cohort'][-1] in side and (qp=='all' or r['qp']==qp)]
                if not x:continue
                assert len({r['case'] for r in x})==len(x)
                jonly=[a for a in x if a['j']]
                flow=[a['flow'] for a in x]
                def f(col):return sum(float(v[col]) for v in flow)
                g=dict(group=s,position=side,qp=qp,points=len(x),reused=len(x)-len(jonly),
                       improved_points=sum(int(z['bit_diff'])<0 for z in x),
                       mean_rate_change=mean(float(z['rate_pct']) for z in x),
                       median_rate_change=median(float(z['rate_pct']) for z in x),
                       worst_rate_change=max(float(z['rate_pct']) for z in x),
                       best_rate_change=min(float(z['rate_pct']) for z in x),
                       pooled_rate_change=100*f('netDelta')/f('baseline'))
                for k in ('frames','improved','unchanged','worse','baseline','q15Delta','idealDelta','integerDelta',
                          'shiftDelta','paddingDelta','payloadDelta','emulationDelta','spsDelta','netDelta','gained','lost'):
                    g[k]=f(k)
                g.update(rho=f('gained')/f('lost') if f('lost') else 'inf',Jpoints=len(jonly))
                fields=('ctus','trees','ctuImproved','ctuWorse','dJctu','dJctuWithTail','dJactual','Jgain','Jloss')
                for k in fields:g[k]=sum(float(a['j'][k]) for a in jonly) if jonly else ''
                if jonly:
                    bill=sum(float(y['lambda_pic'])*int(z['bits0']) for a in jonly for y,z in zip(a['per_pic'],a['bytes']))
                    check(math.isclose(g['Jloss']-g['Jgain'],g['dJactual'],rel_tol=1e-11,abs_tol=1.e-6),'J')
                    ratios=[float(a['j']['weightedRatePct']) for a in jonly]
                    g.update(Jimproved=sum(b<0 for b in ratios),max_Jpct=max(ratios),
                             mean_Jpct=mean(ratios),weighted_Jpct=100*g['dJactual']/bill,
                             Jratio=g['Jgain']/g['Jloss'] if g['Jloss'] else 'inf',
                             maxSearchGap=max(float(a['j']['maxScaledGap']) for a in jonly))
                else:g.update(Jimproved='',max_Jpct='',mean_Jpct='',weighted_Jpct='',Jratio='',maxSearchGap='')
                groups.append(g)
    save(out/'CE_cost_summary.csv',groups)
    if partial:return
    data=rows(out/'CE_curves.csv')
    averages=[]
    for basis in ('HHI','all_bytes'):
        for g in ['C','E','CE','unseen_title','same_title',*CE]:
            def selected(s):
                if g in CE:return s==g
                if g in ('C','E','CE'):return CE[s][0] in g
                return (s in ('FourPeople','RaceHorsesC','BQMall'))==(g=='unseen_title')
            for window in ('A','B','AB'):
                z=[d for d in data if d['rate_basis']==basis and d['cohort'][-1] in window and selected(d['sequence'])]
                check(z and all(t['status']=='complete' for t in z),'incomplete curve')
                averages.append(dict(rate_basis=basis,subset=g,windows=window,curves=len(z),
                   **{m:mean(float(u[m]) for u in z) for m in ts.BD},
                   min611=min(float(u[ts.BD[-1]]) for u in z),max611=max(float(u[ts.BD[-1]]) for u in z)))
    save(out/'CE_means.csv',averages)

def timing(run,out):
    for op,n in [('decode',120),('encode',16)]:
        obs=rows(run/f'timing/{op}_individual.csv')
        check(len(obs)==n,op)
        for z in obs:
            check(sha(run/z['path'])==z['log'],z['path'])
            check(float(z['cpu'])>0 and float(z['wall'])>0 and abs(float(z['cpu'])-float(z['system'])-float(z['user']))<1.e-6,op)
        for section in ('timing','blocks','individual'):
            data=rows(run/f'timing/{op}_{section}.csv')
            if section=='timing':
                for x in data:
                    for d in (0,4):
                        v=sum(float(o['cpu']) for o in obs if int(o['depth'])==d and x['case'] in ('pooled',o['case']))
                        check(math.isclose(float(x[f'cpu{d}']),v,rel_tol=1.e-10),'time sum')
            save(out/f'{op}_{section}.csv',data)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--report',type=Path,required=True)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--timing',action='store_true')
    a=p.parse_args()
    summary(a.run,a.report,a.partial)
    if a.timing:timing(a.run,a.report)
