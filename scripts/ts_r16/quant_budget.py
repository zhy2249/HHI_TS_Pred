"""Observe native CG budget drift and reprice the next actual first coefficient using both entry budgets."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from compile_unit import relink
from results import ROOT, picture_rd, pictures, sha, write_csv

MODE = 'r8_minimax'
VERSION = '59fba81c26f06f84294193aa50f2a86e281504af'
UNIT = Path('source/Lib/CommonLib/QuantRDOQ.cpp')
CASES = [('BasketballPass',22),('BasketballPass',37),('BQSquare',22),('BQSquare',37)]
COUNTS = ('groups','common_entry','numeric_difference','live_difference','new_live',
          'following_trials','different_selected_levels')


def build_probe(args):
    args.raw.mkdir(parents=True,exist_ok=False)
    source = subprocess.check_output(['git','show',f'{VERSION}:{UNIT}'],cwd=ROOT,text=True)
    path = ROOT/UNIT
    header = Path(__file__).with_name('quant_budget_probe.h').resolve()
    signature = 'void QuantRDOQ::xRateDistOptQuantTS('
    prefix, body = source.split(signature)
    def insert(text, mark, after):
        if text.count(mark) != 1:
            raise ValueError(f'expected a single injection site: {mark}')
        return text.replace(mark,mark+'\n'+after)
    body = insert(body,'    cctx.initSubblock(sbId);\n\n#if JVET_BJUT_TS_FIXED_PREDICTOR',
                  '    const int r16EstEntry = cctx.remRegBins;\n    const int r16SyntaxEntry = rateTrialBins;')
    branch = """      if (trackRateModel && scanPosInSB == 0 && r16EstEntry != r16SyntaxEntry &&
          std::max(r16EstEntry,r16SyntaxEntry) >= 4)
      {
        auto shadow = cctx;
        shadow.remRegBins = r16SyntaxEntry;
        double cost = 0, zero = costCoeff0[scanPos], sig = 0, errors[4]{};
        int bins = 0;
        const unsigned alternative = xGetCodedLevelTSPred(cost,zero,sig,levelDouble,qBits,errorScale,coeffLevels,
          errors,&fracBitsSig,fracBitsPar,shadow,fracBits,fracBitsSign,fracBitsGr1,sign,rightPixel,belowPixel,
          goRiceParam,lastCoeff,extendedPrecision,maxLog2TrDynamicRange,bins,action.predictor,action.protect,multiAction);
        r16BudgetProbe().trial(int(compID),r16EstEntry,r16SyntaxEntry,cLevel,alternative,action.predictor);
      }
