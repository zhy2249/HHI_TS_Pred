"""Fixed-q bin-count screen. Recompute pass cutoffs for each rule on archived R13 quantized TUs."""
import argparse
import csv
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

RULES = ('current', 'median', 'axial')

def rice_bits(value, rice, drange, cutoff):
    quotient = value >> rice
    if quotient < cutoff:
        return quotient + 1 + rice
    prefix = (quotient - cutoff + 1).bit_length() - 1
    return 32 if prefix >= 32 - cutoff - drange else cutoff + 2 * prefix + rice + 1

def symbols(tu, rank2):
    q, w = list(map(abs, tu['q'])), tu['w']
    for k in tu['scan']:
        x, y = k % w, k // w
        left, up = q[k-1] if x else 0, q[k-w] if y else 0
        hi = max(left, up)
        d = q[k-w-1] if x and y else 0
        median = min(hi, max(min(left, up), d))
        axial = max(median, min(left, q[k-2]) if x >= 2 else 0, min(up, q[k-2*w]) if y >= 2 else 0)
        a = q[k]
        mapped = [0 if not a else 1 if a == p else a + (a < p) for p in (hi, median, axial)]
        if rank2:
            second = 2 if a == hi else a + int(1 < a < hi)
            mapped.append(second if median <= 1 and hi > 2 else mapped[1])
        yield a, mapped

def count(tu, all_symbols, policy, evidence=None):
    # Width and height >= 4 throughout this screen, native group size is 16.
    budget = len(all_symbols)*7//4
    bins = 0
    zeros = nz = pure_bypass = changed = 0
    for start in range(0, len(all_symbols), 16):
        group = all_symbols[start:start+16]
        if not any(a for a, _ in group):
            continue
        last1 = last2 = -1
        seen = False
        last_nonzero = 0
        for j, (a, maps) in enumerate(group):
            if budget < 4:
                break
            m = maps[policy]
            if evidence is not None and a:
                k, w = tu['scan'][start+j], tu['w']
                left = abs(tu['q'][k-1]) if k % w else 0
                above = abs(tu['q'][k-w]) if k >= w else 0
                if not (left or above):
                    evidence['isolated_regular_nonzero'] += 1
                    evidence['isolated_ones'] += int(a == 1)
                    if last_nonzero > 1:
                        evidence['isolated_with_previous_above_one'] += 1
                        evidence['isolated_matches_previous_above_one'] += int(a == last_nonzero)
                last_nonzero = a
            used = int(seen or j != len(group)-1) + (2 + int(m > 1) if a else 0)
            budget -= used
            bins += used
            changed += int(m != maps[0])
            seen |= bool(a)
            last1 = j
        for j, (_, maps) in enumerate(group):
            if budget < 4:
                break
            used = min(maps[policy]//2, 4)
            budget -= used
            bins += used
            last2 = j
        for j, (a, maps) in enumerate(group):
            cutoff = 10 if j <= last2 else 2 if j <= last1 else 0
            m = maps[policy] if cutoff else a
            if m >= cutoff:
                rem = (m-cutoff)//2 if cutoff else a
                bins += rice_bits(rem, tu['rice'], tu['range'], tu['rice_cutoff']) + int(not cutoff and a > 0)
            if not cutoff:
                pure_bypass += 1
            if a:
                nz += 1
            else:
                zeros += 1
    # Group significance flags are identical for all fixed-q mappings. Their rates
    # and CABAC probabilities/updates are excluded from this unit-bin proxy.
    return bins, changed, pure_bypass, nz, zeros

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('corpus', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rank2', action='store_true', help='add the second-round protected rank-two candidate')
    parser.add_argument('--evidence', type=Path, help='additional descriptive counts under the Current fixed-q mapping')
    args = parser.parse_args()
    evidence_rows = []
    rules = (*RULES, 'rank2') if args.rank2 else RULES
    with args.output.open('x', newline='') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['split','sequence','qp','rule','tus','excluded_small','raw_bins','changed_regular',
                         'pure_bypass','nonzero_in_sig_cg','zero_in_sig_cg','delta_bins','source_sha256'])
        for split, names in [('design', ['BQMall', 'FourPeople']), ('holdout', ['PartyScene','Johnny'])]:
            for name in names:
                for qp in (22, 32):
                    path = args.corpus / f'{name}_QP{qp}__R13-1' / 'corpus.jsonl.gz'
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    totals = [[0]*5 for _ in rules]
                    evidence = Counter()
                    n = excluded = 0
                    footer = None
                    with gzip.open(path, 'rt') as records:
                        for line in records:
                            tu = json.loads(line)
                            if tu['kind'] == 'footer':
                                footer = tu
                            if tu['kind'] != 'tu':
                                continue
                            if not tu['native_verified']:
                                raise ValueError(f'Unverified TU in {path}')
                            if min(tu['w'], tu['h']) < 4:
                                excluded += 1
                                continue
                            evidence[('Y','U','V')[tu['component']]] += 1
                            mapped = list(symbols(tu, args.rank2))
                            for i in range(len(rules)):
                                totals[i] = [a+b for a,b in zip(totals[i],count(tu,mapped,i,evidence if args.evidence and i==0 else None))]
                            n += 1
                    if not footer or not footer['complete'] or n + excluded != footer['verified_tu']:
                        raise ValueError(f'Incomplete corpus in {path}')
                    evidence_rows.append(dict(split=split,sequence=name,qp=qp,excluded_small=excluded,
                        regular_isolated_nonzero=evidence['isolated_regular_nonzero'],isolated_ones=evidence['isolated_ones'],
                        isolated_with_previous_above_one=evidence['isolated_with_previous_above_one'],
                        isolated_matches_previous_above_one=evidence['isolated_matches_previous_above_one'],
                        current_pure_bypass=totals[0][2],**{c+'_tu':evidence[c] for c in ('Y','U','V')}))
                    for rule,row in zip(rules,totals):
                        writer.writerow([split,name,qp,rule,n,excluded,*row,row[0]-totals[0][0],digest])
    if args.evidence:
        with args.evidence.open('x',newline='') as f:
            writer = csv.DictWriter(f,evidence_rows[0].keys(),lineterminator='\n')
            writer.writeheader()
            writer.writerows(evidence_rows)

if __name__ == '__main__':
    main()
