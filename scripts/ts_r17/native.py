"""Replay the binary magnitude remap from exact Current decoder states."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/ts_r16'))
from compile_unit import relink
from results import pictures,sha,write_csv

PARENT='1b23300b633dcb4ddcbfcd26dc3fe64ae0481be4'
UNIT=Path('source/Lib/DecoderLib/CABACReader.cpp')
RUNS=ROOT/'runs/ts_amp'
RAW=ROOT/'runs/ts_amp_r17'


def build(args):
    probe=args.probe.resolve()
    probe.mkdir(parents=True,exist_ok=False)
    grouped=getattr(args,'grouped',False)
    hook=Path(__file__).with_name('group_probe.h' if grouped else 'observe.h').resolve()
    if args.price:
        t=hook.read_text()
        declaration='  const unsigned mapped=d.map(gt);'
        site='  const auto &alternative=pair.alternative;'
        if t.count(declaration)!=1 or t.count(site)!=1:raise ValueError('wrong price hooks')
        hook=probe/'price_observer.h'
        hook.write_text(t.replace(declaration,'').replace(site,site+"""
  const bool flip = d.predictor==TsR17::large ? alternative.estFracBits(1)>alternative.estFracBits(0) :
                    d.predictor==TsR17::small && alternative.estFracBits(0)>alternative.estFracBits(1);
  const unsigned mapped=gt^unsigned(flip);"""))
    helper=ROOT/'source/Lib/CommonLib/TsR17Prefix.h'
    s=subprocess.check_output(['git','show',f'{PARENT}:{UNIT}'],cwd=ROOT,text=True)
    start='void CABACReader::initCtxModels(Slice &slice)\n{'
    group='void CABACReader::residual_coding_subblockTS(CoeffCodingContext &cctx, TCoeff *coeff, const int riceParam)\n{'
    bin_call='      gt1Flag                 = m_binDecoder.decodeBin(gt1CtxId);'
    post='      coeff[blkPos] = (sign ? -1 : 1) * (TCoeff)(1 + parFlag + gt1Flag);'
    observe='      R17Probe::bin(cctx,coeff,nextSigPos,gt1CtxId,entry,gt1Flag,parFlag,prefix'
    observe+=',getCtx());' if grouped else ');'
    finish='  m_binDecoder.tsAudit=nullptr;'
    for old,new in (
        (start,f'#include "{hook}"\n'+start+'\n  R17Probe::start(slice.m_poc);'),
        (group,group+'\n  TsR17::Prefix prefix;\n  CHECK(cctx.bdpcm()!=BdpcmMode::NONE,"Unexpected BDPCM in ordinary TS replay");'),
        (bin_call,'      const auto entry = static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[gt1CtxId];\n'+bin_call),
        (post,observe+'\n'+post),
        (finish,'  R17Probe::finish(cctx,coeff,compID);\n'+finish)):
        if s.count(old)!=1:raise ValueError(f'non-unique native hook {old}')
        s=s.replace(old,new)
    generated=probe/UNIT.name
    generated.write_text(f'#line 1 "{ROOT/UNIT}"\n'+s)
    relink(args.build.resolve(),probe,ROOT/UNIT,generated,['DecoderApp'])
    meta=dict(source=PARENT,modified_unit=sha(generated),hook_sha256=sha(hook),
              helper_sha256=sha(helper),decoder_sha256=sha(probe/'DecoderApp'))
    if args.price:meta['pricing']='assign the predicted majority to the cheaper native bin'
    (probe/'identity.json').write_text(json.dumps(meta,indent=2)+'\n')


def points():
    for label in ('lb150','bubbles250'):
        src=ROOT/'docs/experiments/results/r16_spatial'/label/'rd_points.csv'
        with src.open() as f:
            rows=[r for r in csv.DictReader(f) if r['mode']=='current']
        if len(rows)!=4 or {r['qp'] for r in rows}!={'22','27','32','37'}:
            raise ValueError('four original Current points required')
        yield from rows


def replay(row,decoder,log,runs=RUNS,runtime='current'):
    n=int(row['frames'])
    stem=runs/row['result']
    enc=stem.with_suffix('.encode.log')
    stream=stem.with_suffix('.bin')
    if row['status']!='measured' or int(row['md5_pocs'])!=n or sha(enc)!=row['encode_log_sha'] or sha(stream)!=row['stream_sha']:
        raise ValueError('changed Current source')
    if not log.exists():
        temp=log.with_suffix('.partial')
        with temp.open('x') as f:
            subprocess.run([decoder,'-b',stream,'-dph','1','-o',''],env={**os.environ,'TS_FIXED_PREDICTOR':runtime},
                           cwd=ROOT,check=True,stdout=f,stderr=subprocess.STDOUT)
        temp.rename(log)
    text=log.read_text()
    if f'TS_FIXED_PREDICTOR={runtime};' not in text or pictures(text,n,True)!=pictures(enc.read_text(),n,False):
        raise ValueError(f'failed readback {log}')
    return text


def polarity(state,zero,one):
    return (state==2 and one>zero) or (state==0 and zero>one)


def measure(text,price=False):
    rows=[]
    n=flips=ones=before=after=frozen=starts=resets=tus=0
    for line in text.splitlines():
        if line.startswith('@R17E '):
            _,idx,slot,state,g,par,e,b0,b1,a0,a1,rem,start,reset=map(int,line.split()[1:])
            toggle=polarity(state,a0,a1) if price else state==2
            if state>2 or slot>=16 or e!=g^toggle or g>1 or par>g:
                raise ValueError('invalid issued flag')
            before+=(b0,b1)[g]
            after+=(a0,a1)[e]
            frozen+=(b0,b1)[g^polarity(state,b0,b1) if price else e]
            flips+=g!=e
            ones+=int(g)-int(e)
            starts+=start
            resets+=reset
            n+=1
            rows.append(line[4:])
        elif line.startswith('@R17TU '):
            tus+=1
            rows.append(line[4:])
    return dict(tus=tus,events=n,flipped=flips,fewer_ones=ones,parent_q15=before,
                alternative_q15=after,paired_saved_bits=(before-after)/32768,
                frozen_saved_bits=(before-frozen)/32768,initializations=starts,resynchronizations=resets),rows


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    meta=json.loads((args.probe/'identity.json').read_text())
    if ('pricing' in meta)!=args.price:raise ValueError('wrong native replay mode')
    decoder=args.probe.resolve()/'DecoderApp'
    if sha(decoder)!=meta['decoder_sha256']:raise ValueError('observer changed')
    results=[]
    for row in points():
        seq,qp,n=row['sequence'],int(row['qp']),int(row['frames'])
        log=args.raw/f'{seq}_{qp}.log'
        data=replay(row,decoder,log)
        counts,records=measure(data,args.price)
        if args.price:
            original=RAW/'current_traces'/log.name
            _,ref=measure(original.read_text())
            def parent_part(line):
                parts=line.split()
                return parts[:7]+parts[8:10]+parts[12:] if parts[0]=='E' else parts
            if len(ref)!=len(records) or any(parent_part(a)!=parent_part(b) for a,b in zip(ref,records)):
                raise ValueError('two hypotheses did not observe the identical native Current path')
        results.append(dict(sequence=seq,qp=qp,frames=n,**counts,stream_sha256=row['stream_sha'],log_sha256=sha(log)))
        print(seq,qp,counts,flush=True)
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',results)
    info=dict(observer=meta,scope='fixed native Current q, per-context adaptive continuation from actual slice entries',
              matched_pictures=sum(r['frames'] for r in results))
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','report'))
    p.add_argument('--price',action='store_true')
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_suffix_off12')
    p.add_argument('--probe',type=Path,default=RAW/'prefix_observer')
    p.add_argument('--raw',type=Path,default=RAW/'current_traces')
    p.add_argument('--out',type=Path,default=ROOT/'docs/experiments/results/r17_binary/native_current')
    args=p.parse_args()
    (build if args.action=='build' else report)(args)


if __name__=='__main__':
    main()
