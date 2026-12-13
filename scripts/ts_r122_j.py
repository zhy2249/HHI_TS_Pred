#!/usr/bin/env python3
"""Match R114 and R122 searches and account for the selected CTU syntax in Q15."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import verify,load
from ts_r96_report import audit
from ts_r102_j import logs
from ts_r114_j import fields
from ts_r122_report import PRIOR,WORK,read_packets


def run(name,out):
    signed={};headers={};programs={};packet={}
    for version,root in ((114,PRIOR),(122,WORK)):
        binary=load(root/'observed_writer/identity.json')
        record,folder=verify(root/'points'/name/'candidate')
        if not binary['audit'] or record['signature']['programs']!=binary['programs']:
            raise ValueError('wrong observed writer')
        _,_,signed[version]=audit(name,version,root/'fixed',root/'native/DecoderApp')
        if 'normal_encoder' not in signed[version]:raise ValueError('not an ordinary search')
        headers[version]=dict(**logs(folder),R109_FINAL=fields(folder,'R109_FINAL'),R114_FINAL=fields(folder,'R114_FINAL'))
        programs[version]=sha(root/'observed_writer/identity.json')
        packet[version]=read_packets(root,version,name)
    if headers[114]!=headers[122]:raise ValueError('search, skipped TU or earlier syntax differs')
    search=headers[122]['R85_SEARCH']
    pair=fields(folder,'R122_FINAL')
    if not search or set(pair)!=set(search) or any(set(m)!=set(search) for m in headers[122].values()):
        raise ValueError('CTU layout differs')
    detail=[];total=Counter();hist=Counter()
    if set(p for p,_ in search)!=set(packet[122]) or list(packet[114])!=list(packet[122]):
        raise ValueError('different picture order')
    for poc,live in packet[122].items():
        old=packet[114][poc]
        row=Counter()
        ids=sorted(addr for p,addr in search if p==poc)
        if ids!=list(range(len(ids))):raise ValueError('not raster order')
        for addr in ids:
            key=poc,addr
            d,r,scale,j=search[key]
            if abs(int(d)*float(scale)+int(r)-float(j))>1e-3:raise ValueError('search RD scaling')
            row.update(search_D=int(d),search_R_q15=int(r),search_J_per_lambda=float(j)/32768)
            data=pair[key]
            if len(data)!=24:raise ValueError('unexpected cost group')
            change=active=0
            for i,tag in enumerate(('intra_pb','other_pb','intra_slice')):
                n,a,b,c,replaced,ca,cb,cc=data[8*i:8*i+8]
                if not (a==ca and b==cb and c==cc and 0<=replaced<=n):raise ValueError('RD normalisation')
                row[tag+'_events']+=n
                row[tag+'_changed']+=replaced
                row[tag+'_level_q15']+=b-a
                row[tag+'_residual_q15']+=c-b
                row[tag+'_total_q15']+=c-a
                active+=replaced
                change+=c-a
            row.update(ctus=1,affected=int(active>0),wins=int(change<0),losses=int(change>0),ties=int(change==0),
                       delta_q15=change,delta_J_per_lambda=change/32768)
            if change:hist['gain' if change<0 else 'loss',abs(change).bit_length()-1]+=1
        if row['delta_q15']!=live['frac_q15']-old['frac_q15']:raise ValueError('picture Q15 mismatch')
        row.update(bits_vs_current=live['total'],bits_vs_r114=live['total']-old['total'])
        total.update(row)
        detail.append(dict(poc=poc,**row))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'pictures.csv',detail)
    if hist:write_csv(out/'distribution.csv',[dict(direction=k,q15_power=b,count=v) for (k,b),v in sorted(hist.items())])
    publish_text(out/'identity.json',json.dumps(dict(name=name,receipts=signed,summary=total,search_equal=True,
        writers=programs,scope='Actual paired CTUs, identical search J. Final syntax delta J/lambda is the changed Q15 charge divided by 32768. No timing from this arm.'),
        indent=2)+'\n')
    print(total)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.name,a.out)
