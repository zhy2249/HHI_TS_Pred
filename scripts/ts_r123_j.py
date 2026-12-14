#!/usr/bin/env python3
"""Reconcile consecutive R122 through R142 selected CTU prices, RD searches and actual packets."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import load,verify
from ts_r96_report import audit
from ts_r102_j import logs
from ts_r114_j import fields
from ts_r122_report import read_packets
from ts_r123_report import WORK,R122


def run(name,out,version=123):
    old={123:122,126:123,131:126,136:131,142:136}[version]
    newer=WORK.parent/f'ts_r{version}'
    older=WORK.parent/f'ts_r{old}'
    labels={123:('cb','cr0','cr1'),126:('intra_pb','other_pb','I'),131:('other','one_quiet','two_quiet'),
            136:('skip0','skip1','skip2'),142:('none','one','two')}[version]
    receipts={};states={};programs={};packets={}
    for v,root in ((old,older),(version,newer)):
        binary=load(root/'observed_writer/identity.json')
        m,folder=verify(root/'points'/name/'candidate')
        if m['signature']['programs']!=binary['programs'] or not binary['audit']:raise ValueError('program')
        _,_,receipts[v]=audit(name,v,root/'fixed',root/'native/DecoderApp')
        if 'normal_encoder' not in receipts[v]:raise ValueError('writer unavailable')
        states[v]=logs(folder)
        for tag in ('R109_FINAL','R114_FINAL','R122_FINAL'):
            states[v][tag]=fields(folder,tag)
        if version>=126:states[v]['R123_FINAL']=fields(folder,'R123_FINAL')
        if version>=131:states[v]['R126_FINAL']=fields(folder,'R126_FINAL')
        if version>=136:states[v]['R131_FINAL']=fields(folder,'R131_FINAL')
        if version>=142:states[v]['R136_FINAL']=fields(folder,'R136_FINAL')
        programs[v]=sha(root/'observed_writer/identity.json')
        packets[v]=read_packets(root,v,name)
    if states[old]!=states[version]:raise ValueError('earlier syntax or selected search changed')
    if list(packets[old])!=list(packets[version]):raise ValueError('different order')
    search=states[old]['R85_SEARCH']
    live=fields(folder,f'R{version}_FINAL')
    if not search or set(live)!=set(search) or any(set(t)!=set(live) for t in states[version].values()):
        raise ValueError('different CTU support')
    if {k[0] for k in live}!=set(packets[version]):raise ValueError('missing picture')
    detail=[];total=Counter();hist=Counter()
    for poc,new in packets[version].items():
        before=packets[old][poc]
        addrs=sorted(i for p,i in live if p==poc)
        if addrs!=list(range(len(addrs))):raise ValueError('raster order')
        row=Counter()
        for i in addrs:
            key=poc,i
            d,r,scale,j=search[key]
            if abs(int(d)*float(scale)+int(r)-float(j))>1e-3:raise ValueError('search cost changed')
            data=live[key]
            if len(data)!=18:raise ValueError('missing final price')
            delta=changes=0
            for g,label in enumerate(labels):
                n,a,b,c,ca,cb=data[6*g:6*g+6]
                if a!=ca or b!=cb or not 0<=c<=n:raise ValueError('writer normalization')
                row[label+'_events']+=n
                row[label+'_changed']+=c
                row[label+'_q15']+=b-a
                changes+=c
                delta+=b-a
            row.update(ctus=1,search_D=int(d),search_R_q15=int(r),search_J_per_lambda=float(j)/32768,
                affected=int(changes>0),wins=int(delta<0),losses=int(delta>0),ties=int(delta==0),
                delta_q15=delta,delta_J_per_lambda=delta/32768)
            if delta:hist['gain' if delta<0 else 'loss',abs(delta).bit_length()-1]+=1
        if row['delta_q15']!=new['frac_q15']-before['frac_q15']:raise ValueError('unexpected fee')
        row.update(bits_vs_current=new['total'],**{f'bits_vs_r{old}':new['total']-before['total']})
        total.update(row)
        detail.append(dict(poc=poc,**row))
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'pictures.csv',detail)
    if hist:write_csv(out/'distribution.csv',[dict(direction=k,q15_power=b,count=v) for (k,b),v in sorted(hist.items())])
    publish_text(out/'identity.json',json.dumps(dict(name=name,receipts=receipts,summary=total,
       writers=programs,search_equal=True,scope=f'R{version} minus R{old} actual final CTUs, prior syntax and search equal. Timing excluded.'),
       indent=2)+'\n')
    print(total)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--version',choices=(123,126,131,136,142),type=int,default=123)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.name,a.out,a.version)
