#!/usr/bin/env python3
"""Small, signed short-window records. This does not integrate incomplete QP curves."""
import argparse
import json
import math
from pathlib import Path
import re
import statistics

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_fixed_quality_bridge import value
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r82_speed import registered_stream
from ts_r85_probe import AREA
from ts_r85_point import load,verify
from ts_r85_verify import compare,paired


def quality(folder,frames,rd):
    text=(folder/'encode.log').read_text()
    matches=re.findall(r'^\s*(\d+)\s+a\s+([0-9.]+)\s+(.*)$',text,re.M)
    if len(matches)!=1 or int(matches[0][0])!=frames:
        raise ValueError('missing summary')
    rate=float(matches[0][1])
    yuv=[value(x) for x in matches[0][2].split()[4:7]]
    for i,v in enumerate(yuv):
        if not math.isclose(v,statistics.mean(value(x[i+1]) for x in rd.values()),abs_tol=1e-10):
            raise ValueError('inconsistent PSNR summary')
    return rate,dict(zip(('Y','U','V'),yuv))


def ra(name):
    vals=compare(name,AREA/'wire',True)
    m,ref,sig,_,rd=paired(name,'reference')
    rate,yuv=quality(ref,sig['frames'],rd)
    h=load(AREA/'wire'/name/'ok.json')
    fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',next(
        Path(p) for p in sig['inputs'] if p.endswith('/'+sig['sequence']+'.cfg')).read_text(),re.M)[1])
    if abs(rate-m['vcl_log_bits']*fps/sig['frames']/1000)>0.000051:
        raise ValueError('rate denominator differs')
    hashes={key:sha(AREA/'points'/name/key/'ok.json') for key in ('reference','r82')}
    writer='arithmetic replay and independent decoder'
    if (AREA/'points'/name/'candidate/ok.json').is_file():
        c,s,common,images,costs=paired(name,'candidate')
        ct,vv=quality(s,sig['frames'],costs)
        if (sig!=common or vv!=yuv or c['outputs']['stream.bin']!=h['outputs']['r85.bin'] or
            c['vcl_log_bits']!=m['vcl_log_bits']+vals['r85_vs_current_bits']):
            raise ValueError('normal encoder diverged')
        hashes['candidate']=sha(AREA/'points'/name/'candidate/ok.json')
        writer='instrumented normal encoder, mirror and independent decoder'
    return (dict(name=name,qp=sig['qp'],frames=sig['frames'],fps=fps,
                 current_kbps=m['vcl_log_bits']*fps/sig['frames']/1000,
                 r82_kbps=vals['r82_bits']*fps/sig['frames']/1000,
                 r85_kbps=(vals['r82_bits']+vals['r85_delta_bits'])*fps/sig['frames']/1000,
                 **yuv,matched_pictures=vals['poc_md5'],evidence=writer),
            dict(receipts=hashes,source={Path(k).name:v for k,v in sig['inputs'].items()},
                 wire=sha(AREA/'wire'/name/'ok.json'),received=sha(AREA/'wire'/name/'received/ok.json')))


def lb(old):
    name='BQMall_s256_q37'
    register=load(old/'docs/experiments/results/r82_target/normal_receiver/identity.json')['points']
    record=next(x for x in register if x['name']==name)
    streams,expected=registered_stream(old,record)
    path=old/'runs/ts_rd_reference'/name/'reference'
    original,ref=verify(path)
    arm=AREA/'points/LB_BQMall_s256_n32_q37/candidate'
    m,native=verify(arm)
    sig=m['signature']
    inputs={Path(k).name:v for k,v in original['signature']['identity'].items() if k.endswith(('.cfg','.yuv'))}
    if inputs!={Path(k).name:v for k,v in sig['inputs'].items()}:
        raise ValueError('LB identity mismatch')
    for k in ('start','frames','qp','sequence'):
        if sig[k]!=original['signature'][k]:
            raise ValueError('LB window changed')
    _,rd=check_log(ref/'encode.log',32,False,False)
    pics,test=check_log(native/'encode.log',32,False,True)
    if (sha(streams['r82'])!=sha(native/'stream.bin') or expected!=pics or
        check_log(native/'decode.log',32,True,True)[0]!=expected or any(rd[k][1:]!=test[k][1:] for k in rd)):
        raise ValueError('low delay changed')
    _,yuv=quality(ref,32,rd)
    bits=sum(int(e[0]) for e in rd.values())
    if (m['vcl_log_bits']-bits)!=8*(m['file_bytes']-streams['current'].stat().st_size):
        raise ValueError('LB accounting differs')
    return dict(name=name,inputs=inputs,base=record,frames=32,qp=37,**yuv,
                reference=sha(path/'ok.json'),candidate=sha(arm/'ok.json'),
                r82_and_r85_stream_sha256=sha(native/'stream.bin'),file_bytes=m['file_bytes'],
                current_bits=bits,r82_and_r85_bits=m['vcl_log_bits'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--old',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    rows=[];ids={}
    for n in a.names:
        row,ids[n]=ra(n)
        rows.append(row)
    write_csv(a.out/'ra.csv',rows)
    publish_text(a.out/'receipts.json',json.dumps(ids,indent=2)+'\n')
    if a.old:
        publish_text(a.out/'lb.json',json.dumps(lb(a.old),indent=2)+'\n')
    print(len(rows),'RA points checked')
