"""Rebuild the registered tables in a new directory and verify the published workbooks."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from results import WHOLE_PANELS, PANELS, ROOT, sha
from workbooks import METRICS, TEMPLATE_SHA, key, verify


def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT/'docs/experiments/results/r16_spatial')
    parser.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    parser.add_argument('--template', type=Path, default=ROOT.parent/'HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201/JVET-hhi_anchor_bugfix_20261201.xlsm')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() or sha(args.template) != TEMPLATE_SHA:
        raise ValueError('use a new output and the registered reference template')
    unique, files, books = {}, {}, {}
    source = ROOT/'scripts/ts_r16'

    def compare(original, rebuilt):
        if sha(original) != sha(rebuilt):
            raise ValueError(f'published table differs from recomputation: {original}')
        files[str(original.relative_to(args.results))] = sha(original)

    def run(name, *arguments):
        subprocess.run([sys.executable, source/name, *arguments], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for phase in PANELS:
            panel = args.results/phase
            copy = temp/phase
            run('results.py', phase, '--runs', args.runs, '--binaries', args.runs, '--out', copy)
            for path in copy.iterdir():
                compare(panel/path.name, path)
            points = read_csv(copy/'rd_points.csv')
            for row in points:
                if row['status'] != 'measured' or row['frames'] != row['md5_pocs']:
                    raise ValueError(f'unverified point {row["result"]}')
                identity = {k: v for k, v in row.items() if k != 'phase'}
                if unique.setdefault(row['result'], identity) != identity:
                    raise ValueError(f'conflicting reuse of raw measurement {row["result"]}')
            if phase in WHOLE_PANELS:
                run('windows.py', '--results', copy, '--runs', args.runs, '--out', copy/'windows')
                for path in (copy/'windows').iterdir():
                    compare(panel/'windows'/path.name, path)
                sequence, _ = WHOLE_PANELS[phase]
                for mode,_,_ in PANELS[phase][2]:
                    expected = {}
                    for row in points:
                        if row['mode'] == mode:
                            marker = (args.runs/row['result']).with_suffix('.done.json')
                            timestamp = json.loads(marker.read_text())['result']['time']
                            expected[key(row)] = (*[float(row[c]) for c in METRICS], 'pass', timestamp)
                    book = args.runs/'formal_workbooks'/phase/f'{mode}_{sequence}_D_LB.xlsm'
                    verify(book, args.template, expected)
                    books[str(book.relative_to(args.runs))] = sha(book)
        for script, name, extra in (
                ('formal_summary.py', 'formal_summary.csv', []),
                ('operating_points.py', 'working_point_halves.csv', ['prefix3','transfer3','lb150','bubbles250'])):
            run(script, *extra, '--results', temp, '--out', temp/name)
            compare(args.results/name, temp/name)
        recovered = 'restarted_prefixes.csv'
        run('recovery_check.py', '--interrupted', args.runs/'interrupted_before_1657',
            '--runs', args.runs, '--out', temp/recovered)
        compare(args.results/recovered, temp/recovered)
        second = 'restarted_prefixes_1921.csv'
        run('recovery_check.py','--interrupted',args.runs/'interrupted_before_1921',
            '--runs',args.runs,'--out',temp/second)
        compare(args.results/second,temp/second)

    frames = Counter(int(r['frames']) for r in unique.values())
    report = dict(distinct_measurements=len(unique), measurements_by_frames=dict(sorted(frames.items())),
                  matched_original_pictures=sum(n*f for f,n in frames.items()),
                  paired_encoder_cpu_hours=sum(float(r['enc_cpu_s']) for r in unique.values())/3600,
                  matched_tables=files, checked_template_sha256=TEMPLATE_SHA, checked_workbooks=books)
    with args.out.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main()
