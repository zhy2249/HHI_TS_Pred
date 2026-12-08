"""Check the suffix-length CF2 criterion on the native two pass endpoints of the frozen parent streams."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from cf2_verify import trace
from results import ROOT, sha, write_csv

COLS=('groups','positions','estimated_ten','actual_two','actual_two_above_one',
      'certified_two','certified_nonzero','certified_above_one')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/cf2_state_dev/identity.json')
    p.add_argument('--raw',type=Path,default=ROOT/'runs/ts_amp/cf2_state_dev')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--rank-price',action='store_true',help='also measure coverage from equality of rank-zero and rank-one prices')
    args=p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    source=json.loads(args.source.read_text())
    lean=ROOT/'lean'
    env={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    suffix='RankCut' if args.rank_price else 'SuffixCut'
    module='TSPred.R16.'+suffix
    target='TSPred.'+suffix
    cols=COLS + (('additional','additional_zero','additional_one','additional_above_one','additional_native_ten')
                 if args.rank_price else ())
    subprocess.run(['lake','build','TSPred.RankCut'],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',target],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as tmp:
        proof=Path(tmp)/'Audit.lean'
        names=(('lower_bound','attained','big_cut','large_iff','same_rate','same_winner','threshold_fits')
               if args.rank_price else ('actual_cut','certified','attainable','forced_iff'))
        proof.write_text('import '+target+'\n'+''.join('#print axioms '+module+'.'+name+'\n' for name in names))
        audit=subprocess.check_output(['lake','env','lean',proof],cwd=lean,env=env,text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',audit) for s in g.split(',')}
        if any('.'+n not in audit for n in names) or not used <= {'propext','Quot.sound','Classical.choice'}:
            raise ValueError('unexpected proof dependencies')
    cmd=['lake','env','lean','--run','CheckSuffixCut.lean']
    if args.rank_price:
        cmd.append('--rank-price')
    details, totals, bad = [], defaultdict(Counter), None
    for point in source['points']:
        seq,mode,qp=point['sequence'],point['mode'],point['qp']
        log=args.raw/f'{mode}_LBeu_{seq}_QP{qp}.log'
        if sha(log)!=point['log_sha256']:
            raise ValueError(f'changed native capture: {log}')
        _,records=trace(log.read_text())
        rows=[row.split(' ',1)[1] for row in records]
        checked=subprocess.check_output(cmd,cwd=lean,env=env,input='\n'.join(rows)+'\n',text=True).split()
        if checked[0]!='PASS' or int(checked[1])!=len(rows) or len(checked)!=len(cols)+1:
            raise ValueError('incomplete native suffix check')
        counts=dict(zip(cols,map(int,checked[1:])))
        if not counts['certified_above_one']<=counts['actual_two_above_one']<=counts['actual_two']:
            raise ValueError('mismatch with actual second-pass endpoint')
        if args.rank_price:
            small=counts['additional_zero']+counts['additional_one']
            if (small+counts['additional_above_one']!=counts['additional'] or
                counts['additional_native_ten']>small or
                counts['additional_above_one']+counts['certified_above_one']>counts['actual_two_above_one']):
                raise ValueError('inconsistent incremental price coverage')
        details.append(dict(sequence=seq,mode=mode,qp=qp,**counts))
        totals[seq,mode].update(counts)
        if bad is None:
            for row in rows:
                fields=list(map(int,row.split()))
                if max(fields[6:]) and fields[5]>0:
                    fields[5]-=1
                    bad=' '.join(map(str,fields))
                    break
    if bad is None:
        raise ValueError('no actual second pass')
    broken=subprocess.run(cmd,cwd=lean,env=env,input=bad+'\n',capture_output=True,text=True)
    if not broken.returncode or 'native pass endpoint' not in broken.stderr:
        raise ValueError('altered native cutoff accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',details)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,mode=m,**v) for (s,m),v in sorted(totals.items())])
    with (args.out/'identity.json').open('x') as f:
        json.dump(dict(input_sha256=sha(args.source),native_observer=source['observer'],
            scope=('extra coverage for ranks >=2 beyond the suffix-only cutoff, significant CG and old estimate >=8'
                   if args.rank_price else 'transmitted significant CG, old sequential estimate >=8, actual parent ranks'),
            proofs=audit.splitlines(),changed_native_endpoint='rejected'),f,indent=2)
        f.write('\n')


if __name__=='__main__':
    main()
