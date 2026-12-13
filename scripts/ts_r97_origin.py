#!/usr/bin/env python3
"""Contrast the first raster site and adjacent non-DC sites within the same native diagonal class."""
import argparse
import json
from collections import Counter
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_fit import TRAIN,PRICE
from ts_r87_pool import fit,project
from ts_r93_exposure import make_reader,collect

WORK=ROOT/'runs/ts_r97'
LABELS=('luma','chroma')


def patch(raw):
    tag='#include "CommonLib/TsTemporal.h"'
    raw=insert_once(raw,tag,tag+f'\n#include "{ROOT}/scripts/ts_r87_observe.h"')
    tag='const unsigned sigCtxId = cctx.sigCtxIdAbs(nextSigPos, coeff, state);\n      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'
    return insert_once(raw,tag,"""const unsigned sigCtxId = cctx.sigCtxIdAbs(nextSigPos, coeff, state);
      const unsigned k = cctx.nstIdx() ? 0u :
          (blkPos==0 ? 1u : (blkPos==1 || unsigned(blkPos)==cctx.width()) ? 2u : 0u);
      CHECK(cctx.width() < 2,"unexpected ordinary TU width");
      sigFlag = TsR87::audit.bin(getCtx(),sigCtxId,cctx.compID()==COMP_Y?0u:1u,k,
                                [&](){return m_binDecoder.decodeBin(sigCtxId);});""")


def summary(name,h,models):
    result=[]
    for f,model in enumerate(models):
        joined=[sum(m[i] for m in model['masses']) for i in range(2)]
        for i in [1,2]:
            nums=Counter(events=0,hits=0,expectation_1024=0,baseline=0,common=0,unrestricted=0,isotonic=0)
            for (c,k,j),(z,o) in h.items():
                if c!=f or i!=k:continue
                def price(q):return z*PRICE[q][0]+o*PRICE[q][1]
                nums.update(events=z+o,hits=o,expectation_1024=(z+o)*(2*j+1),
                            baseline=price(j),common=price(project(joined,j)),
                            unrestricted=price(project(model['masses'][i-1],j)),
                            isotonic=price(project(model['pools'][i-1],j)))
            result.append(dict(name=name,family=LABELS[f],site=('origin' if i==1 else 'first_axes'),**nums))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('names',nargs='+')
    a=p.parse_args()
    if a.build:make_reader(WORK,patch)
    dev={n:collect(n,WORK) for n in TRAIN}
    params=[fit(dev.values(),f,2) for f in range(2)]
    rows=[];loo=[];inputs={}
    for name in a.names:
        hist=collect(name,WORK)
        inputs[name]=sha(WORK/'validated'/name/'ok.json')
        points=summary(name,hist,params)
        rows.extend(points)
        if name in dev:
            only=[v for n,v in dev.items() if n!=name]
            loo.extend(summary(name,hist,[fit(only,f,2) for f in range(2)]))
        print(name,[(label,sum(r['events'] for r in points if r['family']==label),
              round(sum(r['isotonic']-r['baseline'] for r in points if r['family']==label)/32768,3)) for label in LABELS],flush=True)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'prices.csv',rows)
    if loo:write_csv(a.out/'omit.csv',loo)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,models=params,inputs=inputs,
             scope='R92 regular first-diagonal significance, conditional Q15 only'),indent=2)+'\n')


if __name__=='__main__':
    main()
