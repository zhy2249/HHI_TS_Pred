#!/usr/bin/env python3
"""Attribute the projection gap to calibration, whether support changes, and the direction of those changes."""
import argparse
from collections import defaultdict
from fractions import Fraction
import csv
import gzip
import json
from pathlib import Path
import subprocess
from ts_grid_fit import native_table
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import INDEX,D
from ts_r83_projection import project


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--set',choices=('development','heldout','prospective'),required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    results=ROOT/'docs/experiments/results';model=results/'r83_projection/model/frozen.json'
    fit=json.loads(model.read_text());price=native_table();lo=INDEX[list(D).index(-30)];hi=INDEX[list(D).index(7)]
    table={(k['band'],k['area']):project(k['mass'],price,lo,hi)[0] for k in fit['classes']}
    source=results/'r82_target'/a.set/'identity.json'
    comparison={r['name']:r for r in csv.DictReader((results/'r83_projection'/a.set/'points.csv').open())}
    rows=[];witness=[];signatures={}
    for ref in json.loads(source.read_text())['observations']:
        n=ref['name'];directory=ROOT/'runs/ts_r82/targets'/n;receipt=directory/'ok.json';m=json.loads(receipt.read_text())
        if sha(receipt)!=ref['receipt'] or sha(directory/'hist.csv.gz')!=m['files']['hist.csv.gz']:raise ValueError('changed native target')
        grids=[defaultdict(lambda:[[0,0] for _ in range(3)]) for _ in range(2)]
        with gzip.open(directory/'hist.csv.gz','rt') as fp:
            for v in csv.DictReader(fp):
                if int(v['valid'])==0:continue
                band,area,j,intQP,tid,poc,drift,b,cnt=(int(v[k]) for k in ('band','log2_area','row','qp','tid','poc','drift','bit','count'))
                key=(j,band,area,intQP,tid,poc%16);action={0:0,-1:1,1:2}[drift]
                grids[0][key[:3]][action][b]+=cnt;grids[1][key][action][b]+=cnt
        for level,grid in zip(('row_band_size','row_band_size_QP_TId_GOP'),grids):
            parts=[Fraction() for _ in range(3)];total=equal_gap=unequal_gap=mixed_change=mixed_sign=0;seen=set()
            for key,counts in sorted(grid.items()):
                j,band,area=key[:3];weights=[sum(x) for x in counts];N=sum(weights);M=weights[1]+weights[2]
                policies=[j,int(lo[j]),int(hi[j])];cost=[[int(a) for a in price[q]] for q in policies]
                q=int(table[band,area][j]);stu=[int(x) for x in price[q]]
                def paid(counts,p):return counts[0]*p[0]+counts[1]*p[1]
                marginal=[sum(q[b] for q in counts) for b in range(2)];student=paid(marginal,stu);actual=sum(paid(c,x) for c,x in zip(counts,cost))
                total+=student-actual;eq=paid(counts[0],stu)-paid(counts[0],cost[0]);equal_gap+=eq;unequal_gap+=student-actual-eq
                if not M:
                    parts[0]+=student-actual;continue
                all_cross=sum(weight*paid(marginal,x) for weight,x in zip(weights,cost))
                changed=[counts[1][b]+counts[2][b] for b in (0,1)]
                inner=M*paid(counts[0],cost[0])+sum(weight*paid(changed,x) for weight,x in zip(weights[1:],cost[1:]))
                nums=[M*(N*student-all_cross),M*all_cross-N*inner,N*(inner-M*actual)]
                if sum(nums)!=N*M*(student-actual):raise ValueError('inexact support-class allocation')
                for i,val in enumerate(nums):parts[i]+=Fraction(val,N*M)
                mixed_change+=N*bool(weights[0]);mixed_sign+=M*bool(weights[1] and weights[2])
                pattern=tuple(x>0 for c in counts for x in c)
                if pattern not in seen and sum(weights)>1:
                    seen.add(pattern);fields=[v for c,p in zip(counts,cost) for v in (*c,*p)]
                    witness.append(' '.join(map(str,(*fields,student,all_cross,inner,actual,*nums))))
            old=comparison[n];expected=round(32768*(float(old['area_near_delta_bits'])-float(old['teacher_delta_bits'])))
            if sum(parts)!=total or total!=expected:raise ValueError('R83 actual price gap failed to close')
            rows.append(dict(name=n,stratum=level,gates=m['gates'],fixed_history_bits=m['native_bits'],mixed_change=mixed_change,
                mixed_direction=mixed_sign,student_minus_teacher_bits=total/32768,projection_minus_crossed_bits=float(parts[0]/32768),
                change_selection_bits=float(parts[1]/32768),direction_given_change_bits=float(parts[2]/32768),
                actual_gap_on_unchanged_bits=equal_gap/32768,actual_gap_on_changed_bits=unequal_gap/32768))
        signatures[n]=ref['receipt']
    f=w/(a.set+'.txt');publish(f,'\n'.join(witness)+'\n')
    proof=subprocess.check_output(['lake','env','lean','--run','CheckChangeSelection.lean',str(f)],cwd=ROOT/'lean',text=True).strip()
    write_csv(out/'points.csv',rows)
    publish(out/'identity.json',json.dumps(dict(model=sha(model),inputs=signatures,proof=proof,
        witness_rule='first real cell per observed contingency support pattern in each source and stratification; all cells checked by integer arithmetic',witness=sha(f),closed_all_exactly=True),indent=2)+'\n')


if __name__=='__main__':main()
