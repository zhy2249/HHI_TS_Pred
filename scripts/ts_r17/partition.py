"""Finite seven-cell partition with rigorous rational bounds on the static entropy differences."""
import argparse
import csv
from fractions import Fraction
from functools import lru_cache
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path

from prefix_screen import DESIGN,CHECK,QPS,ROOT,save,entropy

ORIGINAL=(0,1,1,1,2,2,2)
CELLS=('known_small','unknown','known_large')
PRECISION=1<<80
TERMS=20


def series(z):
    # ln((1+z)/(1-z)), 0 <= z <= 1/3. Every omitted coefficient
    # is bounded by the first omitted coefficient.
    if not 0<=z<=Fraction(1,3):raise ValueError('invalid normalized logarithm')
    square=z*z
    term=z
    value=Fraction(0)
    for i in range(TERMS):
        value+=2*term/(2*i+1)
        term*=square
    return value,value+2*term/((2*TERMS+1)*(1-square))


LOG2=series(Fraction(1,3))


@lru_cache(None)
def xlogx(x):
    if x<2:return (0,0)
    power=x.bit_length()-1
    base=1<<power
    lo,hi=series(Fraction(x-base,x+base))
    unit=x*PRECISION
    return math.floor(unit*(power*LOG2[0]+lo)),math.ceil(unit*(power*LOG2[1]+hi))


@lru_cache(None)
def length(z,o):
    if not z or not o:return (0,0)
    nz,no,n=xlogx(z),xlogx(o),xlogx(z+o)
    return n[0]-nz[1]-no[1],n[1]-nz[0]-no[0]


def partitions(labels=(0,)):
    if len(labels)==7:
        if max(labels)==2:yield labels
        return
    for label in range(min(2,max(labels)+1)+1):
        yield from partitions(labels+(label,))


def grouped(rows,mapping):
    z=[0]*3
    o=[0]*3
    for (zero,one),index in zip(rows,mapping):
        z[index]+=zero
        o[index]+=one
    return list(zip(z,o))


def population(root,split,expected):
    with (root/split/'per_context.csv').open() as f:
        table=list(csv.DictReader(f))
    index={(r['sequence'],int(r['qp']),int(r['context'])):r for r in table}
    if len(table)!=len(index) or len(index)!=12*len(expected):raise ValueError('incomplete count table')
    data={}
    for seq in expected:
        samples=[]
        for qp in QPS:
            counts=[]
            for c in range(3):
                row=index[seq,qp,c]
                for state in CELLS:
                    zero,one=(int(row[state+'_'+k]) for k in ('zero','one'))
                    if c==0 and state!='known_small':
                        if zero+one:raise ValueError('unreachable cell')
                        continue
                    counts.append((one,zero) if state=='known_large' else (zero,one))
            samples.append(counts)
        data[seq]=samples
    return data


def total(samples,mapping):
    pairs=[length(z,o) for point in samples for z,o in grouped(point,mapping)]
    return sum(t[0] for t in pairs),sum(t[1] for t in pairs)


def mass(samples):
    return sum(z+o for point in samples for z,o in point)


def gain(samples,mapping):
    if mapping==ORIGINAL:return Fraction(0),Fraction(0)
    before=total(samples,ORIGINAL)
    after=total(samples,mapping)
    n=PRECISION*mass(samples)
    return Fraction(before[0]-after[1],n),Fraction(before[1]-after[0],n)


def evaluate(data):
    scored=[]
    for mapping in partitions():
        by_seq=[gain(samples,mapping) for samples in data.values()]
        lower=min(r[0] for r in by_seq)
        upper=min(r[1] for r in by_seq)
        scored.append((lower,upper,mapping))
    if len(scored)!=301 or len({r[2] for r in scored})!=301:
        raise ValueError('incomplete unlabeled partition space')
    scored.sort(key=lambda v:(-v[0],v[2]))
    return scored


def assign(mapping,data):
    # Physical labels do not affect the static objective, but do select
    # different native initialization/adaptation parameters.
    def retained(m):
        return sum(sum(cell) for points in data.values() for point in points
                   for i,cell in enumerate(point) if m[i]==ORIGINAL[i])
    choices=[tuple(order[i] for i in mapping) for order in permutations(range(3))]
    return min(choices,key=lambda m:(-retained(m),m))


def profile(seq,points,mapping,split):
    base=static=optimal=separate=chosen=0.
    for point in points:
        unfolded=[(o,z) if i in (3,6) else (z,o) for i,(z,o) in enumerate(point)]
        base+=sum(entropy(*cell) for cell in grouped(unfolded,ORIGINAL))
        static+=sum(entropy(*cell) for cell in grouped(point,ORIGINAL))
        chosen+=sum(entropy(*cell) for cell in grouped(point,mapping))
        separate+=sum(entropy(*cell) for cell in point)
        for context in range(3):
            rows=[point[i] for i,c in enumerate(ORIGINAL) if c==context]
            minority=sum(min(cell) for cell in rows)
            majority=sum(max(cell) for cell in rows)
            optimal+=entropy(minority,majority)
    if not separate<=optimal+1e-7 or not optimal<=static+1e-7:raise ValueError('inconsistent entropy ordering')
    lo,hi=gain(points,mapping)
    return dict(split=split,sequence=seq,events=mass(points),parent_bits=base,prefix_bits=static,
                optimal_polarity_bits=optimal,independent_cell_bits=separate,partition_bits=chosen,
                extra_saved_bits=static-chosen,gain_lower_nats_per_event=str(lo),gain_upper_nats_per_event=str(hi))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'docs/experiments/results/r17_binary')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    design=population(args.data,'static_design',DESIGN)
    scored=evaluate(design)
    lo,hi,top=scored[0]
    contenders=[m for a,b,m in scored if b>=lo]
    mapping=assign(top,design)
    # Only now load the eight remaining sequences.
    held=population(args.data,'static_check',CHECK)
    measurements=[profile(s,rows,mapping,label) for label,grid in [('design',design),('check',held)]
                  for s,rows in grid.items()]
    check=[r for r in measurements if r['split']=='check']
    improved=sum(Fraction(r['gain_lower_nats_per_event'])>0 for r in check)
    saved=sum(Fraction(r['gain_lower_nats_per_event'])*r['events'] for r in check)
    sources={name:hashlib.sha256((args.data/name/'per_context.csv').read_bytes()).hexdigest()
             for name in ('static_design','static_check')}
    result=dict(cell_order=['0 small',*[f'{c} {s}' for c in (1,2) for s in CELLS]],fixed_error_labels=True,
                original=ORIGINAL,canonical=top,physical=mapping,possible_maximizers=contenders,
                bound_scale=PRECISION,series_terms=TERMS,design_minimum_nats_per_event=[str(lo),str(hi)],
                check_improved=improved,check_total_positive=saved>0,
                qualifies_for_replay=lo>0 and improved>=6 and saved>0,sources=sources)
    args.out.mkdir(parents=True)
    save(args.out/'partitions.csv',[dict(canonical=''.join(map(str,m)),lower=str(a),upper=str(b)) for a,b,m in scored])
    save(args.out/'sequences.csv',measurements)
    (args.out/'identity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main()
