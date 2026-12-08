"""Price two predeclared local parent switches on every regular nonzero of measured R8-17 streams."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import subprocess

from results import ROOT, pictures, sha, write_csv


def rank(pred, level):
    return 1 if pred==level else level+int(level<pred)


def trace(lines):
    totals=defaultdict(Counter)
    for line in lines:
        if not line.startswith('@R8PARENT '):
            continue
        comp,cutoff,n,cur,raw,margin,p17,p11,level,old,new,c17,c11=map(int,line.split()[1:])
        if (comp not in (0,1,2) or cutoff not in (2,10) or not 0<=n<=5 or level<1 or
                (old,new)!=(rank(p17,level),rank(p11,level)) or (old==new and c17!=c11)):
            raise ValueError(f'inconsistent native cost record {line}')
        if n<3:
            if p17!=p11: raise ValueError('sparse parents disagree')
            branch='sparse'
        else:
            if p11!=(0 if raw!=cur and margin<=0 else raw):
                raise ValueError('dense R8-11 decision')
            if margin>0:
                branch='positive'
            elif raw!=cur and raw!=0:
                branch='veto_nonzero'
            elif raw==cur:
                branch='raw_is_current'
            else:
                branch='raw_is_zero'
        cell=totals[comp,cutoff,branch]
        cell['positions']+=1
        cell['different_predictors']+=p17!=p11
        cell['different_symbols']+=old!=new
        cell['cheaper']+=c11<c17
        cell['costlier']+=c11>c17
        cell['delta_q15']+=c11-c17
    if not totals: raise ValueError('no eligible native positions')
    return totals


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path,required=True)
    p.add_argument('--decoder',type=Path,required=True)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    with (args.results/'rd_points.csv').open() as f:
        points=[r for r in csv.DictReader(f) if r['mode']=='r8_minimax']
    if len(points) not in (4,8) or any(r['status']!='measured' for r in points):
        raise ValueError('requires full registered four-QP curves')
    args.raw.mkdir(parents=True,exist_ok=False)
    cells,summary,identities=[],[],[]
    for r in points:
        stem=args.runs/r['result']
        stream=stem.with_suffix('.bin')
        source=stem.with_suffix('.encode.log')
        if sha(stream)!=r['stream_sha'] or sha(source)!=r['encode_log_sha']:
            raise ValueError('input provenance')
        path=args.raw/(stem.name+'.log')
        with path.open('x') as f:
            subprocess.run([args.decoder,'-b',stream,'-dph','1','-o',''],stdout=f,stderr=subprocess.STDOUT,check=True,
                           env={**os.environ,'TS_FIXED_PREDICTOR':'r8_minimax','TS_R16_PARENT_COSTS':'1'})
        log=path.read_text()
        n=int(r['frames'])
        if (pictures(log,n,True)!=pictures(source.read_text(),n,False) or 'TS_FIXED_PREDICTOR=r8_minimax;' not in log):
            raise ValueError('observer changed native reconstruction or profile')
        counts=trace(log.splitlines())
        head=dict(sequence=r['sequence'],qp=int(r['qp']),frames=n)
        identities.append(dict(**head,stream_sha256=sha(stream),log_sha256=sha(path)))
        for (comp,cutoff,branch),cell in sorted(counts.items()):
            cells.append(dict(**head,component='YUV'[comp],cutoff=cutoff,branch=branch,**cell))
        for name in ('positive','veto_nonzero','all_parent11'):
            selected=Counter()
            for (_,_,branch),cell in counts.items():
                if branch==name or name=='all_parent11':
                    selected.update(cell)
            summary.append(dict(**head,policy=name,eligible=selected['positions'],different_symbols=selected['different_symbols'],
                cheaper=selected['cheaper'],costlier=selected['costlier'],delta_q15=selected['delta_q15'],
                delta_estimated_bits=selected['delta_q15']/32768))
    args.out.mkdir(parents=True,exist_ok=False)
    write_csv(args.out/'strata.csv',cells)
    write_csv(args.out/'per_qp.csv',summary)
    grouped=[]
    for seq in sorted({r['sequence'] for r in summary}):
        for policy in ('positive','veto_nonzero','all_parent11'):
            rows=[r for r in summary if r['policy']==policy and r['sequence']==seq]
            if len(rows)!=4: raise ValueError('incomplete curve')
            grouped.append(dict(sequence=seq,policy=policy,
                **{k:sum(r[k] for r in rows) for k in ('eligible','different_symbols','cheaper','costlier','delta_q15','delta_estimated_bits')}))
    write_csv(args.out/'per_sequence.csv',grouped)
    (args.out/'identity.json').write_text(json.dumps(dict(scope='fixed selected q, observed cutoff, frozen CG-entry Q15 tables',
        decoder_sha256=sha(args.decoder),streams=identities),indent=2)+'\n')


if __name__=='__main__':
    main()
