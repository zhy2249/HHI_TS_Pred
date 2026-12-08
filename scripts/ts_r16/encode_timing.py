"""Measure frozen v9/v10 encoders in two predeclared paired three-picture ABBA trials."""
import argparse
import csv
import json
import os
from pathlib import Path
import statistics
import subprocess

from results import ROOT, pictures, seconds, sha, write_csv
from timing import guest_cpu

PROFILE = 'r16_pps_minimax_reject'
CASES = (('BasketballPass',27,('original','exact','exact','original')),
         ('BQSquare',32,('exact','original','original','exact')))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results', type=Path, required=True)
    p.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    p.add_argument('--raw', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args=p.parse_args()
    args.runs=args.runs.resolve()
    if args.out.exists():
        raise FileExistsError(args.out)
    with (args.results/'rd_points.csv').open() as f:
        data={(r['mode'],r['sequence'],int(r['qp'])):r for r in csv.DictReader(f)}
    cpu=min(os.sched_getaffinity(0))
    args.raw.mkdir(parents=True,exist_ok=True)
    trials,rows=[],[]
    for seq,qp,order in CASES:
        time_by_method={'original':[],'exact':[]}
        for i,kind in enumerate(order):
            label=PROFILE if kind=='original' else PROFILE+'_exact'
            ref=data[label,seq,qp]
            root=args.runs/ref['result']
            rec=json.loads(root.with_suffix('.done.json').read_text())
            cmd=list(rec['command'])
            binary=Path(cmd[0])
            if ref['frames']!='3' or sha(binary)!=ref['encoder_sha']:
                raise ValueError('expected audited prefix and frozen public binary')
            stem=args.raw/f'{seq}_Q{qp}_{i+1}_{kind}'
            log=stem.with_suffix('.log')
            stream=stem.with_suffix('.bin')
            cmd[cmd.index('-b')+1]=str(stream.resolve())
            if not log.is_file():
                temp=stem.with_suffix('.partial')
                with temp.open('w') as f:
                    subprocess.run(['taskset','-c',str(cpu),*cmd],cwd=ROOT/'scripts/HHI测试cfg/LBeu',
                        env={**os.environ,'TS_FIXED_PREDICTOR':PROFILE},stdout=f,stderr=subprocess.STDOUT,check=True)
                temp.rename(log)
            text=log.read_text()
            expected=pictures(root.with_suffix('.encode.log').read_text(),3,False)
            if (f'TS_FIXED_PREDICTOR={PROFILE};' not in text or pictures(text,3,False)!=expected
                    or sha(stream)!=ref['stream_sha']):
                raise ValueError(f'encoder result differs {stem}')
            elapsed=seconds(text)
            time_by_method[kind].append(elapsed)
            trials.append(dict(sequence=seq,qp=qp,order=i+1,build=kind,enc_cpu_seconds=elapsed,cpu=cpu,
                encoder_sha256=sha(binary),bitstream_sha256=sha(stream),log_sha256=sha(log)))
        baseline,exact=(statistics.median(time_by_method[m]) for m in ('original','exact'))
        rows.append(dict(sequence=seq,qp=qp,original_seconds=baseline,exact_seconds=exact,ratio_pct=100*exact/baseline))
    args.out.mkdir(parents=True,exist_ok=False)
    write_csv(args.out/'trials.csv',trials)
    write_csv(args.out/'per_point.csv',rows)
    (args.out/'summary.json').write_text(json.dumps(dict(frames_per_trial=3,matched_pictures=3*len(trials),
        cpu=cpu,guest_cpu=guest_cpu(cpu),ratio_pct=100*sum(r['exact_seconds'] for r in rows)/sum(r['original_seconds'] for r in rows),
        statistic='sum of point medians, two native encodes per binary and point'),indent=2)+'\n')

if __name__=='__main__':
    main()
