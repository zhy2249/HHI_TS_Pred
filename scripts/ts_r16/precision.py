"""Check formal table precision and compare it to genuinely unrounded local full-length picture aggregates."""
import argparse
import csv
from decimal import Decimal
from io import StringIO
import json
from pathlib import Path
from statistics import mean

from incumbent import audit,CE
from picture_differences import parse
from pps12_full import METRICS
from results import BD,QPS,ROOT,pictures,sequence_result,sha,write_csv
from batch_test import _read_framerate_from_cfg
from verify_intake import tuples

QUANTUM=Decimal('0.0001')
OFFSET=Decimal('0.000049')
METHODS=('R8-17','R8-11')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def rated(q,a,b):
    return dict(qp=q,status='measured',anchor_record_status='pass',test_record_status='pass',
                **{'anchor_'+k:v for k,v in a.items()},**{'test_'+k:v for k,v in b.items()})


def score(paired):
    r=sequence_result(paired)
    if r['status']!='complete':raise ValueError('invalid precision comparison')
    return {k:r[k] for k in BD}


def published(args):
    source=audit(args.reports)
    rows=list(csv.DictReader(StringIO(source['rd_points.csv'])))
    grid={(r['experiment'],r['sequence'],int(r['qp'])):r for r in rows if r['experiment'] in METHODS}
    if len(grid)!=56:raise ValueError('requires the two complete CE grids')
    cells={f'{s}.Q{q}.ecm.lb' for s in CE for q in QPS}
    workbooks={}
    for method in METHODS:
        filename=grid[method,CE[0],QPS[0]]['workbook']
        book=tuples(args.reports/filename,'Test',cells)
        workbooks[filename]=sha(args.reports/filename)
        for s in CE:
            for q in QPS:
                point,location=book[f'{s}.Q{q}.ecm.lb']
                row=grid[method,s,q]
                if (filename!=row['workbook'] or location!=row['test_cell'] or
                        tuple(point.values[:4])!=tuple(float(row['test_'+k]) for k in METRICS)):
                    raise ValueError('workbook numeric cells differ from the audited tuple')
    formal={r['experiment']:r for r in read(args.rank) if r['experiment'] in METHODS}
    detailed,means=[],[]
    for scenario,move in (('reported',Decimal(0)),('higher_17_lower_11',OFFSET),('lower_17_higher_11',-OFFSET)):
        pair_mean=[]
        for method,comparator,step in ((METHODS[0],METHODS[1],move),(METHODS[1],METHODS[0],-move)):
            by_seq=[]
            for seq in CE:
                points=[]
                for q in QPS:
                    r=grid[method,seq,q]
                    if r['status']!='pass' or r['anchor_status']!='pass':raise ValueError('failed formal point')
                    anchor={k:float(r['anchor_'+k]) for k in METRICS}
                    other=grid[comparator,seq,q]
                    if any(r['anchor_'+k]!=other['anchor_'+k] for k in METRICS):raise ValueError('different anchors')
                    test={'rate_kbps':float(r['test_rate_kbps'])}
                    for k in METRICS[1:]:
                        original=Decimal(r['test_'+k]);adjusted=original+step
                        if original.quantize(QUANTUM)!=original or adjusted.quantize(QUANTUM)!=original:
                            raise ValueError('different four-decimal observation')
                        test[k]=float(adjusted)
                    points.append(rated(q,anchor,test))
                metrics=score(points);by_seq.append(metrics)
                detailed.append(dict(scenario=scenario,method=method,sequence=seq,test_shift_db=str(step),**metrics))
            average={k:mean(r[k] for r in by_seq) for k in BD}
            if scenario=='reported' and any(abs(average[k]-float(formal[method][k]))>1e-11 for k in BD):
                raise ValueError('could not reproduce the official ranking')
            pair_mean.append(average['bd_611_pct'])
            means.append(dict(scenario=scenario,method=method,test_shift_db=str(step),**average))
        for r in means[-2:]:
            r['difference_17_minus_11_pp']=pair_mean[0]-pair_mean[1]
    return detailed,means,workbooks


def native(args):
    curves,detail=[],[]
    for phase in ('lb150','bubbles250','pps_r8_race150','pair_exact_race150'):
        panel=args.results/phase
        rows=read(panel/'rd_points.csv')
        keys={}
        for r in rows:
            seq,m,q,n=r['sequence'],r['mode'],int(r['qp']),int(r['frames'])
            cfg=ROOT/'scripts/HHI测试cfg/LBeu/cfg/per-sequence'/(seq+'.cfg')
            if sha(cfg)!=r['cfg_sha'].split()[-1]:raise ValueError('wrong full sequence configuration')
            fps=_read_framerate_from_cfg(cfg)
            stem=args.runs/r['result']
            enc,dec=stem.with_suffix('.encode.log'),stem.with_suffix('.decode.log')
            if (sha(stem.with_suffix('.bin'))!=r['stream_sha'] or sha(dec)!=r['decode_log_sha'] or
                    pictures(dec.read_text(),n,True)!=pictures(enc.read_text(),n,False)):
                raise ValueError('changed native stream or reconstructed picture')
            pics=parse(r,args.runs,fps)
            values=[sum(p.bits for p in pics)*fps/(1000*n),*[sum(p.psnr[i] for p in pics)/n for i in range(3)]]
            exact=dict(zip(METRICS,values))
            rounded={k:float(r[k]) for k in METRICS}
            if any(round(exact[k],4)!=rounded[k] for k in METRICS):raise ValueError('unrounded endpoint disagrees')
            keys[m,q]=exact
            detail.append(dict(panel=phase,sequence=seq,mode=m,qp=q,frames=n,stream=r['stream_sha'],
                               **{'raw_'+k:v for k,v in exact.items()},**{'reported_'+k:v for k,v in rounded.items()}))
        for c in read(panel/'sequence_bdrate.csv'):
            a,b=c['anchor'],c['test']
            raw=score([rated(q,keys[a,q],keys[b,q]) for q in QPS])
            curves.append(dict(panel=phase,sequence=c['sequence'],anchor=a,test=b,
                **{'raw_'+k:v for k,v in raw.items()},**{'reported_'+k:float(c[k]) for k in BD},
                **{'raw_minus_reported_'+k:raw[k]-float(c[k]) for k in BD}))
    return detail,curves


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reports',type=Path,default=ROOT/'runs/ts_amp/re1_received_1824')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--results',type=Path,default=ROOT/'docs/experiments/results/r16_spatial')
    p.add_argument('--rank',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/re1_received_ce/complete_ce_60.csv')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    formal,means,workbooks=published(args)
    real,curves=native(args)
    args.out.mkdir(parents=True)
    for name,rows in (('formal_perturbed_sequences',formal),('formal_perturbed_means',means),
                      ('native_points',real),('native_curves',curves)):
        write_csv(args.out/(name+'.csv'),rows)
    info=dict(workbooks=workbooks,ranking_sha256=sha(args.rank),
              formal_scope='constructed PSNR perturbations with identical rounded input observations; original rate and Current fixed',
              local_scope='actual unfitted per-POC bit counts and binary64 PSNR of completed four-QP native runs',
              quantum_db=str(QUANTUM),offset_db=str(OFFSET),paired_formal_working_points=56)
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    main()
