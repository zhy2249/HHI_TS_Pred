"""Independent, video-free reconstruction of all full and single-QP BD results."""
from pathlib import Path
import csv
import math
import argparse
import statistics as st
from collections import defaultdict
from analyze import ROOT,ledger,check,BD


def records(d,name):
    with (d/(name+'.csv')).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tables',type=Path,default=ROOT/'docs/experiments/results/atg_e3_20261214')
    d=p.parse_args().tables
    runs={r['source_file']:r for r in records(d,'rd_points')}
    check(len(runs)==420,'incomplete catalog')
    key=lambda r:tuple(r[i] for i in ('phase','test','anchor','sequence'))
    rows=defaultdict(list)
    for pair in records(d,'pairing'):
        for name in ('test','anchor'):
            meta=runs[pair[name+'_source']]
            check(meta['method']==pair[name] and meta['sequence']==pair['sequence'] and
                  meta['qp']==pair['qp'] and meta['verified']=='True','paired identity')
            check(math.isclose(int(meta['bytes'])*8*int(meta['fps'])/int(meta['frames'])/1000,
                               float(meta['rate_kbps']),rel_tol=1e-13),'size')
            for c in ledger.METRICS:
                check(meta[c]==pair[name+'_'+c],'tuple changed')
        if pair['fixed_reconstruction']=='True':
            check(runs[pair['test_source']]['recon_sha256']==runs[pair['anchor_source']]['recon_sha256'],'freeze')
        pair['qp']=int(pair['qp'])
        for a in ('test','anchor'):
            for c in ledger.METRICS:pair[a+'_'+c]=float(pair[a+'_'+c])
        rows[key(pair)].append(pair)
    def verify(ref,value):
        check(ref['status']==value['status'],ref)
        for col in BD:
            if ref[col]=='':check(value[col]=='',col)
            else:check(abs(float(ref[col])-value[col])<1e-9,col)
    by=defaultdict(list)
    for r in records(d,'sequence_bdrate'):
        verify(r,ledger.sequence_result(rows[key(r)]))
        by[key(r)[:3]+('all',)].append(r)
    for r in records(d,'qp_bdrate'):
        verify(r,ledger.qp_result(rows[key(r)],int(r['qp'])))
        by[key(r)[:3]+(r['qp'],)].append(r)
    for r in records(d,'summary'):
        group=[v for v in by[key(r|{'sequence':''})[:3]+(r['qp'],)] if v['sequence'] in r['scope'].split()
               and v['status'] in ('complete','calculated')]
        check(int(r['n'])==len(group),'count')
        for col in BD:
            if group:check(abs(st.mean(float(e[col]) for e in group)-float(r[col]))<1e-9,'average')
            else:check(r[col]=='','absent')
    check(len(rows)==175 and len(records(d,'qp_bdrate'))==700 and len(records(d,'summary'))==330,'coverage')
    print('Verified 420 measurements, 175 curves, 700 QP entries, 330 summaries.')
if __name__=='__main__':
    main()
