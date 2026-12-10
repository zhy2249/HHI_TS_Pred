"""Screen joint distortion and rate constraints on verified Current luma witnesses."""
import argparse
import csv
import gzip
from itertools import product
import json
from pathlib import Path
import subprocess

from line_screen import ENV, LEAN, RAW, digest, problem, verify_theorems, write_csv

DATA = RAW.parents[1] / 'docs/experiments/results/r18_lattice'


def frontier(points):
    # For equal distortion, the smallest rate comes first. Later rows are
    # dominated unless they improve on every rate seen so far.
    best = None
    kept = []
    for d,r in sorted(points):
        if best is None or r<best:
            kept.append((d,r))
            best=r
    return kept


def feasible(z):
    return max(z)<=0


def order(z):
    return sum(z),z[0],z[1]


def optimum(options):
    return min(options,key=order)


def combine(groups):
    result=[(0,0)]
    peak=1
    for moves in groups:
        if len(result)*len(moves)>200000:
            raise ValueError('state budget exceeded')
        result=frontier((a+c,b+d) for a,b in result for c,d in moves)
        peak=max(peak,len(result))
    return result,peak


def analyze(record,checks):
    width,height,base,_,options,square,energy,local,_=problem(record)
    rows=[]
    for color in range(3):
        positions=[i for i,v in enumerate(base) if v and (i%width+2*(i//width))%3==color]
        groups=[]
        per_site=[0,0]
        unrestricted=[0,0]
        volume=1
        for p in positions:
            moves=[]
            for a in options[p]:
                d=square[p][a]-square[p][base[p]]
                r=local(base,p,a)-local(base,p,base[p])-d
                moves.append((d,r))
            volume*=len(moves)
            groups.append(moves)
            for current,chosen in ((per_site,optimum(filter(feasible,moves))),
                                   (unrestricted,optimum(moves))):
                current[0]+=chosen[0]
                current[1]+=chosen[1]
        kept,peak=combine(groups)
        joint=optimum(filter(feasible,kept))
        if sum(unrestricted)>sum(joint) or sum(joint)>sum(per_site):
            raise ValueError('constraint nesting violated')
        brute=volume<=256
        if brute:
            pairs=[]
            for path in product(*(options[i] for i in positions)):
                alt=base.copy()
                d=0
                for i,a in zip(positions,path):
                    alt[i]=a
                    d+=square[i][a]-square[i][base[i]]
                pairs.append((d,energy(alt)-energy(base)-d))
            if frontier(pairs)!=kept:
                raise ValueError('complete plane disagrees with additive frontier')
        checks.append([*record,color,*joint,len(kept)])
        rows.append((tuple(per_site),joint,tuple(unrestricted),peak,brute))
    a,b,c=(optimum(r[k] for r in rows) for k in range(3))
    result=dict(width=width,height=height,positive=sum(x!=0 for x in base),
                individual_d=a[0],individual_r=a[1],joint_d=b[0],joint_r=b[1],
                unconstrained_d=c[0],unconstrained_r=c[1],
                individual_gain=-sum(a),joint_gain=-sum(b),unconstrained_gain=-sum(c),
                extra=sum(a)-sum(b),strict=int(sum(b)<sum(a) and max(b)<0),
                largest_frontier=max(r[3] for r in rows),exhaustive_colors=sum(r[4] for r in rows))
    return result,rows


def screen(panel,folder):
    with (panel/'receipts.csv').open() as f:
        receipts=list(csv.DictReader(f))
    rows=[]
    colors=[]
    checks=[]
    for point in receipts:
        seq,start,q=(point[k] for k in ('sequence','start','qp'))
        path=folder/f'{seq}_s{start}_q{q}'
        ok=json.loads((path/'ok.json').read_text())
        archive=path/ok['attempt']/'encode.log.gz'
        if digest(archive)!=point['observer_log_sha256']:
            raise ValueError('witness source changed')
        with gzip.open(archive,'rt') as f:
            n=0
            for line in f:
                if line.startswith('@R18T '):
                    n+=1
                if line.startswith('@R18T 3 '):
                    r=list(map(int,line.split()[1:]))
                    key=dict(sequence=seq,start=start,qp=q,sample=n)
                    result,groups=analyze(r,checks)
                    rows.append(dict(**key,**result))
                    for k,(individual,joint,free,peak,brute) in enumerate(groups):
                        colors.append(dict(**key,color=k,individual_gain=-sum(individual),
                                           joint_d=joint[0],joint_r=joint[1],joint_gain=-sum(joint),
                                           unconstrained_gain=-sum(free),extra=sum(individual)-sum(joint),
                                           peak=peak,exhaustive=int(brute)))
    return rows,checks,colors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panel',type=Path,default=DATA/'selected8')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():
        parser.error('use a new destination')
    rows,checks,colors=screen(args.panel,RAW/'j_selected')
    if not checks:
        raise ValueError('no feedback trials')
    proofs=verify_theorems('TSPred.Frontier','TSPred.R18.Frontier',
                            ['prune_sound','prune_covers','equivalent_limits','exact_budget'])
    def replay(data):
        return subprocess.run(['lake','env','lean','--run','CheckFrontier.lean'],cwd=LEAN,env=ENV,
                               input=''.join(' '.join(map(str,r))+'\n' for r in data),
                               text=True,capture_output=True,timeout=90)
    ok=replay(checks)
    if ok.returncode or ok.stdout.strip()!=f'PASS {len(checks)}':
        raise ValueError(ok.stdout+ok.stderr)
    bad=checks[0].copy()
    bad[-2]+=1
    failure=replay([bad])
    if not failure.returncode or 'frontier mismatch' not in failure.stderr:
        raise ValueError('incorrect optimum accepted')
    summary=[]
    for seq in sorted({r['sequence'] for r in rows}):
        group=[r for r in rows if r['sequence']==seq]
        summary.append(dict(sequence=seq,tus=len(group),colors=3*len(group),
                     **{k:sum(r[k] for r in group) for k in ('positive','exhaustive_colors','individual_gain',
                             'joint_gain','unconstrained_gain','extra','strict')},
                     largest_frontier=max(r['largest_frontier'] for r in group)))
    info=dict(panel=digest(args.panel/'identity.json'),total_colors=len(checks),proofs=proofs,
              passed=all(r['strict']>0 for r in summary),corrupt_optimum='rejected',
              spec=digest(LEAN/'TSPred/Frontier.lean'),checker=digest(LEAN/'CheckFrontier.lean'),
              unit='1/(256*32768) bit equivalent')
    args.out.mkdir(parents=True)
    write_csv(args.out/'samples.csv',rows)
    write_csv(args.out/'colors.csv',colors)
    write_csv(args.out/'summary.csv',summary)
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    main()
