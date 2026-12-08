"""Price two fixed-QP operating policies using validated, separately encoded streams."""
import argparse
import csv
from pathlib import Path

from results import BD, PANELS, QPS, ROOT, matched, sequence_result, sha, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panels', nargs='+', choices=('prefix3', 'transfer3', 'lb150', 'bubbles250'))
    parser.add_argument('--results', type=Path, default=ROOT / 'docs/experiments/results/r16_spatial')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    curves = []
    for panel in args.panels:
        source = args.results / panel / 'rd_points.csv'
        frames, sequences, _ = PANELS[panel]
        points = {}
        for row in csv.DictReader(source.open()):
            if row['mode'] not in ('current', 'r16_median'):
                continue
            qp = int(row['qp'])
            key = row['sequence'], row['mode'], qp
            if (key in points or row['phase'] != panel or row['status'] != 'measured'
                    or int(row['frames']) != frames or int(row['md5_pocs']) != frames):
                raise ValueError(f'unverified or duplicate point {key}')
            points[key] = dict(row, qp=qp, **{k: float(row[k]) for k in
                ('rate_kbps', 'psnr_y_db', 'psnr_u_db', 'psnr_v_db')})
        for sequence in sequences:
            for policy, enabled in (('low', (22, 27)), ('high', (32, 37)), ('all', QPS)):
                pairs = []
                for qp in QPS:
                    anchor = points[sequence, 'current', qp]
                    test = points[sequence, 'r16_median' if qp in enabled else 'current', qp]
                    pairs.append((anchor, test))
                result = sequence_result([matched(a, t) for a, t in pairs])
                if result['status'] != 'complete':
                    raise ValueError(f'invalid four-point curve {sequence} {policy}: {result}')
                curves.append(dict(panel=panel, sequence=sequence, frames=frames, policy=policy,
                    median_qps=' '.join(map(str, enabled)), **{k: result[k] for k in BD},
                    test_streams_sha256=' '.join(t['stream_sha'] for a, t in pairs),
                    anchor_streams_sha256=' '.join(a['stream_sha'] for a, t in pairs),
                    rd_points_sha256=sha(source)))
                if policy == 'all':
                    with (source.parent/'sequence_bdrate.csv').open() as f:
                        native, = (r for r in csv.DictReader(f) if r['sequence'] == sequence
                                   and r['anchor'] == 'current' and r['test'] == 'r16_median')
                    if any(result[k] != float(native[k]) for k in BD):
                        raise ValueError(f'full-policy reproduction mismatch {sequence}')
    if args.out.exists():
        raise FileExistsError(args.out)
    write_csv(args.out, curves)


if __name__ == '__main__':
    main()
