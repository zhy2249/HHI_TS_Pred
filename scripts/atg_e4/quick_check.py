"""Offline cross-checks for E4 result tables, independent of media and workbooks."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean
import sys

from evaluate import ROOT,QPS,check
import ce
sys.path.insert(0,str(ROOT/'scripts'))
import ts_results_ledger as ledger

def read(root,name):
    with (root/(name+'.csv')).open('r',encoding='utf-8') as f:return list(csv.DictReader(f))

def same(a,b):
    check(abs(float(a)-float(b))<=1.e-8*max(1,abs(float(b))),(a,b))

def test(root,main):
    prefix='CE_' if main else ''
    sample=read(root,prefix+'points')
    cost=read(root,prefix+'flow')
    curves=read(root,prefix+'curves')
    one=read(root,prefix+'single_qp')
    check(len(cost)==len(sample),'rate count')
    if main:
        check({(r['sequence'],int(r['skip']),int(r['qp'])) for r in sample}==set(ce.plan()),'CE matrix')
        check(len(sample)==56 and len(curves)==28 and len(one)==56,'CE counts')
    table={}
    for a,b in zip(sample,cost):
        key=(a['cohort'],a['sequence'],a['depth'],int(a['qp']))
        check(a['case']==b['case'] and a['qp']==b['qp'],'case')
        for col in ledger.METRICS:
            for kind in ('anchor','test'):a[kind+'_'+col]=float(a[kind+'_'+col])
            if col!='rate_kbps':same(a['anchor_'+col],a['test_'+col])
        a['qp']=int(a['qp'])
        if main or a['cohort'] in ('fit','screen'):
            check(key not in table,key)
            table[key]=a
        net=int(b['netDelta'])
        check(net==int(a['bit_diff'])==int(a['filet'])-int(a['file0'])==int(b['final'])-int(b['baseline']),'rate')
        same(net,sum(float(b[x]) for x in ('idealDelta','integerDelta','paddingDelta','emulationDelta','spsDelta')))
        same(a['anchor_rate_kbps'],int(b['baseline'])*int(a['fps'])/int(a['frames'])/1000)
        same(a['test_rate_kbps'],int(b['final'])*int(a['fps'])/int(a['frames'])/1000)
    for result in curves+one:
        key=(result['cohort'],result['sequence'],result['depth'])
        pts=[dict(table[key+(qp,)]) for qp in QPS]
        if result['rate_basis']=='all_bytes':
            for x in pts:
                for t,f in [('anchor','file0'),('test','filet')]:x[t+'_rate_kbps']=int(x[f])*int(x['fps'])/int(x['frames'])/1000
        obs=(ledger.qp_result(pts,int(result['qp'])) if 'qp' in result else ledger.sequence_result(pts))
        check(obs['status']==result['status'],key)
        if obs['status'] in ('complete','calculated'):
            for col in ledger.BD:same(obs[col],result[col])
    print(prefix or 'catalog',len(sample),'points',len(curves),'curves across both rate bases',len(one),'QP checks')
    if main:
        selected=read(root,'estimates')
        for tag in ('C','E','CE'):
            t=next(a for a in selected if a['scenario']=='short' and a['subset']==tag)
            y=[a for a in curves if ce.CE[a['sequence']][0] in tag and a['rate_basis']=='HHI']
            for k in ledger.BD:same(mean(float(a[k]) for a in y),t[k])

def run(root):
    test(root,False)
    if (root/'CE_points.csv').exists():test(root,True)
    count=147364324800
    for row in read(root,'separation'):
        count-=int(row['skipped'])+int(row['collisions'])
        check(count==int(row['retained']),'count')
    check(2**37<count<=169201100880<=2**38,'38 bits')
    for z in read(root,'retention'):
        check(float(z['lossLo'])<=float(z['loss'])<=float(z['lossHi']),'bounds')
    for z in read(root,'J'):
        same(z['dJactual'],float(z['Jloss'])-float(z['Jgain']))
        check(int(z['ctus']) in (256,264,896,1920),'layout')
    print('E4 read-only checks passed')
if __name__=='__main__':
    run(ROOT/'docs/experiments/results/atg_e4_20261214' if len(sys.argv)==1 else Path(sys.argv[1]))
