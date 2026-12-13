#!/usr/bin/env python3
"""Validate matched-build RA timing controls, or compare a new LB encoding against a prior R82 receipt."""
import argparse
import json
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_window import sha
from ts_r82_speed import registered_stream
from ts_r85_point import load,verify
from ts_r85_verify import paired
from ts_r89_probe import WORK


def coding(name,points=WORK/'points'):
    ref,path,sig,expected,rd=paired(name,'reference')
    roles={}
    for role in ('candidate','control'):
        m,base=verify(points/name/role)
        pics,test=check_log(base/'encode.log',sig['frames'],False,True)
        if (pics!=expected or check_log(base/'decode.log',sig['frames'],True,True)[0]!=pics or
            any(rd[k][1:]!=test[k][1:] for k in rd) or any(m['signature'][k]!=v for k,v in sig.items())):
            raise ValueError('encoding condition or quality mismatch')
        if role=='control' and ref['outputs']['stream.bin']!=m['outputs']['stream.bin']:
            raise ValueError('control does not reproduce official Current')
        if role=='candidate':
            wire,_=verify(WORK/'wire'/name)
            if m['outputs']['stream.bin']!=wire['outputs']['r89.bin']:
                raise ValueError('candidate differs from paid replay')
        roles[role]=m
    v=roles['candidate']
    b=roles['control']
    if (v['signature']['programs']!=b['signature']['programs'] or v['boot']!=b['boot']
        or v['affinity']!=b['affinity'] or len(b['affinity'])!=1):
        raise ValueError('timing program, boot or core differs')
    times={k:r['times']['encode'] for k,r in roles.items()}
    return dict(name=name,frames=sig['frames'],affinity=v['affinity'],programs=v['signature']['programs'],
                boot=v['boot'],times=times,ratio=100*times['candidate']['cpu']/times['control']['cpu'],
                receipts={k:sha(points/name/k/'ok.json') for k in roles},
                note='single matched build pair; use additional crossover pairs for a time claim')


def lb(old,name):
    m,path=verify(WORK/'points'/name/'candidate')
    sig=m['signature']
    key=f"{sig['sequence']}_s{sig['start']}_q{sig['qp']}"
    if sig['frames']!=32 or sig['configuration']!='LB':
        raise ValueError('expected independent low-delay 32-frame job')
    inputs={Path(k).name:h for k,h in sig['inputs'].items()}
    records=load(old/'docs/experiments/results/r82_target/normal_receiver/identity.json')['points']
    registration=next(x for x in records if x['name']==key)
    streams,pics=registered_stream(old,registration)
    base=streams['current'].parent
    ref=load(base.parent/'ok.json')
    if inputs!={Path(k).name:h for k,h in ref['signature']['identity'].items() if k.endswith(('.yuv','.cfg'))}:
        raise ValueError('LB input differs')
    expected,rd=check_log(base/'encode.log',32,False,False)
    received,test=check_log(path/'encode.log',32,False,True)
    if (received!=pics or expected!=pics or check_log(path/'decode.log',32,True,True)[0]!=pics
            or any(rd[k][1:]!=test[k][1:] for k in rd) or m['outputs']['stream.bin']!=sha(streams['r82'])):
        raise ValueError('normal low-delay stream differs')
    for arm in ('encode','decode'):
        if f'TS R89 {arm}r compiled=1 enabled=0' not in (path/f'{arm}.log').read_text():
            raise ValueError('RA profile not off')
    return dict(name=name,inputs=inputs,receipt=sha(WORK/'points'/name/'candidate/ok.json'),
                frames=len(pics),r82=registration,stream=m['outputs']['stream.bin'],file_bytes=m['file_bytes'],
                current_bits=sum(int(x[0]) for x in rd.values()),r89_bits=m['vcl_log_bits'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--old',type=Path)
    p.add_argument('--points',type=Path,default=WORK/'points')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    result=lb(a.old.resolve(),a.name) if a.old else coding(a.name,a.points.resolve())
    publish_text(a.out,json.dumps(result,indent=2)+'\n')
    print(a.name,result.get('ratio',result.get('file_bytes')))
