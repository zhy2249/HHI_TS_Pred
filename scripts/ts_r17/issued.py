"""Reconstruct the actual R17 first-pass states of every measured joint window in Lean."""
import argparse
import csv
import json
from pathlib import Path
import subprocess

from verify import replay as check
from native import ROOT,RAW,UNIT,measure,replay,sha,write_csv
from compile_unit import relink
from window_batch import WINDOWS,release_file
from batch_test import _r17_startup_matches

MODES=('r17_prefix','r17_price','r17_partition')
HOOK="""      const auto r17Prices = getCtx().getFracBitsAcess().getFracBitsArray(gt1CtxId);
      const unsigned issuedBit = m_binDecoder.decodeBin(gt1CtxId);
      gt1Flag = issuedBit ^ gt1Mask;"""
EVENT="""      CHECK(!useR17,"expected ordinary R17 TS");
      int left,above;
      cctx.neighTS(left,above,nextSigPos,coeff);
      const unsigned originalId=cctx.lrg1CtxIdAbsTS(nextSigPos,coeff,cctx.bdpcm());
      const bool routed=groupedR17 && int(left!=0)+int(above!=0)==1 && r17Decision.predictor!=TsR17::small;
      CHECK(gt1CtxId!=originalId+unsigned(routed),"wrong conditional context");
      std::printf("@R17E %d %u %u %u %u %u %u %u %u %u %u %u 0 0\\n",nextSigPos,gt1CtxId,
                  r17Decision.slot,unsigned(r17Decision.predictor),gt1Flag,parFlag,issuedBit,
                  r17Prices.intBits[0],r17Prices.intBits[1],r17Prices.intBits[0],r17Prices.intBits[1],unsigned(cctx.remRegBins));
      if (routed) { std::printf("@R17ROUTE\\n"); }
"""


def build(args):
    folder=args.probe.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    rev=json.loads(release_file('r17_partition').read_text())['source']
    source=subprocess.check_output(['git','show',f'{rev}:{UNIT}'],cwd=ROOT,text=True)
    start='void CABACReader::initCtxModels(Slice &slice)\n{'
    hook=Path(__file__).with_name('observe.h').resolve()
    post='      if (useR17) { r17Prefix.accept(r17Decision, gt1Flag, parFlag); }'
    finish='  m_binDecoder.tsAudit=nullptr;'
    for old,new in ((start,f'#include "{hook}"\n'+start+'\n  R17Probe::start(slice.m_poc);'),
                    ('      gt1Flag = m_binDecoder.decodeBin(gt1CtxId) ^ gt1Mask;',HOOK),
                    (post,EVENT+post),(finish,'  R17Probe::finish(cctx,coeff,compID);\n'+finish)):
        if source.count(old)!=1:raise ValueError('wrong public source hook')
        source=source.replace(old,new)
    path=folder/UNIT.name
    path.write_text(f'#line 1 "{ROOT/UNIT}"\n'+source)
    relink(args.build.resolve(),folder,ROOT/UNIT,path,['DecoderApp'])
    identity=dict(source=rev,unit=sha(path),hook=sha(hook),decoder=sha(folder/'DecoderApp'))
    (folder/'build.json').write_text(json.dumps(identity,indent=2)+'\n')


def validate(r,probe,raw):
    identity=json.loads((probe/'build.json').read_text())
    decoder=probe.resolve()/'DecoderApp'
    if sha(decoder)!=identity['decoder']:raise ValueError('wrong live reader')
    m,seq,start,q=r['mode'],r['sequence'],int(r['start']),int(r['qp'])
    if m not in MODES:raise ValueError('expected a joint hypothesis')
    raw.mkdir(parents=True,exist_ok=True)
    dest=raw/f'{m}_{seq}_{start}_q{q}.log'
    text=replay(r,decoder,dest,RAW,m)
    if not _r17_startup_matches(text,m):raise ValueError('wrong role')
    priced=m=='r17_price'
    counts,trace=measure(text,priced)
    expected=[counts[k] for k in ('tus','events','flipped','parent_q15','alternative_q15')]
    expected.append(counts['alternative_q15'])
    if not trace:
        if counts['events']:raise ValueError('missing signed TUs')
        result='empty TS population'
    else:
        checked=check(trace,priced)
        result=checked.stdout.strip()
        if checked.returncode or result!='PASS '+' '.join(map(str,expected)):
            raise ValueError(checked.stdout+checked.stderr)
    return dict(sequence=seq,start=start,qp=q,mode=m,frames=32,tus=counts['tus'],events=counts['events'],
                flipped=counts['flipped'],rerouted=text.count('@R17ROUTE'),real_gt1_q15=counts['alternative_q15'],
                verification=result,stream_sha256=r['stream_sha'],trace_sha256=sha(dest))


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    with (args.panel/'rd_points.csv').open() as f:points=[r for r in csv.DictReader(f) if r['mode'] in MODES]
    results=[]
    for r in points:
        v=validate(r,args.probe,args.raw)
        results.append(v)
        print(v['mode'],v['sequence'],v['start'],v['qp'],v['verification'],flush=True)
    if not results or len(results)!=16*len({r['mode'] for r in results}):raise ValueError('incomplete panel')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',results)
    info=dict(probe=json.loads((args.probe/'build.json').read_text()),streams=len(results),
              **{k:sum(r[k] for r in results) for k in ('frames','tus','events','flipped','rerouted')})
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','report'))
    p.add_argument('--probe',type=Path,default=RAW/'issued_reader')
    p.add_argument('--raw',type=Path,default=RAW/'issued_traces')
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_r17_v3')
    p.add_argument('--panel',type=Path,default=WINDOWS.parent/'joint_three')
    p.add_argument('--out',type=Path,default=WINDOWS.parent/'issued')
    args=p.parse_args()
    (build if args.action=='build' else report)(args)
