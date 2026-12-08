"""Replay both native price calls on the same quantization state at certified positions."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from cf2_verify import frozen_header
from compile_unit import relink
from results import ROOT, picture_rd, pictures, sha, write_csv

VERSION = '77e6d7a67e5af1ba58268627fb0f56ad44e25a9d'
UNIT = Path('source/Lib/CommonLib/QuantRDOQ.cpp')
MODES = ('current','r8_minimax')
CASES = [(s,m) for s in ('BasketballPass','BQSquare') for m in MODES]
COLUMNS = ('sites','changed','became_zero','became_nonzero','changed_nonzero')

# Run the original call a second time on a value copy of its context.
# The production call's emitted output parameters and selected level are untouched.
SHADOW = r'''
        auto oldContext = cctx;
        oldContext.remRegBins = estimatedBudget;
        double oldCost = 0, oldSig = 0, oldZero = costCoeff0[scanPos], oldErrors[4]{};
        int oldBins = 0;
        const unsigned bypass = xGetCodedLevelTSPred(oldCost,oldZero,oldSig,levelDouble,qBits,errorScale,
          coeffLevels,oldErrors,&fracBitsSig,fracBitsPar,oldContext,fracBits,fracBitsSign,fracBitsGr1,
          sign,rightPixel,belowPixel,goRiceParam,lastCoeff,extendedPrecision,maxLog2TrDynamicRange,
          oldBins,action.predictor,action.protect,multiAction);
        CHECK(multiAction || action.protect || oldBins || estimatedBudget >= 4 || m_testedLevels > 3,
              "Unexpected CF2 trial domain");
        if (r16PriceProbe().record(int(compID),cLevel,bypass,lastCoeff,coeffLevels[0],m_testedLevels))
        {
          const int predictor = action.predictor < 0 ? std::max(std::abs(rightPixel),std::abs(belowPixel)) : action.predictor;
          const auto b = &R16CF2PriceProbe::bits;
          std::printf("@CF2PRICE %d %d %d %d %d %d %u %d %d %d %d %d %d %d %d %d %llu %llu %d %llu %d",
            int(compID),std::abs(srcCoeff[blkPos]),quantisationCoefficient,qBits,maxLog2TrDynamicRange,predictor,
            unsigned(goRiceParam),int(extendedPrecision),int(lastCoeff),fracBitsSign.intBits[sign],
            fracBitsSig.intBits[0],fracBitsSig.intBits[1],fracBitsGr1.intBits[0],fracBitsGr1.intBits[1],
            fracBitsPar.intBits[0],fracBitsPar.intBits[1],b(m_dLambda),b(errorScale),levelDouble,b(costCoeff0[scanPos]),
            m_testedLevels);
          for (int i=0; i<m_testedLevels; ++i) { std::printf(" %u",coeffLevels[i]); }
          std::printf(" %u %llu %llu %d %u %llu %llu %d\n",cLevel,b(costCoeff[scanPos]),b(costSig[scanPos]),
                      numUsedCtxBins,bypass,b(oldCost),b(oldSig),oldBins);
        }
'''


def full_pass_observer(source, raw):
    """Price the certified site with CF2, then commit the original CF10 result and budget."""
    rel=Path('source/Lib/CommonLib/TsR16QuantBudget.h')
    header=subprocess.check_output(['git','show',f'{VERSION}:{rel}'],cwd=ROOT,text=True)
    insertion='  bool correctBypass(int estimated) const'
    early="""  bool forcedTwo(int positions, bool seen) const
  {
    return firstPassActive() && m_firstLeft < m_greaterBins + 4 + positions + int(!seen);
  }

"""
    if header.count(insertion)!=1:
        raise ValueError('missing prefix-state definition')
    local=raw/'SuffixQuantBudget.h'
    local.write_text(header.replace(insertion,early+insertion))
    patches=[
        ('#include "TsR16QuantBudget.h"',f'#include "{local}"'),
        ('syntaxBudget.correctBypass(estimatedBudget)',
         'estimatedBudget >= 8 && syntaxBudget.forcedTwo(sbSizeM1-scanPosInSB+1,noCoeffCoded!=0)'),
        ('numUsedCtxBins = 0; // The original sequential estimator had already entered bypass.',
         'numUsedCtxBins = oldBins; // Commit the original full-pass evaluation.')]
    for original,new in patches:
        if source.count(original)!=1:
            raise ValueError(f'missing shadow site: {original}')
        source=source.replace(original,new)
    added="""          for (unsigned offset=1; offset<=4; ++offset)
          {
            const auto &g = fracBits.getFracBitsArray(cctx.greaterXCtxIdAbsTS(offset));
            std::printf(" %d %d",g.intBits[0],g.intBits[1]);
          }
