"""Combine only the two measured independent full-length sequence curves."""
import argparse
import csv
from pathlib import Path
import statistics

from results import BD, FULL_SEQUENCES, ROOT, write_csv


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,default=ROOT/'docs/experiments/results/r16_spatial')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    seqs, times = [], {'current':[0.,0.], 'r16_median':[0.,0.]}
    for phase,(seq,frames) in FULL_SEQUENCES.items():
        folder = args.results/phase
        rows = read(folder/'sequence_bdrate.csv')
        archive = read(folder/'archive_check.csv')
        if (len(rows)!=1 or rows[0]['sequence']!=seq or rows[0]['status']!='complete'
                or len(archive)!=4 or any(r['status']!='exact' for r in archive)):
            raise ValueError(f'missing full curve or independent repaired-archive cross-check in {phase}')
        r = rows[0]
        points = read(folder/'rd_points.csv')
        if len(points)!=8 or any(p['status']!='measured' or int(p['md5_pocs'])!=frames for p in points):
            raise ValueError(f'frame verification {phase}')
        for p in points:
            times[p['mode']][0] += float(p['enc_cpu_s'])
            times[p['mode']][1] += float(p['dec_cpu_s'])
        seqs.append(dict(sequence=seq,frames=frames,**{k:float(r[k]) for k in BD},
                         enc_cpu_ratio_pct=float(r['enc_cpu_s_ratio_pct']),
                         dec_cpu_ratio_pct=float(r['dec_cpu_s_ratio_pct'])))
    mean = dict(sequence='two independent full D sequences',frames='',
                **{k:statistics.mean(row[k] for row in seqs) for k in BD},
                enc_cpu_ratio_pct=100*times['r16_median'][0]/times['current'][0],
                dec_cpu_ratio_pct=100*times['r16_median'][1]/times['current'][1])
    if args.out.exists():
        raise FileExistsError(args.out)
    write_csv(args.out,[*seqs,mean])
    print(mean)

if __name__ == '__main__':
    main()