"""
    call = '                                    action.predictor,action.protect,multiAction);\n\n#if JVET_BJUT_TS_FIXED_PREDICTOR && defined(TS_R16_LEVEL_AUDIT)'
    if body.count(call) != 1:
        raise ValueError('native rate scoring site changed')
    body = body.replace(call,call.split('\n\n')[0]+'\n'+branch+'\n'+call.split('\n\n')[1])
    mark = '1 + (sps.m_spsRangeExtension.m_tsrcRicePresentFlag ? tu.cu->slice->m_tsrcIndex : 0),sink);'
    body = insert(body,mark,'      r16BudgetProbe().group(cctx,dstCoeff,r16EstEntry,r16SyntaxEntry,rateTrialBins);')
    tmp = args.raw/UNIT.name
    tmp.write_text(f'#line 1 "{path}"\n'+prefix+f'#include "{header}"\n'+signature+body)
    relink(args.build.resolve(),args.raw,path,tmp,['EncoderApp'])
    (args.raw/'build.json').write_text(json.dumps(dict(version=VERSION,unit=str(UNIT),
        header_sha256=sha(header),generated_sha256=sha(tmp),binary_sha256=sha(args.raw/'EncoderApp')),indent=2)+'\n')


def read_points():
    with (ROOT/'docs/experiments/results/r16_spatial/incumbent3/rd_points.csv').open() as f:
        return {(r['sequence'],int(r['qp'])):r for r in csv.DictReader(f) if r['mode']==MODE}


def run_point(args):
    seq, qp = args.seq,args.qp
    if (seq,qp) not in CASES:
        raise ValueError('outside the registered probe set')
    args.raw.mkdir(parents=True,exist_ok=True)
    row = read_points()[seq,qp]
    original = args.runs/row['result']
    stem = args.raw/f'{seq}_Q{qp}'
    log, stream = stem.with_suffix('.log'), stem.with_suffix('.bin')
    if log.exists() or stream.exists():
        raise FileExistsError(stem)
    cmd = json.loads(original.with_suffix('.done.json').read_text())['command']
    cmd[0] = str(args.probe/'EncoderApp')
    cmd[cmd.index('-b')+1] = str(stream)
    with log.open('x') as file:
        subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env={**os.environ,'TS_FIXED_PREDICTOR':MODE},
                       stdout=file,stderr=subprocess.STDOUT,check=True)
    verify_point(row,args.runs,log,stream)


def verify_point(row,runs,log,stream):
    source = (runs/row['result']).with_suffix('.encode.log')
    if (sha(stream)!=row['stream_sha'] or sha(source)!=row['encode_log_sha'] or
            pictures(log.read_text(),3,False)!=pictures(source.read_text(),3,False) or
            picture_rd(log)!=picture_rd(source) or f'TS_FIXED_PREDICTOR={MODE};' not in log.read_text()):
        raise ValueError(f'observer changed the original stream, reconstruction, or profile: {log}')


def report(args):
    if args.out.exists():
        raise FileExistsError(args.out)
    rows, transcript, identities = [], [], []
    points = read_points()
    groups = defaultdict(Counter)
    build_id = json.loads((args.probe/'build.json').read_text())
    if sha(args.probe/'EncoderApp') != build_id['binary_sha256']:
        raise ValueError('probe executable changed')
    for seq,qp in CASES:
        row = points[seq,qp]
        stem = args.raw/f'{seq}_Q{qp}'
        log,stream = stem.with_suffix('.log'),stem.with_suffix('.bin')
        verify_point(row,args.runs,log,stream)
        counts = defaultdict(Counter)
        for line in log.read_text().splitlines():
            if line.startswith('@R16QBG '):
                fields = line.split()
                if len(fields)<8 or len(fields)!=7+int(fields[6]) or fields[1] not in ('0','1','2'):
                    raise ValueError(f'invalid budget sample: {line}')
                transcript.append(' '.join(fields[2:]))
            elif line.startswith('@R16QBEND '):
                comp,*v = map(int,line.split()[1:])
                if comp not in range(3) or len(v)!=len(COUNTS):
                    raise ValueError('invalid budget counters')
                counts[comp].update(dict(zip(COUNTS,v)))
        if set(counts)!=set(range(3)) or sum(c['groups'] for c in counts.values())==0:
            raise ValueError('missing real group counters')
        for comp,c in sorted(counts.items()):
            if not (c['new_live']<=c['live_difference']<=c['numeric_difference']<=c['groups']
                    and c['different_selected_levels']<=c['following_trials']):
                raise ValueError('inconsistent budget counters')
            groups[seq].update(c)
            rows.append(dict(sequence=seq,qp=qp,component='YUV'[comp],**c))
        identities.append(dict(sequence=seq,qp=qp,stream_sha256=sha(stream),native_log_sha256=sha(log),
                               reference=row['result'],matched_encoded_pictures=3))
    lean = ROOT/'lean'
    env = {**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    module = 'TSPred.QuantBudget'
    subprocess.run(['lake','build',module],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',module],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as tmp:
        audit = Path(tmp)/'Audit.lean'
        names = ['native_live','live_shape','shape_exits','live_iff']
        audit.write_text('import '+module+'\n'+''.join('#print axioms TSPred.R16.QuantBudget.'+n+'\n' for n in names))
        proofs = subprocess.check_output(['lake','env','lean',audit],cwd=lean,env=env,text=True)
        used = {s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if not used <= {'propext','Quot.sound','Classical.choice'} or any('.'+n not in proofs for n in names):
            raise ValueError('unexpected axiom dependency')
    cmd = ['lake','env','lean','--run','CheckQuantBudget.lean']
    checked = subprocess.check_output(cmd,cwd=lean,env=env,input='\n'.join(transcript)+'\n',text=True).strip()
    if checked!=f'PASS quantizer groups={len(transcript)}':
        raise ValueError('missing native groups')
    wrong=transcript[0].split()
    wrong[2]=str(int(wrong[2])+1)
    bad=subprocess.run(cmd,cwd=lean,env=env,input=' '.join(wrong)+'\n',text=True,capture_output=True)
    if not bad.returncode or 'native quantizer or syntax budget differs' not in bad.stderr:
        raise ValueError('corrupted estimator balance accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',rows)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,**c) for s,c in sorted(groups.items())])
    (args.out/'identity.json').write_text(json.dumps(dict(scope='R8-17 encoder trial CGs, non-final exits and following first coefficient',
        build=build_id,points=identities,checked=checked,altered_balance='rejected',proofs=proofs.splitlines()),indent=2)+'\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='part',required=True)
    build = sub.add_parser('build')
    build.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pps_r8_clean')
    point = sub.add_parser('run')
    point.add_argument('seq',choices=('BasketballPass','BQSquare'))
    point.add_argument('qp',type=int,choices=(22,37))
    summary = sub.add_parser('report')
    summary.add_argument('--out',type=Path,required=True)
    for part in (build,point,summary):
        part.add_argument('--raw',type=Path,required=True)
    for part in (point,summary):
        part.add_argument('--probe',type=Path,required=True)
        part.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    args=p.parse_args()
    args.raw=args.raw.resolve()
    if args.part=='build':
        return build_probe(args)
    args.probe=args.probe.resolve()
    args.runs=args.runs.resolve()
    return run_point(args) if args.part=='run' else report(args)


if __name__ == '__main__':
    main()
