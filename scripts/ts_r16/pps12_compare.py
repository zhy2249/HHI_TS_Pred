"""Directly compare the median gate with the measured R8 parents on common sources."""
import argparse
import csv
from pathlib import Path
import statistics

from results import BD, QPS, ROOT, matched, qp_result, sequence_result, sha, write_csv

GATE='r16_median_pps32'


def load(results, name):
    with (results/name/'rd_points.csv').open() as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        row['qp']=int(row['qp'])
        for k in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','enc_cpu_s','dec_cpu_s'):
            row[k]=float(row[k])
    return {(r['mode'],r['sequence'],r['qp']):r for r in rows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('length',choices=('short','full'))
    p.add_argument('--results',type=Path,default=ROOT/'docs/experiments/results/r16_spatial')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    short=args.length=='short'
    controls=load(args.results,'independent_sparse9' if short else 'pps_r8_race150')
    choices=load(args.results,'independent_pps9' if short else 'lb150')
    sequences=('RaceHorsesC','Johnny') if short else ('RaceHorses',)
    parents=('r8_minimax',) if short else ('r8_minimax','r16_pps_minimax_reject')
    with (args.results/'pps_equivalence.csv').open() as f:
        proof={(r['panel'],r['sequence'],int(r['qp'])):r for r in csv.DictReader(f)}
    selection,curves,byqp=[],[],[]
    for seq in sequences:
        target={}
        for q in QPS:
            profile=GATE if short else 'current' if q<32 else 'r16_median'
            row=choices[profile,seq,q]
            check=proof['independent_pps9' if short else 'lb150',seq,q]
            pps_parent='r16_median' if q>=32 else 'current'
            if (row['status']!='measured' or row['md5_pocs']!=row['frames'] or
                    check['decoded_as']!=(pps_parent if short else GATE) or check['matched_pictures']!=row['frames'] or
                    check['stream_sha256']!=row['stream_sha'] or sha((args.runs/row['result']).with_suffix('.bin'))!=row['stream_sha']):
                raise ValueError('unverified chosen parent or gate')
            target[q]=row
            selection.append(dict(sequence=seq,qp=q,frames=row['frames'],encoded_mode=profile,decoded_as=check['decoded_as'],
                stream_sha256=row['stream_sha'],provenance='fresh gate' if short else 'selected complete parent stream'))
        for parent in parents:
            base=[controls[parent,seq,q] for q in QPS]
            test=[target[q] for q in QPS]
            rows=[matched(a,t) for a,t in zip(base,test)]
            stats=sequence_result(rows)
            if stats['status']!='complete':
                raise ValueError('incomplete direct pairing')
            head=dict(sequence=seq,anchor=parent,test=GATE)
            curves.append(dict(**head,**stats,
                encoder_cpu_ratio_pct=100*sum(float(t['enc_cpu_s']) for t in test)/sum(float(a['enc_cpu_s']) for a in base),
                decoder_cpu_ratio_pct=100*sum(float(t['dec_cpu_s']) for t in test)/sum(float(a['dec_cpu_s']) for a in base),
                time_source='paired gate measurements' if short else 'sum of selected parent CPU seconds'))
            byqp.extend(dict(**head,**qp_result(rows,q)) for q in QPS)
    args.out.mkdir(parents=True)
    write_csv(args.out/'selected.csv',selection)
    write_csv(args.out/'sequences.csv',curves)
    write_csv(args.out/'qp.csv',byqp)
    write_csv(args.out/'groups.csv',[dict(anchor=parent,test=GATE,sequences=len(sequences),
        **{k:statistics.mean(r[k] for r in curves if r['anchor']==parent) for k in BD}) for parent in parents])


if __name__=='__main__':
    main()
