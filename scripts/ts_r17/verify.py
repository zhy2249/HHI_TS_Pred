"""Check every logged magnitude decision, budget, native Q15 price and reverse map in Lean."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from native import measure,ROOT,RAW,sha

LEAN=ROOT/'lean'
ENV={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}


def verify_theorems(module,namespace,names):
    for command in (['lake','build',module],['lake','env','leanchecker',module]):
        subprocess.run(command,cwd=LEAN,env=ENV,check=True)
    with TemporaryDirectory() as tmp:
        proof=Path(tmp)/'Axioms.lean'
        proof.write_text(f'import {module}\n'+''.join(f'#print axioms {namespace}.{n}\n' for n in names))
        output=subprocess.check_output(['lake','env','lean',proof],cwd=LEAN,env=ENV,text=True)
    used={v.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',output) for v in g.split(',')}
    if not used<={'propext','Quot.sound','Classical.choice'} or any(f'{namespace}.{n}' not in output for n in names):
        raise ValueError('unexpected proof dependencies')
    return output.splitlines()


def replay(records,price):
    cmd=['lake','env','lean','--run','CheckBinaryMagnitude.lean']
    if price:cmd.append('--price')
    return subprocess.run(cmd,cwd=LEAN,env=ENV,
                          input='\n'.join(records)+'\n',capture_output=True,text=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=RAW/'current_traces')
    p.add_argument('--points',type=Path,default=ROOT/'docs/experiments/results/r17_binary/native_current/per_point.csv')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--price',action='store_true')
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    names=['exact_sound','merge_sound','flag_identity','involution','advance_sound','even_ambiguity',
           'read_pack','synchronized','bypass_zero_regular','price_exact']
    proofs=verify_theorems('TSPred.BinaryMagnitude','TSPred.R17',names)
    polarity=verify_theorems('TSPred.PricePolarity','TSPred.R17.PricePolarity',
                             ['small_optimal','large_optimal','no_unconditional_exchange','inverse','synchronized'])
    if args.price:proofs.extend(polarity)
    checked=[];negative=None
    with args.points.open() as f:points=list(csv.DictReader(f))
    for row in points:
        path=args.raw/f"{row['sequence']}_{row['qp']}.log"
        if sha(path)!=row['log_sha256']:raise ValueError('native trace identity')
        counters,records=measure(path.read_text(),args.price)
        if any(float(row[k])!=v for k,v in counters.items()):raise ValueError('incorrect native totals')
        expected=[counters[k] for k in ('tus','events','flipped','parent_q15','alternative_q15')]
        expected.append(int(counters['parent_q15']-32768*counters['frozen_saved_bits']))
        actual=replay(records,args.price)
        if actual.returncode or actual.stdout.strip()!='PASS '+' '.join(map(str,expected)):
            raise ValueError(actual.stdout+actual.stderr)
        if negative is None and counters['flipped']:
            bad=records.copy()
            index=next(i for i,s in enumerate(bad) if s.startswith('E ') and s.split()[5]!=s.split()[7])
            fields=bad[index].split()
            fields[7]=str(int(fields[7])^1)
            bad[index]=' '.join(fields)
            end=next(i for i in range(index,len(bad)) if bad[i].startswith('TU '))
            failure=replay(bad[:end+1],args.price)
            if failure.returncode==0 or 'native magnitude prefix mismatch' not in failure.stderr:
                raise ValueError('corrupt native bit accepted')
            negative='rejected'
        checked.append(dict(sequence=row['sequence'],qp=int(row['qp']),verified=actual.stdout.strip(),log_sha256=sha(path)))
        print(path.name,actual.stdout.strip(),flush=True)
    if not checked or not negative:raise ValueError('insufficient replay coverage')
    with args.out.open('x') as f:
        json.dump(dict(module=sha(LEAN/'TSPred/BinaryMagnitude.lean'),checker=sha(LEAN/'CheckBinaryMagnitude.lean'),
                       price=sha(LEAN/'TSPred/PricePolarity.lean') if args.price else None,
                       theorems=proofs,replay=checked,flipped_bit_negative=negative),f,indent=2)
        f.write('\n')


if __name__=='__main__':
    main()
