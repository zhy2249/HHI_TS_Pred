"""Trace transmitted mapped magnitudes and real two-pass CG exit budgets on verified R8-17 streams."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import subprocess

from compile_unit import relink
from quant_budget import MODE, VERSION
from results import ROOT, pictures, sha, write_csv

UNIT=Path('source/Lib/DecoderLib/CABACReader.cpp')


def build(args, transform=None):
    args.raw.mkdir(parents=True,exist_ok=False)
    text=subprocess.check_output(['git','show',f'{VERSION}:{UNIT}'],cwd=ROOT,text=True)
    entry='void CABACReader::residual_codingTS('
    before,body=text.split(entry)
    mark='    residual_coding_subblockTS(cctx, coeff, goRiceParam);'
    if body.count(mark)!=1:
        raise ValueError('native group hook changed')
    probe="""    const int budgetIn = cctx.remRegBins;
"""+mark+"""
    if (cctx.bdpcm() == BdpcmMode::NONE)
    {
      const int first = cctx.minSubPos(), last = cctx.maxSubPos();
      std::printf("@R16QBSEL %d %d %d %d %d %d",int(compID),subSetId,cctx.lastSubSet()+1,
                  budgetIn,cctx.remRegBins,last-first+1);
      for (int s=first;s<=last;++s)
      {
        const int a = std::abs(int(coeff[cctx.blockPos(s)]));
        const int rank = a ? TsFixedPrediction::remap(a,TsFixedPrediction::rateAction(cctx,s,coeff)) : 0;
        std::printf(" %d",rank);
      }
      std::printf("\\n");
    }"""
    file=args.raw/UNIT.name
    generated=f'#line 1 "{ROOT/UNIT}"\n'+before+'#include "CommonLib/TsRateReplay.h"\n'+entry+body.replace(mark,probe)
    file.write_text(transform(generated) if transform else generated)
    relink(args.build.resolve(),args.raw,ROOT/UNIT,file,['DecoderApp'])
    (args.raw/'build.json').write_text(json.dumps(dict(source=VERSION,unit=str(UNIT),generated_sha256=sha(file),
        decoder_sha256=sha(args.raw/'DecoderApp')),indent=2)+'\n')


def estimated_exit(ranks,entry):
    if not any(ranks):
        return entry
    b=entry
    seen=False
    for i,m in enumerate(ranks):
        if b<4:
            break
        sig=int(seen or i+1 < len(ranks))
        first=sig+int(m!=0)*(2+int(m>1))
        b-=first+(min(4,m//2) if b>=8 else 0)
        seen|=m!=0
    return b


def measure(text):
    counts,records=Counter(),[]
    next_id=0
    geometry=None
    est=native=0
    for line in text.splitlines():
        if not line.startswith('@R16QBSEL '):
            continue
        comp,cg,groups,entry,end,n,*ranks=map(int,line.split()[1:])
        if n!=len(ranks) or n<1 or cg!=next_id or not 0<=cg<groups or min(ranks)<0:
            raise ValueError('native CG record or chronology invalid')
        if cg==0:
            geometry=comp,n,groups
            est=native=n*groups*7//4
            counts['transmitted_tus']+=1
        if (comp,n,groups)!=geometry or entry!=native:
            raise ValueError('native TU entry budget or geometry changed')
        out=estimated_exit(ranks,est)
        counts['groups']+=1
        if cg+1<groups:
            live=out!=end and max(out,end)>=4
            counts.update(nonterminal=1,numeric_difference=int(out!=end),live_difference=int(live),
                          new_live=int(est==entry and live))
        records.append(' '.join(map(str,(est,entry,out,end,n,*ranks))))
        est,native=out,end
        next_id=(cg+1)%groups
    if next_id or not records:
        raise ValueError('incomplete transmitted TU')
    return counts,records


def run(args):
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    build_id=json.loads((args.probe/'build.json').read_text())
    dec=args.probe/'DecoderApp'
    if sha(dec)!=build_id['decoder_sha256']:
        raise ValueError('decoder build differs')
    with (args.panel/'rd_points.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['mode']==MODE]
    if len(rows) not in (4,8) or {int(r['qp']) for r in rows}!={22,27,32,37}:
        raise ValueError('expected four QPs on the registered R8-17 streams')
    env={**os.environ,'TS_FIXED_PREDICTOR':MODE,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    totals=defaultdict(Counter)
    summaries,ids=[],[]
    for row in rows:
        seq,qp,frames=row['sequence'],row['qp'],int(row['frames'])
        source=args.runs/row['result']
        stream=source.with_suffix('.bin')
        log=args.raw/(source.name+'.log')
        if sha(stream)!=row['stream_sha'] or sha(source.with_suffix('.encode.log'))!=row['encode_log_sha']:
            raise ValueError('original point changed')
        if not log.exists():
            temp=log.with_suffix('.partial')
            with temp.open('w') as output:
                subprocess.run([dec,'-b',stream,'-dph','1','-o',''],cwd=ROOT,env=env,
                               stdout=output,stderr=subprocess.STDOUT,check=True)
            temp.rename(log)
        text=log.read_text()
        if (pictures(text,frames,True)!=pictures(source.with_suffix('.encode.log').read_text(),frames,False)
                or f'TS_FIXED_PREDICTOR={MODE};' not in text):
            raise ValueError('observer changed the decode or profile')
        counts,records=measure(text)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckQuantBudget.lean'],cwd=ROOT/'lean',
                    env=env,input='\n'.join(records)+'\n',text=True).strip()
        if checked!=f'PASS quantizer groups={len(records)}':
            raise ValueError('Lean disagrees with the native group trace')
        totals[seq].update(counts)
        summaries.append(dict(sequence=seq,qp=qp,frames=frames,**counts))
        ids.append(dict(sequence=seq,qp=qp,frames=frames,stream_sha256=sha(stream),log_sha256=sha(log),lean=checked))
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',summaries)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,**c) for s,c in sorted(totals.items())])
    (args.out/'identity.json').write_text(json.dumps(dict(scope='transmitted q; simulated RDOQ debit; measured native decoder debit',
        build=build_id,panel_sha256=sha(args.panel/'rd_points.csv'),points=ids),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    make=sub.add_parser('build')
    make.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pps_r8_clean')
    replay=sub.add_parser('replay')
    replay.add_argument('--panel',type=Path,required=True)
    replay.add_argument('--out',type=Path,required=True)
    replay.add_argument('--probe',type=Path,required=True)
    replay.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    for cmd in (make,replay):
        cmd.add_argument('--raw',type=Path,required=True)
    args=p.parse_args()
    args.raw=args.raw.resolve()
    if args.command=='build':
        return build(args)
    args.probe=args.probe.resolve()
    run(args)


if __name__=='__main__':
    main()
