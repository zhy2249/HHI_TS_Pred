"""Summarize same-state native RD comparisons of the extra predicted-amplitude candidate."""
import argparse
import json
from pathlib import Path

from results import ROOT, pictures, sha, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    rows = []
    fields = ('sites','pred_above_one','outside','early_zero','range_limit','scored','wins','down_wins')
    for seq in ('BasketballPass','BQSquare'):
        for qp in (22,32):
            sub = Path('r16_1_median')/f'LBeu_{seq}'/f'LBeu_{seq}_QP{qp}'
            probe = args.runs/'level_audit'/sub
            release = args.runs/'dev/r16'/sub
            marker = json.loads(probe.with_suffix('.done.json').read_text())
            et = probe.with_suffix('.encode.log').read_text()
            dt = probe.with_suffix('.decode.log').read_text()
            if marker['result']['status'] != 'ok' or marker['fixed_predictor'] != 'r16_median':
                raise ValueError(f'failed or wrong probe {probe}')
            if pictures(et,3,False) != pictures(dt,3,True):
                raise ValueError(f'failed reconstruction {probe}')
            if sha(probe.with_suffix('.bin')) != sha(release.with_suffix('.bin')):
                raise ValueError(f'counterfactual changed emitted bytes {probe}')
            totals = [[0]*len(fields)+[0.] for _ in range(3)]
            parts = []
            for line in et.splitlines():
                if not line.startswith('R16_LEVEL_AUDIT '):
                    continue
                _, component, *values = line.split()
                c = int(component)
                part = [*map(int,values[:-1]),float(values[-1])]
                if not 0 <= c <= 2 or len(part) != len(fields)+1:
                    raise ValueError(f'invalid trial counter {line}')
                totals[c] = [a+b for a,b in zip(totals[c],part)]
                parts.append(c)
            if set(parts) != {0,1,2}:
                raise ValueError(f'missing component summary {probe}')
            for c,total in enumerate(totals):
                m = dict(zip(fields,total[:-1]))
                if m['outside'] != m['early_zero']+m['range_limit']+m['scored'] or m['down_wins']>m['wins'] or m['wins']>m['scored']:
                    raise ValueError('trial count invariant')
                rows.append(dict(sequence=seq,qp=qp,component='YUV'[c],**m,equivalent_local_bits=total[-1],
                    probe_log_sha256=sha(probe.with_suffix('.encode.log')),stream_sha256=sha(probe.with_suffix('.bin')),
                    encoder_sha256=sha(args.runs/'level_audit_binary/EncoderApp')))
    if args.out.exists():
        raise FileExistsError(args.out)
    write_csv(args.out,rows)
    for fld in [*fields,'equivalent_local_bits']:
        print(f'{fld} {sum(r[fld] for r in rows)}')

if __name__ == '__main__':
    main()
