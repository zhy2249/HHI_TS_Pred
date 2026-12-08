"""Pool copied-context native TU rates and charge one bypass flag per eligible TU."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from fixedq import CU_KINDS, FIELDS
from results import QPS, sha, write_csv


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panels', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for folder in args.panels:
        cells = folder/'components.csv'
        streams = read(folder/'per_stream.csv')
        sums = defaultdict(Counter)
        qps = defaultdict(set)
        for r in read(cells):
            key = r['phase'], r['sequence'], r['source_mode']
            qps[key].add(int(r['qp']))
            amounts = Counter({k:int(r[k]) for k in FIELDS})
            for group in (r['cu_kind'],'all'):
                sums[(*key,group)].update(amounts)
        if any(q != set(QPS) for q in qps.values()):
            raise ValueError('expected all four QPs of each source')
        for key,q in qps.items():
            sel = [r for r in streams if (r['phase'],r['sequence'],r['source_mode']) == key]
            if len(sel)!=len(q) or any(sums[(*key,'all')][k] != sum(int(r[k]) for r in sel) for k in FIELDS):
                raise ValueError('component sums disagree with per-stream records')
            for group in ('all',*CU_KINDS):
                t = sums[(*key,group)]
                # For each TU, cost(Current)-min(cost(Current),cost(M)) equals
                # the positive gain. Costs are in 1/32768 bit, as in the native sink.
                oracle = t['current_frac'] - t['gain_frac']
                if oracle != t['median_frac'] - t['loss_frac']:
                    raise ValueError('inconsistent per-TU oracle accounting')
                n = t['blocks']
                rows.append(dict(phase=key[0],sequence=key[1],source_mode=key[2],cu_kind=group,
                    qps=len(q),tus=n,median_lower_tus=t['median_lower_blocks'],median_higher_tus=t['median_higher_blocks'],
                    median_minus_current_bits=(t['median_frac']-t['current_frac'])/32768,
                    oracle_gain_vs_current_bits=t['gain_frac']/32768,oracle_gain_vs_median_bits=t['loss_frac']/32768,
                    one_bypass_flag_cost_bits=n,
                    flagged_oracle_minus_current_bits=(oracle-t['current_frac'])/32768 + n,
                    flagged_oracle_minus_median_bits=(oracle-t['median_frac'])/32768 + n,
                    component_table_sha256=sha(cells)))
    if args.out.exists():
        raise FileExistsError(args.out)
    write_csv(args.out,rows)


if __name__ == '__main__':
    main()
