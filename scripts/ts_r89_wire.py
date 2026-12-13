#!/usr/bin/env python3
"""Run a separate arithmetic writer and normal receiver for the TS group-odds profile."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_fit import TRAIN
from ts_r85_mirror import compile_mirror
from ts_r85_point import verify,load
from ts_r85_probe import AREA
from ts_r85_verify import paired
from ts_r87_chain import account,receiver
from ts_r87_wire import WORK as R87,recode
from ts_r89_pool import MODEL,evaluate
from ts_r89_probe import WORK,read


def offer(src,trace):
    token='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,token,token+'\n'+trace)
    tag='#if JVET_BJUT_TS_R24_MODE\n    sigGroup = TsNonemptySupport::read(m_binDecoder,groupSupport,groupIndex,cctx.sigGroupCtxId(true));'
    return insert_once(src,tag,"""
    const int remaining=cctx.lastSubSet()-(cctx.minSubPos()>>cctx.log2CGSize());
    if (cctx.noneSigGroup() && remaining>0 && remaining<=63)
    {
      const unsigned id=cctx.sigGroupCtxId(true);
      const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[id];
      const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
      const auto &mass=TsGroupOdds::masses[TsGroupOdds::pool[remaining-1]];
      const auto q=TsBracketOdds::project(j,mass);
      if (q!=j) TsWire::trace.offer(28,id,64*j+32,64*q+32);
    }
""" + tag)


def receive(name):
    rec,folder=verify(WORK/'wire'/name)
    prev,_=verify(R87/'wire'/name)
    original,_,sig,expected,rd=paired(name,'r82')
    exe=WORK/'native/DecoderApp'
    if (sha(exe)!=load(exe.parent/'identity.json')['programs'][exe.name]
        or rec['inputs']['probabilities']!=sha(MODEL)
        or rec['inputs']['sps87']!=prev['outputs']['r87.bin']
        or rec['delta82']!=prev['delta82']+rec['delta']['total']):
        raise ValueError('inconsistent source, model or version')
    dest=WORK/'wire'/name/'received'
    dest.mkdir(exist_ok=True,parents=True)
    inputs=dict(decoder=sha(exe),wire=sha(WORK/'wire'/name/'ok.json'),anchor=original['outputs']['stream.bin'])
    if not (dest/'ok.json').is_file():
        out=Path(tempfile.mkdtemp(prefix='decode_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        log=out/'decode.log'
        with log.open('xb') as fp:
            subprocess.run([str(exe),'-b',str(folder/'r89.bin')],cwd=original['cwd'],env=env,
                           stdout=fp,stderr=subprocess.STDOUT,check=True,timeout=300)
        if ('TS R89 decoder compiled=1 enabled=1' not in log.read_text() or
            check_log(log,sig['frames'],True,True)[0]!=expected):
            raise ValueError('reconstruction or SPS disagrees')
        sync_files([log])
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,
                    outputs={log.name:sha(log)},frames=sig['frames']),indent=2)+'\n')
    checked,p=verify(dest)
    if checked['inputs']!=inputs or check_log(p/'decode.log',sig['frames'],True,True)[0]!=expected:
        raise ValueError('invalid verified output')
    print(name,'received',sig['frames'],'vs R82',rec['delta82'],flush=True)


def report(name):
    receive(name)
    summary,receipts=account(name)
    rec,folder=verify(WORK/'wire'/name)
    total=summary['delta82']+rec['delta82']
    summary.update(delta89=total,pct89=total*100/summary['current_bits'],group_q15=rec['delta']['frac_q15'],
                   group_bits=rec['delta']['total'],group_flush=rec['delta']['flush'],
                   group_escape=rec['delta']['escape'],group_sps=rec['delta']['sps'],writer89='repack')
    receipts['r89']=sha(WORK/'wire'/name/'ok.json')
    receipts['read89']=sha(WORK/'wire'/name/'received/ok.json')
    candidate=WORK/'points'/name/'candidate'
    if (candidate/'ok.json').is_file():
        m,out=verify(candidate)
        ref,path,sig,md,rd=paired(name,'reference')
        pictures,values=check_log(out/'encode.log',sig['frames'],False,True)
        if (any(m['signature'][k]!=v for k,v in sig.items()) or m['outputs']['stream.bin']!=sha(folder/'r89.bin')
            or pictures!=md or any(rd[k][1:]!=values[k][1:] for k in md)
            or check_log(out/'decode.log',sig['frames'],True,True)[0]!=md
            or m['vcl_log_bits']-ref['vcl_log_bits']!=total
            or any(f'TS R89 {s}r compiled=1 enabled=1' not in (out/(s+'.log')).read_text() for s in ('encode','decode'))):
            raise ValueError('normal R89 encode differs')
        summary.update(writer89='normal+repack')
        receipts['writer89']=sha(candidate/'ok.json')
    print(name,total,summary['pct89'],flush=True)
    return summary,receipts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['build','recode','receive','report'])
    p.add_argument('names',nargs='*')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.mode=='build':
        if (WORK/'mirror').exists():
            raise FileExistsError('mirror exists')
        compile_mirror(WORK/'mirror',suffix_offer=offer,build=ROOT/'build/r89')
        return
    if not a.names:
        p.error('missing RA windows')
    rows=[];ids={}
    for name in a.names:
        if a.mode=='recode':
            receiver(name)
            if name not in TRAIN:
                evaluate([name],WORK/'check'/name,False)
            recode(name,dict(work=WORK,model=MODEL,counts={(0,k,j):v for (k,j),v in read(name)[0].items()},
                             pools=load(MODEL)['model']['pools']))
        elif a.mode=='receive':
            receive(name)
        else:
            x,ids[name]=report(name)
            rows.append(x)
    if rows:
        a.out.mkdir(exist_ok=True,parents=True)
        write_csv(a.out/'points.csv',rows)
        publish_text(a.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':
    main()
