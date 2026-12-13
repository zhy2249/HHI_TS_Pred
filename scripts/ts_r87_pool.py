#!/usr/bin/env python3
"""Fit monotone first-hit odds by pooling adjacent discordant masses and check a Lean certificate."""
import argparse
import gzip
import json
import math
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE,TRAIN
from ts_r85_point import verify,load
from ts_r87_probe import WORK,table

LABELS=('TS','Y_transform','C_transform')


def counts(name):
    m,d=verify(WORK/'hist'/name)
    return table(gzip.decompress((d/'counts.gz').read_bytes()))


def fit(hist,family,size=15):
    values=[[512,512] for _ in range(size)]
    for data in hist:
        for (f,k,j),(z,o) in data.items():
            if f==family and k:
                values[k-1][0]+=(1023-2*j)*o
                values[k-1][1]+=(2*j+1)*z
    stack=[]
    for up,down in values:
        stack.append((1,up,down))
        while len(stack)>1 and stack[-2][1]*stack[-1][2]<stack[-2][2]*stack[-1][1]:
            x=stack.pop()
            y=stack.pop()
            stack.append(tuple(a+b for a,b in zip(x,y)))
    pools=[[a,b] for length,a,b in stack for _ in range(length)]
    return dict(masses=values,pools=pools)


def project(pair,row):
    u,v=pair
    yes=(2*row+1)*u
    return 512*yes//(yes+v*(1023-2*row))


def proof(family,model,histograms,learn,checker='CheckSuffixPool.lean'):
    common=math.lcm(*(u+v for u,v in model['pools']))
    results=[]
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        witness=Path(temp)/'cells'
        with witness.open('x') as file:
            print(0,common,file=file)
            for (a,b),(u,v) in zip(model['masses'],model['pools'],strict=True):
                print(1,a,b,common*u//(u+v),u,v,file=file)
            for j,(a,b) in enumerate(PRICE):
                print(2,j,a,b,file=file)
            for name,hist in histograms.items():
                all_bins=events=before=change=unconstrained=0
                for (f,k,j),(z,o) in sorted(hist.items()):
                    if f!=family:
                        continue
                    all_bins+=z+o
                    if not k:
                        continue
                    events+=z+o
                    q=project(model['pools'][k-1],j)
                    alt=project(model['masses'][k-1],j)
                    before+=z*PRICE[j][0]+o*PRICE[j][1]
                    change+=z*(PRICE[q][0]-PRICE[j][0])+o*(PRICE[q][1]-PRICE[j][1])
                    unconstrained+=z*(PRICE[alt][0]-PRICE[j][0])+o*(PRICE[alt][1]-PRICE[j][1])
                    print(3,int(learn),k,j,z,o,q,file=file)
                results.append(dict(name=name,family=LABELS[family],bins=all_bins,eligible=events,
                                    original_q15=before,raw_delta_q15=unconstrained,pooled_delta_q15=change))
        status=subprocess.check_output(['lake','env','lean','--run',checker,str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        n=sum(x['eligible'] for x in results)
        diff=sum(x['pooled_delta_q15'] for x in results)
        if status!=f'events={n} delta_q15={diff} certificate=valid':
            raise ValueError(status)
        return results,dict(family=LABELS[family],checked=status,sha256=sha(witness))


def emit(model):
    rows=',\n'.join('  { '+str(u)+', '+str(v)+' }' for u,v in model['pools'])
    return """#pragma once
// Signed off by CheckSuffixPool.lean on the two fixed RA development windows.
#include "TsBracketOdds.h"

namespace TsSuffixOdds
{
inline constexpr std::array<TsBracketOdds::Mass, 15> pools = {{
""" + rows + """
}};
constexpr bool valid()
{
  for (const auto &m : pools)
    if (!m.up || !m.down || m.up >= (UINT64_C(1) << 40) || m.down >= (UINT64_C(1) << 40))
      return false;
  return true;
}
static_assert(valid(), "suffix masses exceed the proved arithmetic range");
constexpr auto corrections()
{
  std::array<std::array<uint16_t, 512>, 15> table{};
  for (unsigned i = 0; i < pools.size(); ++i)
    for (unsigned j = 0; j < 512; ++j)
      table[i][j] = TsBracketOdds::project(j, pools[i]);
  return table;
}
inline constexpr auto rows = corrections();
}
"""


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['freeze','test'])
    p.add_argument('names',nargs='*')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--model',type=Path)
    a=p.parse_args()
    freeze=a.mode=='freeze'
    names=TRAIN if freeze else a.names
    if not names or (not freeze and set(names)&set(TRAIN)):
        raise ValueError('need separate verification windows')
    hist={n:counts(n) for n in names}
    if freeze:
        models=[fit(hist.values(),k) for k in range(3)]
    else:
        m=load(a.model)
        if m['training']!=list(TRAIN) or not m['freeze']:
            raise ValueError('needs frozen model')
        models=m['models']
    rows=[];certs=[];loo=[]
    for f,model in enumerate(models):
        points,cert=proof(f,model,hist,freeze)
        rows.extend(points);certs.append(cert)
        if freeze:
            for i,name in enumerate(TRAIN):
                partial=fit([hist[TRAIN[1-i]]],f)
                check,w=proof(f,partial,{name:hist[name]},False)
                loo.extend(check);certs.append(dict(**w,omitted=name))
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    if freeze:
        write_csv(a.out/'omit.csv',loo)
        publish_text(ROOT/'source/Lib/CommonLib/TsSuffixOdds.h',emit(models[0]))
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,freeze=freeze,models=models,
                 sources={n:sha(WORK/'hist'/n/'ok.json') for n in names},proof=certs,
                 model_sha=sha(ROOT/'lean/TSPred/SuffixPool.lean'),
                 checker_sha=sha(ROOT/'lean/CheckSuffixPool.lean')),indent=2)+'\n')
    for x in rows:
        print(x['name'],x['family'],x['eligible'],round(x['pooled_delta_q15']/32768,3))


if __name__=='__main__':
    main()
