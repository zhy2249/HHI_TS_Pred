#!/usr/bin/env python3
"""Observe two true reference support grids at the normal R69 skip bin and verify the analytic transition predictor."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import re
import struct
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_grid_fit import native_table
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_r77_gate import build
from ts_r80_rank import insert_once

RECORD=struct.Struct('=16i')


def collector(work,observer_header=None,finish_ctu=False):
    seal=ROOT/'runs/ts_r77/sealed_temporal_only';recipe=json.loads((seal/'ok.json').read_text())
    if recipe['inputs']['revision']!='ea60e53919638d69e015811c2a4af618e0dccb41' or '-DJVET_BJUT_TS_FIXED_PREDICTOR=0' not in recipe['inputs']['compiler_features']:
        raise ValueError('unregistered R69 receive implementation')
    w=work/'collector';w.mkdir(exist_ok=True)
    src=seal/'source-tree';base=seal/'build';common=src/'source/Lib/CommonLib'
    native=(common/'TsTemporal.h').read_text()
    header=re.sub(r'^#include "(\w+.h)"',r'#include "CommonLib/\1"',native,flags=re.M)
    header=insert_once(header,'#include <cstdlib>','#include <cstdlib>\n#include <array>\n#include <cstdio>\n#include <unistd.h>')
    observer_header=observer_header or ROOT/'scripts/ts_r81_transition.h'
    tag='#if JVET_BJUT_TS_R69\ntemplate<class F> inline unsigned onlineSkip'
    header=insert_once(header,tag,'#include "'+str(observer_header)+'"\n'+tag)
    tag='  gateOverride=TsTemporalOnline::combine(reference,learned,state.skipOuter)+1;'
    header=insert_once(header,tag,tag+'\n  const unsigned selectedTransitionRow=gateOverride-1;')
    tag='  if(band<5)state.evidence[0][band]='
    header=insert_once(header,tag,'  transitionObservation.record(region,band,raw,selectedTransitionRow,value);\n'+tag)
    native_header=w/'Temporal.h';publish(native_header,header)
    def patch(s):
        s=insert_once(s,'#include "CommonLib/TsTemporal.h"',f'#include "{native_header}"')
        if finish_ctu:
            start=s.index('void CABACReader::coding_tree_unit(');end=s.index('\n}\n',start)
            if 'return;' in s[start:end] or 'coding_tree(cs, partitioner, cuCtx);' not in s[start:end]:
                raise ValueError('current CTU completion no longer follows all of its residuals')
            s=s[:end]+'\n  TsTemporal::transitionObservation.finish();'+s[end:]
        return s
    exe=w/'DecoderApp'
    if not exe.is_file():build(src,base,w,patch)
    inputs=dict(binary=sha(exe),base=recipe['inputs']['revision'],library=sha(base/'lib/libDecoderLib.a'),
                reader=sha(w/'CABACReader.cpp'),temporal=sha(native_header),observer=sha(observer_header))
    publish(w/'identity.json',json.dumps(inputs,indent=2)+'\n')
    return exe


def collect(name,exe,work):
    sums=Counter();observations=Counter();witness=Counter();by_poc=Counter();price=native_table()
    m,anchor=read_arm(folder(name),'reference');frames=m['signature']['frames']
    location=ROOT/'runs/ts_r69/wire'/name;stream=location/'wire_m28.bin'
    if sha(location/'wire_m0.bin')!=sha(anchor/'stream.bin'):raise ValueError('R69 source and reference differ')
    dest=work/name;dest.mkdir(exist_ok=True);log=dest/'decode.log';ok=dest/'ok.json'
    original=dict(reference=sha(folder(name)/'reference/ok.json'),active_stream=sha(stream),observer=sha(exe))
    if ok.is_file():
        old=json.loads(ok.read_text())
        if old['inputs']!=original or any(sha(dest/k)!=v for k,v in old['files'].items()):raise ValueError('signed transition observation changed')
        return old
    read,write=os.pipe();env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))};env['HHI_R81_FD']=str(write)
    with log.open('wb') as dst:proc=subprocess.Popen([str(exe),'-b',str(stream)],env=env,stdout=dst,stderr=subprocess.STDOUT,pass_fds=(write,))
    os.close(write)
    try:
        with os.fdopen(read,'rb') as fp:
            while data:=fp.read(RECORD.size):
                poc,n,valid,z,a,b,o,first,older,trend,band,native,row,bit,cost,basecost=RECORD.unpack(data)
                if not 0<=poc<frames or not 0<n<=1024 or bit not in (0,1) or not 0<=row<512 or not 0<=native<512:
                    raise ValueError('unexpected native R69 gate')
                if price[row,bit]!=cost or price[native,bit]!=basecost:raise ValueError('native selected price differs')
                drift=int(first>older)-int(first<older)
                if valid:
                    if valid!=1 or band==5:raise ValueError('missing a promised causal reference')
                    witness[z,a,b,o,n,first,older,trend]+=1
                elif any((z,a,b,o,first,older,trend)):raise ValueError('missing history must leave the price unchanged')
                sums['gates']+=1;sums['two_references']+=valid;sums['nonzero_trend']+=int(trend!=0)
                sums['inverted_drift']+=int(trend!=0 and trend!=drift);sums['ignored_drift']+=int(drift!=0 and trend==0)
                sums['r69_paid_frac']+=cost;sums['native_frac']+=basecost
                by_poc[poc,valid,trend,bit]+=1
                observations[valid,trend,drift,band,n.bit_length()-1,row,bit]+=1
        if proc.wait():raise ValueError('normal R69 transition receiver failed')
    finally:
        if proc.poll() is None:proc.terminate();proc.wait()
    md,rd=check_log(anchor/'encode.log',frames,False,False)
    if check_log(log,frames,True,False)[0]!=md:raise ValueError('different active receiver reconstruction')
    proof=dest/'counts.txt';proof.write_text(''.join(' '.join(map(str,(*key,n)))+'\n' for key,n in sorted(witness.items())))
    lean=subprocess.check_output(['lake','env','lean','--run','CheckSupportTransition.lean',str(proof)],cwd=ROOT/'lean',text=True).strip()
    h=dest/'hist.csv'
    with h.open('w') as f:
        f.write('valid,direction,drift,band,log2_area,base_row,bin,count\n')
        for key,n in sorted(observations.items()):f.write(','.join(map(str,(*key,n)))+'\n')
    detail=[dict(poc=i,known=k,direction=t,bin=b,count=n) for (i,k,t,b),n in sorted(by_poc.items())]
    write_csv(dest/'pictures.csv',detail)
    files={k:sha(dest/k) for k in ('decode.log','counts.txt','hist.csv','pictures.csv')};sync_files(dest/k for k in files)
    rc=dict(name=name,inputs=original,files=files,lean=lean,frames=frames,native_picture_bits=sum(int(v[0]) for v in rd.values()),
            metrics={k:sums[k] for k in ('gates','two_references','nonzero_trend','inverted_drift','ignored_drift','r69_paid_frac','native_frac')})
    publish(ok,json.dumps(rc,indent=2)+'\n');return rc


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args();w=a.work.resolve();out=a.out.resolve()
    w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True);exe=collector(w)
    data=[collect(n,exe,w) for n in a.names]
    write_csv(out/'coverage.csv',[dict(name=r['name'],frames=r['frames'],native_bits=r['native_picture_bits'],**r['metrics']) for r in data])
    publish(out/'identity.json',json.dumps(dict(collector=sha(w/'collector/identity.json'),observations=[
        dict(name=n,receipt=sha(w/n/'ok.json'),lean=r['lean']) for n,r in zip(a.names,data)]),indent=2)+'\n')


if __name__=='__main__':
    main()
