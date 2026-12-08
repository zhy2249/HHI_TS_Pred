"""Compare R8-17 and late CF2 inside the original native inter-component owner."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from cf2_price import VERSION
from cf2_verify import frozen_header
from compile_unit import relink_units
from results import ROOT, picture_rd, pictures, sha, write_csv
from rice_tail import lean_environment

CASES = (('BasketballPass',27),('BQSquare',37))
MODE = 'r8_minimax'
SCRIPTS = Path(__file__).resolve().parent
BASE = ROOT/'docs/experiments/results/r16_spatial'
QUANT = Path('source/Lib/CommonLib/QuantRDOQ.cpp')
INTER = Path('source/Lib/EncoderLib/InterSearch.cpp')
KEYS = ('component','q_changed','invalid_parent','invalid_corrected','cbf_parent','cbf_corrected',
        'cost_direction','strict_new_best')
READ_RESULTS = """          static_assert(WCG_EXT && RDOQ_CHROMA_LAMBDA);
          const auto ownerRead = [&]() -> R16OwnerProbe::Result {
            const bool cbf = TU::getCbfAtDepth(tu,compID,currDepth);
            const bool unadjusted = !currAbsSum && isFirstTr && !m_encCfg->m_lumaLevelToDeltaQPMapping.isEnabled();
            return {currCompFracBits,currCompDist,m_pcRdCost->calcRdCost(0,1,unadjusted),
                    currCompCost,!currAbsSum && !isFirstTr,cbf,currAbsSum};
          };
          R16OwnerProbe::observe(tu,compID,tr,*m_CABACEstimator,minCost[compID],evaluate,ownerRead);"""


def replace_one(source, original, new):
    if source.count(original)!=1:
        raise ValueError(f'expected one insertion: {original}')
    return source.replace(original,new)


def build(args):
    raw=args.probe.resolve()
    raw.mkdir(parents=True,exist_ok=False)
    (raw/'TsR16QuantBudget.h').write_bytes(frozen_header())
    phase=SCRIPTS/'cf2_owner_phase.h'
    probe=SCRIPTS/'cf2_owner_probe.h'
    files=[]
    for rel in (QUANT,INTER):
        source=subprocess.check_output(['git','show',f'{VERSION}:{rel}'],cwd=ROOT,text=True)
        if rel==QUANT:
            include='#include "TsR16QuantBudget.h"'
            source=replace_one(source,include,include+f'\n#include "{phase}"')
            guard='useCf2 && syntaxBudget.correctBypass(estimatedBudget)'
            source=replace_one(source,guard,guard+' && R16OwnerProbe::useCorrectedPrice()')
        else:
            inc='#include "CommonLib/TsR13PredDetail.h"'
            source=replace_one(source,inc,inc+f'\n#include "{probe}"')
            call='          TsFixedPrediction::r8OwnerSearch(tu,compID,false,tr,*m_CABACEstimator,4,evaluate);'
            source=replace_one(source,call,READ_RESULTS)
        generated=raw/rel.name
        generated.write_text(f'#line 1 "{ROOT/rel}"\n'+source)
        files.append((ROOT/rel,generated))
    relink_units(args.build.resolve(),raw,files,['EncoderApp'])
    identity=dict(source=VERSION,modified_units={str(u.relative_to(ROOT)):sha(g) for u,g in files},
                  headers={p.name:sha(p) for p in (phase,probe,raw/'TsR16QuantBudget.h')},
                  linked_archives={k:sha(raw/k) for k in ('libCommonLib.a','libEncoderLib.a')},
                  encoder_sha256=sha(raw/'EncoderApp'))
    (raw/'build.json').write_text(json.dumps(identity,indent=2)+'\n')


def sources(panel=BASE/'dev_cf2_3'):
    with (panel/'rd_points.csv').open() as f:
        points={(r['sequence'],int(r['qp'])):r for r in csv.DictReader(f)
                if r['mode']==MODE and (r['sequence'],int(r['qp'])) in CASES}
    if set(points)!=set(CASES) or any(r['status']!='measured' or r['md5_pocs']!='3' for r in points.values()):
        raise ValueError('incomplete preregistered parent points')
    return points


def validate(row, case, probe, runs, marker=None):
    if marker is None:
        marker=json.loads((case/'ok.json').read_text())
    attempt=case/marker['attempt']
    parent=runs/row['result']
    stream=attempt/'trace.bin'
    enc=attempt/'trace.encode.log'
    dec=attempt/'trace.decode.log'
    release=parent.with_suffix('.encode.log')
    build_info=json.loads((probe/'build.json').read_text())
    if (marker['encoder_sha256']!=build_info['encoder_sha256'] or sha(probe/'EncoderApp')!=build_info['encoder_sha256'] or
            sha(runs/'release_v7/DecoderApp')!=row['decoder_sha'] or sha(release)!=row['encode_log_sha'] or
            sha(stream)!=row['stream_sha'] or sha(parent.with_suffix('.bin'))!=row['stream_sha'] or
            picture_rd(enc)!=picture_rd(release)):
        raise ValueError(f'parent identity changed at {case}')
    actual=enc.read_text()
    if (f'TS_FIXED_PREDICTOR={MODE};' not in actual or 'TS R16 RDOQ-CF2=1;' not in actual or
            pictures(actual,3,False)!=pictures(release.read_text(),3,False) or
            pictures(actual,3,False)!=pictures(dec.read_text(),3,True) or
            f'TS_FIXED_PREDICTOR={MODE};' not in dec.read_text()):
        raise ValueError(f'parent readback mismatch at {case}')
    return actual,dict(sequence=row['sequence'],qp=int(row['qp']),frames=3,stream_sha256=sha(stream),
                       parent_encoder=row['encoder_sha'],native_decoder=row['decoder_sha'],
                       encode_log_sha256=sha(enc),decode_log_sha256=sha(dec))


def capture(args):
    points=sources(args.panel)
    env={**os.environ,'TS_FIXED_PREDICTOR':MODE}
    build_info=json.loads((args.probe/'build.json').read_text())
    if sha(args.probe/'EncoderApp')!=build_info['encoder_sha256']:
        raise ValueError('unexpected owner observer')
    for seq,qp in CASES:
        row=points[seq,qp]
        case=args.raw.resolve()/f'{seq}_Q{qp}'
        case.mkdir(parents=True,exist_ok=True)
        if not (case/'ok.json').exists():
            sub=case/f'attempt_{1+len(list(case.glob("attempt_*"))):02d}'
            sub.mkdir()
            parent=args.runs/row['result']
            receipt=json.loads(parent.with_suffix('.done.json').read_text())
            if receipt['fingerprint']!=row['resume_fingerprint'] or sha(Path(receipt['command'][0]))!=row['encoder_sha']:
                raise ValueError('unexpected parent command')
            cmd=receipt['command'].copy()
            cmd[0]=str((args.probe/'EncoderApp').resolve())
            cmd[cmd.index('-b')+1]=str(sub/'trace.bin')
            with (sub/'trace.encode.log').open('x') as log:
                subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
            with (sub/'trace.decode.log').open('x') as log:
                subprocess.run([args.runs/'release_v7/DecoderApp','-b',sub/'trace.bin','-dph','1','-o',''],
                               cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
            # Publish success only after validating the trial against the frozen parent.
            marker=dict(attempt=sub.name,encoder_sha256=build_info['encoder_sha256'],command=cmd)
            provisional=case/'candidate.json'
            provisional.write_text(json.dumps(marker,indent=2)+'\n')
            validate(row,case,args.probe,args.runs,marker=marker)
            provisional.replace(case/'ok.json')
        validate(row,case,args.probe,args.runs)


def summarize(seq,qp,log):
    coverage, strata, samples = {}, {}, []
    for line in log.splitlines():
        if not line.startswith('@R16OWNER'):
            continue
        name,*fields=line.split()
        if name=='@R16OWNERCOVER':
            c,eligible,paired,checked=map(int,fields)
            if c in coverage or checked!=min(32,paired) or not 0<=paired<=eligible:
                raise ValueError('inconsistent coverage')
            coverage[c]=(eligible,paired,checked)
        elif name=='@R16OWNERCOUNT':
            *key,count=map(int,fields)
            if len(key)!=len(KEYS) or tuple(key) in strata or count<=0:
                raise ValueError('inconsistent owner stratum')
            strata[tuple(key)]=count
        elif name=='@R16OWNER':
            if len(fields)!=28:
                raise ValueError('incomplete native owner sample')
            samples.append(fields)
    counts=Counter()
    for f in samples:
        counts[tuple(int(f[i]) for i in (0,7,15,22,16,23,26,27))]+=1
    if counts!={k:min(16,n) for k,n in strata.items()} or not coverage:
        raise ValueError('unstable or missing stratified samples')
    groups=[]
    for c,(eligible,paired,checked) in sorted(coverage.items()):
        selected=[(k,n) for k,n in strata.items() if k[0]==c]
        if sum(n for k,n in selected)!=paired:
            raise ValueError('owner trial count differs from certified coverage')
        groups.append(dict(sequence=seq,qp=qp,component=c,eligible=eligible,certified=paired,
                           buffer_and_ctx_replays=checked,q_changed=sum(n for k,n in selected if k[1]),
                           valid_changed=sum(n for k,n in selected if k[1] and not (k[2] or k[3])),
                           valid_changed_lower=sum(n for k,n in selected if k[1] and not (k[2] or k[3]) and k[6]<0),
                           valid_changed_new_best=sum(n for k,n in selected if k[1] and not (k[2] or k[3]) and k[7])))
    return groups,[dict(sequence=seq,qp=qp,**dict(zip(KEYS,k)),owners=n) for k,n in sorted(strata.items())],samples


def report(args):
    if args.out.exists(): raise FileExistsError(args.out)
    groups,strata,measurements,samples=[],[],[],[]
    for (seq,qp),row in sources(args.panel).items():
        contents,identity=validate(row,args.raw/f'{seq}_Q{qp}',args.probe,args.runs)
        cover,counts,detail=summarize(seq,qp,contents)
        groups.extend(cover)
        strata.extend(counts)
        measurements.append(identity)
        samples.extend((seq,qp,fields) for fields in detail)
    lean=ROOT/'lean'
    env=lean_environment()
    for cmd in (['lake','build','TSPred.InterOwner'],['lake','env','leanchecker','TSPred.InterOwner']):
        subprocess.run(cmd,cwd=lean,env=env,check=True)
    records=[' '.join(f[11:]) for _,_,f in samples]
    def check(data):
        return subprocess.run(['lake','env','lean','--run','CheckInterOwner.lean'],input='\n'.join(data)+'\n',
                              cwd=lean,env=env,text=True,capture_output=True)
    tested=check(records)
    if tested.returncode or tested.stdout.strip()!=f'PASS owner pairs={len(samples)}':
        raise ValueError(tested.stdout+tested.stderr)
    zero='0 0 4607182418800017408 0 0 0 0'
    bad=(records[0] if records else f'{zero} {zero} 0 0 0').split()
    bad[3]=str(int(bad[3])^1)
    rejected=check([' '.join(bad)])
    if rejected.returncode==0 or 'native inter score mismatch' not in rejected.stderr:
        raise ValueError('corrupt native inter cost accepted')
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/'Axioms.lean'
        names=('offered','minimum','earlier_on_tie','improves_previous_search')
        f.write_text('import TSPred.InterOwner\n'+''.join('#print axioms TSPred.R16.InterOwner.'+n+'\n' for n in names))
        proofs=subprocess.check_output(['lake','env','lean',f],cwd=lean,env=env,text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if not used<={'propext','Classical.choice','Quot.sound'} or any('.'+n not in proofs for n in names):
            raise ValueError('unexpected Lean inter-owner dependencies')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_component.csv',groups)
    write_csv(args.out/'strata.csv',strata)
    fields='component poc x y width height cu_qp changed hits_parent hits_corrected buffers_checked'.split()
    fields += [f'{v}_{p}' for p in ('parent','corrected') for v in ('frac','dist','scale','cost','invalid','cbf','abs_sum')]
    fields += ['previous_cost','cost_direction','strict_new_best']
    write_csv(args.out/'sample.csv',[dict(sequence=seq,qp=qp,**dict(zip(fields,s))) for seq,qp,s in samples])
    result=dict(probe=json.loads((args.probe/'build.json').read_text()),sources=measurements,
                scope='R8-17 separate inter TS, late CF2 shadow, always commit parent',
                lean_pairs=len(samples),readback_pictures=6,negative_control='rejected',proofs=proofs.splitlines(),
                both_materials_have_valid_new_best=all(any(r['sequence']==s and r['valid_changed_new_best']
                                                       for r in groups) for s,q in CASES))
    (args.out/'identity.json').write_text(json.dumps(result,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('build','capture','report'))
    parser.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_cf2_v11')
    parser.add_argument('--probe',type=Path,default=ROOT/'runs/ts_amp/cf2_owner_probe')
    parser.add_argument('--panel',type=Path,default=BASE/'dev_cf2_3')
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--raw',type=Path,default=ROOT/'runs/ts_amp/cf2_owner_cases')
    parser.add_argument('--out',type=Path,default=BASE/'cf2_owner_dev')
    args=parser.parse_args()
    globals()[args.action](args)


if __name__=='__main__':
    main()
