#!/usr/bin/env python3
"""Attribute paired integer prices on verified Current streams; final decision always stays Current."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess

from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT, build_reader
from ts_r20_results import read_arm, write_csv, publish
from ts_r20_window import sha

FAMILIES = ['group','significance','sign','gt1','parity','gt-even','Rice remainder','bypass sign']
SUPPORT = ['both small','one small','both large equal','both large different','group']
COSTS = ('aa','ba','ab','bb','anchor','test')
COVER = ('tus','groups','significant_groups','singletons','regular_nonzero','hit_anchor','hit_r20',
         'lower_cheaper','lower_dearer','higher_cheaper','higher_dearer','different_cut')


def diagnostic(out, build):
    path=ROOT/'source/Lib/DecoderLib/CABACReader.cpp'
    txt=path.read_text()
    start='  m_binDecoder.tsAudit=TsAudit::begin(tu,compID,getCtx());'
    end='  TsAudit::end(tu,compID,getCtx());'
    if txt.count(start)!=1 or txt.count(end)!=1:
        raise ValueError('native TU hook moved')
    txt=txt.replace('void CABACReader::residual_codingTS(',f'#include "{ROOT}/scripts/ts_r22_attribution.h"\nvoid CABACReader::residual_codingTS(')
    txt=txt.replace(start,'  m_binDecoder.tsAudit=TsR22::begin(tu,compID,getCtx());')
    txt=txt.replace(end,'  TsR22::end(tu,compID,getCtx());')
    build_reader(txt,build,out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path,help='case directories containing verified reference/ok.json')
    p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--compare-r20',type=Path,help='original per-picture fixed-q Writer prices')
    args=p.parse_args()
    work=args.work.resolve();work.mkdir(exist_ok=True,parents=True)
    diagnostic(work,args.build.resolve())
    grouped=[];coverage=[];fingerprints=[]
    before={}
    if args.compare_r20:
        for x in csv.DictReader(args.compare_r20.open()):
            key=(x['sequence'],int(x['start']),int(x['qp']),int(x['poc']),int(x['component']))
            before[key]=(int(x['anchor_frac']),int(x['test_frac']))
    seen={}
    for case in args.cases:
        receipt,anchor=read_arm(case.resolve(),'reference')
        sig=receipt['signature'];base={k:sig[k] for k in ('sequence','start','qp')}
        log,trace=[work/f'{case.name}.{s}' for s in ('log','trace')]
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        with log.open('w') as f,trace.open('w') as g:
            subprocess.run([str(work/'DecoderApp'),'-b',str(anchor/'stream.bin')],env=env,stdout=f,stderr=g,check=True)
        if check_log(log,32,True,True)[0]!=check_log(anchor/'encode.log',32,False,False)[0]:
            raise ValueError('readback mismatch')
        for line in trace.read_text().splitlines():
            f=line.split()
            if f[0]=='R22_C':
                poc,comp,fam,hood,direction,*costs=map(int,f[1:])
                aa,ba,ab,bb,ra,rb=costs
                m2=(ba-aa)+(bb-ab);p2=(ab-aa)+(bb-ba);adapt=(rb-bb)-(ra-aa)
                if m2+p2+2*adapt!=2*(rb-ra):
                    raise ValueError('price decomposition')
                row=dict(**base,poc=poc,component=comp,family=FAMILIES[fam],support=SUPPORT[hood],direction=direction,
                         **dict(zip(COSTS,costs)),map2=m2,path2=p2,adapt=adapt)
                grouped.append(row)
                key=(sig['sequence'],sig['start'],sig['qp'],poc,comp)
                a,b=seen.get(key,(0,0));seen[key]=(a+ra,b+rb)
            elif f[0]=='R22_N':
                poc,comp,*values=map(int,f[1:])
                if len(values)!=len(COVER):raise ValueError('coverage')
                coverage.append(dict(**base,poc=poc,component=comp,**dict(zip(COVER,values))))
        fingerprints.append(dict(**base,stream=sha(anchor/'stream.bin'),decoder=sha(work/'DecoderApp'),
                                 raw=sha(trace),decoded=sha(log),pictures=32))
    if before and seen!=before:
        raise ValueError('native decoder attribution and independent paired Writer estimates differ')
    out=args.out;out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'coverage.csv',coverage)
    # Fine-grained cells remain local. The durable table uses the first picture and the rest separately.
    write_csv(work/'cells.csv',grouped)
    sums={}
    for row in grouped:
        key=tuple(row[k] for k in ('sequence','start','qp','component','family','support','direction'))+(int(row['poc']==0),)
        values=sums.setdefault(key,[0]*9)
        for i,k in enumerate((*COSTS,'map2','path2','adapt')):values[i]+=row[k]
    keys=('sequence','start','qp','component','family','support','direction','first')
    write_csv(out/'attribution.csv',[dict(zip((*keys,*COSTS,'map2','path2','adapt'),(*k,*v))) for k,v in sorted(sums.items())])
    publish(out/'identity.json',json.dumps(dict(points=fingerprints,scale=32768,writer_cells_matched=len(before),
            frozen_parent_price='actual TU entrance',crossed_cells='diagnostic fixed pass boundaries'),indent=2)+'\n')


if __name__=='__main__':main()
