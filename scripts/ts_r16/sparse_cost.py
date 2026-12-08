"""Reprice both sparse axial predictions at every eligible nonzero in the eight R8-17 streams."""
import argparse
import csv
import os
from pathlib import Path
import subprocess

from results import ROOT, pictures, sha, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoder', type=Path, required=True)
    parser.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    parser.add_argument('--panel', type=Path, default=ROOT/'docs/experiments/results/r16_spatial/incumbent3')
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True, exist_ok=False)
    with (args.panel/'rd_points.csv').open() as f:
        points = [r for r in csv.DictReader(f) if r['mode'] == 'r8_minimax']
    if len(points) != 8:
        raise ValueError('requires two measured incumbent curves')
    rows = []
    for row in points:
        stem = args.runs/row['result']
        stream, encoder = stem.with_suffix('.bin'), stem.with_suffix('.encode.log')
        if row['status'] != 'measured' or (sha(stream), sha(encoder)) != (row['stream_sha'], row['encode_log_sha']):
            raise ValueError(f'changed or incomplete input {stem}')
        path = args.raw/(stem.name+'.log')
        with path.open('x') as f:
            subprocess.run([args.decoder,'-b',stream,'-dph','1','-o',''], check=True,
                env={**os.environ,'TS_FIXED_PREDICTOR':'r8_minimax','TS_R8_SPARSE_COSTS':'1'},
                stdout=f, stderr=subprocess.STDOUT)
        log = path.read_text()
        frames = int(row['frames'])
        if 'TS_FIXED_PREDICTOR=r8_minimax;' not in log or pictures(log,frames,True) != pictures(encoder.read_text(),frames,False):
            raise ValueError(f'wrong decoder or reconstruction {stream}')
        eligible = changed = lower = higher = delta = 0
        for line in log.splitlines():
            if not line.startswith('@R8SPARSE '):
                continue
            high, low, decoded, cutoff, old, new, base, alt = map(int, line.split()[1:])
            def mapped(p):
                return 1 if p == decoded else decoded + int(decoded < p)
            if not 0 < low < high or decoded < 1 or cutoff not in (2,10) or (old,new) != (mapped(high),mapped(low)):
                raise ValueError(f'inconsistent sparse symbol {line}')
            eligible += 1
            changed += old != new
            lower += alt < base
            higher += alt > base
            delta += alt-base
        rows.append(dict(sequence=row['sequence'],qp=row['qp'],frames=frames,eligible=eligible,
            changed_symbols=changed,cheaper_positions=lower,costlier_positions=higher,delta_q15=delta,
            delta_bits=delta/32768,stream_sha256=sha(stream),decoder_sha256=sha(args.decoder),log_sha256=sha(path)))
    if not sum(r['eligible'] for r in rows):
        raise ValueError('no observed eligible positions')
    write_csv(args.out,rows)


if __name__ == '__main__':
    main()
