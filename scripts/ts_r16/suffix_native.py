"""Replay the production early-CF2 predicate and selected-level debit against actual decoder and quantizer states."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from cf2_release import SUFFIX_SOURCE
from cf2_verify import frozen_header,trace
from results import ROOT,sha,write_csv
from rice_tail import lean_environment

SOURCE=Path(__file__).with_suffix('.cpp')


def build(args):
    folder=args.probe.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    header=folder/'TsR16QuantBudget.h'
    header.write_bytes(frozen_header(SUFFIX_SOURCE))
    fixed=folder/'TsFixedPrediction.h'
    fixed.write_bytes(subprocess.check_output(['git','show',SUFFIX_SOURCE+':source/Lib/CommonLib/TsFixedPrediction.h'],cwd=ROOT))
    cmd=['c++','-std=c++17','-O2','-DJVET_BJUT_TS_FIXED_PREDICTOR=1','-DJVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2=1',
         '-I',folder,'-I',ROOT/'source/Lib/CommonLib',SOURCE,'-o',folder/'suffix_native']
    subprocess.run(cmd,check=True)
    info=dict(release=SUFFIX_SOURCE,budget_header=sha(header),mapping_header=sha(fixed),
              driver_source=sha(SOURCE),executable=sha(folder/'suffix_native'))
    (folder/'identity.json').write_text(json.dumps(info,indent=2)+'\n')


def price_cases(prices):
    inputs,meta=[],[]
    with (prices/'sample.csv').open() as f:
        for row in csv.DictReader(f):
            fields=list(map(int,row['input_record'].split()))
            pred,last=fields[4],fields[7]
            level,_,_,cf2_bins,old,_,_,old_bins=fields[-8:]
            inputs.append(f'p {pred} {level} {cf2_bins}')
            meta.append((pred,level,last,cf2_bins,None))
            # Cross-check the complementary side even when the two measured
            # winners differ. Its full-pass bins were returned by xGetICRateTS.
            rank=0 if not old else 1 if old==pred else old+int(old<pred)
            first=int(not last)+(2+int(rank>1) if rank else 0)
            inputs.append(f'p {pred} {old} {first}')
            meta.append((pred,old,last,first,old_bins))
    identity=json.loads((prices/'identity.json').read_text())
    if not re.fullmatch(rf'PASS scores={len(meta)//2} different=[0-9]+',identity['checked']):
        raise ValueError('wrong quantizer winner population')
    return inputs,meta


def native(binary,data):
    result=subprocess.check_output([binary],input='\n'.join(data)+'\n',text=True).splitlines()
    if len(result)!=len(data):
        raise ValueError('incomplete native output')
    return result


def check(rows,succeeds=True):
    r=subprocess.run(['lake','env','lean','--run','CheckSuffixNative.lean'],cwd=ROOT/'lean',env=lean_environment(),
                     input='\n'.join(rows)+'\n',text=True,capture_output=True)
    if succeeds:
        m=re.fullmatch(r'PASS groups=(\d+) positions=(\d+) certificates=(\d+) prices=(\d+)',r.stdout.strip())
        if r.returncode or not m:
            raise ValueError(r.stdout+r.stderr)
        return tuple(map(int,m.groups()))
    if not r.returncode or not any(s in r.stderr for s in ('native suffix guard','native winning debit')):
        raise ValueError('damaged native output accepted')


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    binary=args.probe/'suffix_native'
    build_info=json.loads((args.probe/'identity.json').read_text())
    if sha(binary)!=build_info['executable'] or build_info['release']!=SUFFIX_SOURCE:
        raise ValueError('wrong production helper')
    subprocess.run(['lake','build','TSPred.SuffixPrice'],cwd=ROOT/'lean',env=lean_environment(),check=True)
    subprocess.run(['lake','env','leanchecker','TSPred.SuffixPrice'],cwd=ROOT/'lean',env=lean_environment(),check=True)
    points=json.loads(args.source.read_text())['points']
    details=[]
    negative=None
    for p in points:
        dest=args.raw/f"{p['mode']}_LBeu_{p['sequence']}_QP{p['qp']}.log"
        if sha(dest)!=p['log_sha256']: raise ValueError(f'wrong original trace {dest}')
        _,records=trace(dest.read_text())
        fields=[list(map(int,line.split()[1:])) for line in records]
        input_rows=[' '.join(map(str,('g',e,b,n,*ms))) for e,b,bo,n,p1,p2,*ms in fields]
        replay=[]
        for original,observed in zip(fields,native(binary,input_rows)):
            tag,mask,end=observed.split()
            if tag!='g': raise ValueError('incorrect helper group')
            replay.append(' '.join(map(str,('g',*original[:6],mask,end,*original[6:]))))
            if int(mask) and negative is None:
                negative=' '.join(map(str,('g',*original[:6],int(mask)^1,end,*original[6:])))
        g,n,c,prices=check(replay)
        if g!=len(fields) or n!=sum(a[3] for a in fields) or prices:
            raise ValueError('incomplete group comparison')
        details.append(dict(sequence=p['sequence'],mode=p['mode'],qp=p['qp'],groups=g,positions=n,
                            certified=c,source_stream=p['stream_sha256'],decoder_trace=sha(dest)))
    if negative is None:raise ValueError('no native certificate')
    check([negative],False)
    tested=0
    if args.prices:
        inputs,meta=price_cases(args.prices)
        records=[]
        for (p,q,last,bins,original),value in zip(meta,native(binary,inputs)):
            tag,rank,full=value.split()
            if tag!='p' or (original is not None and int(full)!=original):
                raise ValueError('production charge differs from the original full-pass scorer')
            records.append(' '.join(map(str,('p',p,q,last,bins,rank,full))))
        if check(records)!=(0,0,0,len(meta)): raise ValueError('missing real winner')
        bad=records[0].split();bad[-1]=str(int(bad[-1])^1)
        check([' '.join(bad)],False)
        tested=len(records)
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/'Audit.lean'
        names=('winner_charge','charged_as_original','actual_cf2','threshold_fits')
        f.write_text('import TSPred.SuffixPrice\n'+''.join('#print axioms TSPred.R16.SuffixPrice.'+n+'\n' for n in names))
        proofs=subprocess.check_output(['lake','env','lean',f],cwd=ROOT/'lean',env=lean_environment(),text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if not used<={'propext','Classical.choice','Quot.sound'} or any('.'+n not in proofs for n in names):
            raise ValueError('unexpected Lean helper dependencies')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',details)
    info=dict(build=build_info,point_source=sha(args.source),sample_source=sha(args.prices/'sample.csv') if args.prices else None,
              groups=sum(r['groups'] for r in details),positions=sum(r['positions'] for r in details),
              certified=sum(r['certified'] for r in details),quantizer_winners=tested,original_cf10_bins=tested//2,
              negative_controls=['native mask']+(['winning debit'] if tested else []),proofs=proofs.splitlines())
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','report'))
    p.add_argument('--probe',type=Path,required=True)
    p.add_argument('--source',type=Path)
    p.add_argument('--raw',type=Path)
    p.add_argument('--prices',type=Path)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    if args.action=='report' and not all((args.source,args.raw,args.out)):
        p.error('report needs its decoder source, raw directory and result directory')
    (build if args.action=='build' else report)(args)


if __name__=='__main__':
    main()