"""
    anchor='          std::printf(" %u %llu %llu %d %u'
    if SHADOW.count(anchor)!=1:
        raise ValueError('collection field order changed')
    shadow=SHADOW.replace('oldBins || estimatedBudget >= 4','estimatedBudget < 8').replace(anchor,added+anchor)
    # Results of the first trial are only sampled. Restore all original outputs for the parent trajectory.
    shadow=shadow.replace('bypass','original')+"""
        cLevel = original;
        costCoeff[scanPos] = oldCost;
        costSig[scanPos] = oldSig;
        std::copy_n(oldErrors+1,m_testedLevels,coeffLevelError+1);
"""
    return source,shadow,sha(local)


def build(args):
    raw=args.raw.resolve()
    raw.mkdir(parents=True,exist_ok=False)
    unit=ROOT/UNIT
    source=subprocess.check_output(['git','show',f'{VERSION}:{UNIT}'],cwd=ROOT,text=True)
    inc='void QuantRDOQ::xRateDistOptQuantTS('
    mark='        cctx.remRegBins = estimatedBudget;'
    if source.count(inc)!=1 or source.count(mark)!=1:
        raise ValueError('native call sites changed')
    header=Path(__file__).with_name('cf2_price_probe.h').resolve()
    shadow=SHADOW
    extra={}
    if args.second_pass:
        source,shadow,budget_sha=full_pass_observer(source,raw)
        extra=dict(scope='shadow CF2 versus committed original CF10',budget_header_sha256=budget_sha)
    if not args.second_pass:
        (raw/'TsR16QuantBudget.h').write_bytes(frozen_header())
    generated=raw/UNIT.name
    generated.write_text(f'#line 1 "{unit}"\n'+source.replace(inc,f'#include "{header}"\n'+inc).replace(mark,shadow+'\n'+mark))
    relink(args.build.resolve(),raw,unit,generated,['EncoderApp'])
    (raw/'build.json').write_text(json.dumps(dict(source=VERSION,unit=str(UNIT),header_sha256=sha(header),
        generated_sha256=sha(generated),encoder_sha256=sha(raw/'EncoderApp'),**extra),indent=2)+'\n')


def points(panel, second_pass):
    with (panel/'rd_points.csv').open() as f:
        rows={(r['sequence'],r['mode'].removesuffix('_cf2')):r for r in csv.DictReader(f)
              if r['mode'] in (MODES if second_pass else tuple(m+'_cf2' for m in MODES)) and r['qp']=='22'}
    if set(rows)!=set(CASES) or any(r['status']!='measured' or int(r['md5_pocs'])!=3 for r in rows.values()):
        raise ValueError('requires both release arms and both QP22 sequences')
    return rows


def verify(row, runs, stream, log):
    enc=(runs/row['result']).with_suffix('.encode.log')
    m=row['mode'].removesuffix('_cf2')
    contents=log.read_text()
    if (sha(enc)!=row['encode_log_sha'] or sha(stream)!=row['stream_sha'] or
        picture_rd(log)!=picture_rd(enc) or pictures(contents,3,False)!=pictures(enc.read_text(),3,False) or
        f'TS_FIXED_PREDICTOR={m};' not in contents or 'TS R16 RDOQ-CF2=1;' not in contents):
        raise ValueError(f'shadow probe differs from the immutable release at {log}')


def run(args):
    s,m=args.seq,args.profile
    row=points(args.panel,args.second_pass)[s,m]
    original=(args.runs/row['result']).resolve()
    cmd=json.loads(original.with_suffix('.done.json').read_text())['command']
    args.raw.mkdir(parents=True,exist_ok=True)
    dest=(args.raw/f'{s}_{m}_Q22').resolve()
    stream,log=dest.with_suffix('.bin'),dest.with_suffix('.log')
    if log.exists() or stream.exists():
        raise FileExistsError(dest)
    cmd[0]=str((args.probe/'EncoderApp').resolve())
    cmd[cmd.index('-b')+1]=str(stream)
    with log.open('x') as f:
        subprocess.run(cmd,env={**os.environ,'TS_FIXED_PREDICTOR':m},cwd=ROOT/'scripts/HHI测试cfg/LBeu',
                       stdout=f,stderr=subprocess.STDOUT,check=True)
    verify(row,args.runs,stream,log)


def report(args):
    if args.out.exists():
        raise FileExistsError(args.out)
    identity=json.loads((args.probe/'build.json').read_text())
    if sha(args.probe/'EncoderApp')!=identity['encoder_sha256']:
        raise ValueError('quantizer probe has changed')
    if ('budget_header_sha256' in identity)!=args.second_pass:
        raise ValueError('wrong shadow price experiment')
    points_by_case=points(args.panel,args.second_pass)
    totals, sample, traces, identities = [], [], [], []
    changed=0
    for seq,mode in CASES:
        row=points_by_case[seq,mode]
        dest=args.raw/f'{seq}_{mode}_Q22'
        log,stream=dest.with_suffix('.log'),dest.with_suffix('.bin')
        verify(row,args.runs,stream,log)
        sums=defaultdict(Counter)
        for line in log.read_text().splitlines():
            if line.startswith('@CF2TOT '):
                comp,*values=map(int,line.split()[1:])
                if comp not in range(3) or len(values)!=5 or values[1]!=sum(values[2:]) or values[1]>values[0]:
                    raise ValueError('malformed native totals')
                sums[comp].update(dict(zip(COLUMNS,values)))
            elif line.startswith('@CF2PRICE '):
                fields=list(map(int,line.split()[1:]))
                if len(fields)<30 or len(fields)!=29+fields[20]+8*args.second_pass or fields[0] not in range(3):
                    raise ValueError('malformed native score sample')
                traces.append(' '.join(map(str,fields[1:])))
                changed+=fields[-8]!=fields[-4]
                sample.append(dict(sequence=seq,mode=mode,qp=22,component='YUV'[fields[0]],
                    input_record=traces[-1]))
        if set(sums)!=set(range(3)) or not sum(c['sites'] for c in sums.values()):
            raise ValueError('missing native trials')
        totals.extend(dict(sequence=seq,mode=mode,qp=22,component='YUV'[i],**sums[i]) for i in range(3))
        identities.append(dict(sequence=seq,mode=mode,reference=row['result'],stream_sha256=sha(stream),
                               log_sha256=sha(log),matched_native_pocs=3))
    lean=ROOT/'lean'
    env={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    module='TSPred.CF2Price'
    subprocess.run(['lake','build',module],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',module],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as tmp:
        audit=Path(tmp)/'Audit.lean'
        names=('lowest_price','winner_is_offered','stable_tie','small_rank_price','full_bins')
        audit.write_text('import '+module+'\n'+''.join('#print axioms TSPred.R16.CF2Price.'+n+'\n' for n in names))
        result=subprocess.run(['lake','env','lean',audit],cwd=lean,env=env,text=True,capture_output=True)
        if result.returncode or any('.'+n not in result.stdout for n in names):
            raise ValueError('price theorem audit failed: '+result.stdout+result.stderr)
        proofs=result.stdout
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if not used <= {'propext','Quot.sound','Classical.choice'}:
            raise ValueError('unexpected axiom dependency')
    cmd=['lake','env','lean','--run','CheckCF2Price.lean']
    checked=subprocess.check_output(cmd,cwd=lean,env=env,input='\n'.join(traces)+'\n',text=True).strip()
    if checked!=f'PASS scores={len(traces)} different={changed}':
        raise ValueError('incomplete native price check')
    bad=traces[0].split()
    bad[-7]=str(int(bad[-7])^1)
    wrong=subprocess.run(cmd,cwd=lean,env=env,input=' '.join(bad)+'\n',capture_output=True,text=True)
    if not wrong.returncode or 'native score differs' not in wrong.stderr:
        raise ValueError('corrupted native price was accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_component.csv',totals)
    write_csv(args.out/'sample.csv',sample)
    with (args.out/'identity.json').open('x') as f:
        json.dump(dict(probe=identity,paired_release=identities,checked=checked,
            check_fields='candidate order, scaled source and zero distortion, selected level, binary64 cost and significance, bins for both price calls',
            corrupt_price='rejected',proofs=proofs.splitlines()),f,indent=2)
        f.write('\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','run','report'))
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_cf2_v11')
    p.add_argument('--probe',type=Path)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--panel',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/dev_cf2_3')
    p.add_argument('--out',type=Path)
    p.add_argument('--second-pass',action='store_true',help='compare CF2 and CF10 while committing the parent CF10 selection')
    p.add_argument('--seq',choices=('BasketballPass','BQSquare'))
    p.add_argument('--profile',choices=MODES)
    args=p.parse_args()
    if args.action!='build' and (not args.probe or (args.action=='run' and not all((args.seq,args.profile))) or
                                  (args.action=='report' and not args.out)):
        p.error('the requested action requires its probe and output or point')
    {'build':build,'run':run,'report':report}[args.action](args)


if __name__=='__main__':
    main()
