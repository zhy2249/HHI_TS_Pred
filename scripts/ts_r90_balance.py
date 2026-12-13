#!/usr/bin/env python3
"""R90 diagnostic only, keep the R89 header fixed. Never export a modified stream."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_fit import TRAIN,PRICE
from ts_r85_mirror import assemble,compile_mirror
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r87_pool import counts,project
from ts_r89_probe import WORK as PREV,read
from ts_r89_wire import receive

WORK=ROOT/'runs/ts_r90'


def hist(name):
    return [{(k,j):v for (c,k,j),v in counts(name).items() if c==0},read(name)[0]]


def sufficient(h,pre):
    a=b=0
    for (k,j),(z,o) in h.items():
        if bool(k)==pre:
            a+=o*(1023-2*j)
            b+=z*(2*j+1)
    return a,b


def train():
    tables=[hist(n) for n in TRAIN]
    return [[512+sum(sufficient(t[i],False)[k] for t in tables) for k in (0,1)] for i in (0,1)]


def offer(source,trace):
    pairs=train()
    tag='#include "CommonLib/TsTemporal.h"'
    before=trace+r"""
static void press(const Ctx &ctx,unsigned id,unsigned f)
{
  const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
  const TsBracketOdds::Mass model[] = {"""+','.join('{'+str(min(a,b))+','+str(b)+'}' for a,b in pairs)+r"""};
  const unsigned q=TsBracketOdds::project(j,model[f]);
  if(q!=j)TsWire::trace.offer(28,id,64*j+32,64*q+32);
}
"""
    source=insert_once(source,tag,tag+'\n'+before)
    cg='#if JVET_BJUT_TS_R24_MODE\n    sigGroup = TsNonemptySupport::read(m_binDecoder,groupSupport,groupIndex,cctx.sigGroupCtxId(true));'
    source=insert_once(source,cg,'    if(!cctx.noneSigGroup())press(getCtx(),cctx.sigGroupCtxId(true),1);\n'+cg)
    sig='const unsigned sigCtxId = cctx.sigCtxIdAbsTS(nextSigPos, coeff);'
    return insert_once(source,sig,sig+"""
      const int left=minSubPos-nextSigPos;
      if(numNonZero || left<1 || left>15 || cctx.remRegBins<left+4)press(getCtx(),sigCtxId,0);""")


def diagnostic(name,masses,witness):
    receive(name)
    m,_,sig,pics,rd=paired(name,'r82')
    original,prev=verify(PREV/'wire'/name)
    stats=[]
    for f,h in enumerate(hist(name)):
        a,b=masses[f]
        change=total=0
        for (k,j),(z,o) in sorted(h.items()):
            if k:continue
            q=project((min(a,b),b),j)
            total+=z+o
            change+=z*(PRICE[q][0]-PRICE[j][0])+o*(PRICE[q][1]-PRICE[j][1])
            print(1,f,j,z,o,q,int(name in TRAIN),file=witness)
        u,v=sufficient(h,True)
        x,y=sufficient(h,False)
        stats.append((total,change,u-v,x-y))
    exe=WORK/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('different observer')
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        tmp=Path(td)
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with (tmp/'decode.log').open('xb') as fp,(tmp/'trace.log').open('xb') as err:
            subprocess.run([str(exe),'-b',str(prev/'r89.bin')],env=dict(env,TS_WIRE_DIR=str(tmp)),
                           stdout=fp,stderr=err,cwd=m['cwd'],check=True,timeout=240)
        if check_log(tmp/'decode.log',sig['frames'],True,True)[0]!=pics:
            raise ValueError('diagnostic decodes a different stream')
        cost=0
        for t in (tmp/'trace.log').read_text().splitlines():
            if not t.startswith('R78_P '):continue
            row=list(map(int,t.split()[1:]))
            cost+=(1 if row[1] else -1)*row[5]
        payload,units=assemble(prev/'r89.bin',tmp,rd,version=None)
        if cost!=sum(x[1] for x in stats):
            raise ValueError('different counted events')
        vals={k:sum(x[k] for x in units) for k in ('renorm','flush','escape','total')}
        if vals['total']!=8*(len(payload)-original['bytes']):
            raise ValueError('file price mismatch')
    print(name,round(cost/32768,3),vals,flush=True)
    return dict(name=name,base=sha(prev/'r89.bin'),coeff_events=stats[0][0],group_events=stats[1][0],
                coeff_q15=stats[0][1],group_q15=stats[1][1],coeff_pre=stats[0][2],coeff_rest=stats[0][3],
                group_pre=stats[1][2],group_rest=stats[1][3],**vals)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('names',nargs='+')
    a=p.parse_args()
    if a.build:
        if (WORK/'mirror').exists():
            raise FileExistsError('existing mirror')
        compile_mirror(WORK/'mirror',suffix_offer=offer,build=ROOT/'build/r89')
    if set(TRAIN)&set(a.names) and not set(TRAIN)<=set(a.names):
        raise ValueError('partial training data')
    masses=train()
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        witness=Path(folder)/'sums'
        with witness.open('x') as f:
            for pair in masses:print(0,*pair,file=f)
            rows=[diagnostic(name,masses,f) for name in a.names]
        status=subprocess.check_output(['lake','env','lean','--run','CheckComplementOdds.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        if status!='events='+str(sum(x['coeff_events']+x['group_events'] for x in rows)):
            raise ValueError('Lean count mismatch')
        proof=dict(checked=status,sha256=sha(witness),checker=sha(ROOT/'lean/CheckComplementOdds.lean'))
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(proof=proof,training=TRAIN,masses=masses,
                 scope='R89 fixed-header counterfactual only. No new bitstream or SPS assigned.',
                 observer=sha(WORK/'mirror/DecoderApp')),indent=2)+'\n')


if __name__=='__main__':
    main()
