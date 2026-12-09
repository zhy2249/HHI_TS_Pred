"""Independently replay the 301 rational score intervals and the emitted context route in Lean."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess

from partition import DESIGN,population
from verify import verify_theorems,LEAN,ENV
from native import RAW,ROOT,sha


def certificate(data):
    design=population(data,'static_design',DESIGN)
    rows=[];magnitudes=set()
    for seq in DESIGN:
        for point in design[seq]:
            rows.append('C '+' '.join(str(n) for cell in point for n in cell))
            for mask in range(1,128):
                subset=[cell for i,cell in enumerate(point) if mask & (1<<i)]
                z=sum(x for x,y in subset)
                o=sum(y for x,y in subset)
                magnitudes.update((z,o,z+o))
    rows.extend(f'X {x}' for x in sorted(magnitudes))
    with (data/'partition/partitions.csv').open() as f:
        for r in csv.DictReader(f):
            a,b=Fraction(r['lower']),Fraction(r['upper'])
            rows.append(f"P {r['canonical']} {a.numerator} {a.denominator} {b.numerator} {b.denominator}")
    return rows,len(magnitudes)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'docs/experiments/results/r17_binary')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    names=['lower_bound','attained','best_polarity','selected_assignment','valid_context','same_slot','bank_synchrony']
    proofs=verify_theorems('TSPred.PrefixPartition','TSPred.R17.Partition',names)
    proofs+=verify_theorems('TSPred.PartitionLog','TSPred.R17.PartitionLog',['enclosure','normalized','count_length'])
    rows,values=certificate(args.data)
    n=changed=0
    with (args.data/'grouped_current/per_point.csv').open() as f:
        for r in csv.DictReader(f):
            path=RAW/'group_traces'/f"{r['sequence']}_{r['qp']}.log"
            if sha(path)!=r['log_sha256']:raise ValueError('changed group trace')
            n+=int(r['events']);changed+=int(r['rerouted'])
            for line in path.read_text().splitlines():
                if line.startswith('@R17G '):
                    v=line.split()[1:]
                    rows.append('G '+' '.join(v[i] for i in (2,3,4,6,8)))
    def run(data):
        return subprocess.run(['lake','env','lean','--run','CheckPartition.lean'],input='\n'.join(data)+'\n',
                              text=True,capture_output=True,cwd=LEAN,env=ENV)
    r=run(rows)
    if r.returncode or r.stdout.strip()!=f'PASS partitions=301 events={n} rerouted={changed}':
        raise ValueError(r.stdout+r.stderr)
    invalid=run(['G 1 2 1 0 1'])
    if not invalid.returncode or 'native partition decision' not in invalid.stderr:
        raise ValueError('corrupt context choice accepted')
    result=dict(checked=r.stdout.strip(),log_values_recomputed=values,negative_control='rejected',
                checker=sha(LEAN/'CheckPartition.lean'),proofs=proofs)
    with args.out.open('x') as f:
        json.dump(result,f,indent=2);f.write('\n')
    print(result['checked'])


if __name__=='__main__':
    main()
