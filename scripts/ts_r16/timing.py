"""Interleaved repeated CPU-time measurements of the two complete RaceHorses decodes."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import statistics
import subprocess

from results import ROOT, pictures, seconds, sha, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    args = parser.parse_args()
    with (args.results/'rd_points.csv').open() as f:
        rows = list(csv.DictReader(f))
    points = {(r['mode'],int(r['qp'])):r for r in rows}
    modes = ('current','r16_median')
    qps = (22,27,32,37)
    if set(points) != {(m,q) for m in modes for q in qps} or any(
            r['phase']!='lb150' or r['frames']!='150' or r['status']!='measured' for r in rows):
        raise ValueError('requires the eight validated full RaceHorses points')
    cpu = min(os.sched_getaffinity(0))
    decoder = args.runs/'release_v1/DecoderApp'
    digest = sha(decoder)
    expected, streams = {}, {}
    for k,row in points.items():
        stem = args.runs/row['result']
        streams[k] = stem.with_suffix('.bin')
        if sha(streams[k]) != row['stream_sha'] or row['decoder_sha'] != digest:
            raise ValueError('decoder or bitstream provenance')
        expected[k] = pictures(stem.with_suffix('.encode.log').read_text(),150,False)
    args.out.mkdir(parents=True,exist_ok=False)
    timings, comparisons = [], []
    base, test = modes
    # Two ABBA blocks, opposite starting order. Both streams have four trials per QP.
    for qp in qps:
        for i,mode in enumerate((base,test,test,base,test,base,base,test)):
            output = subprocess.check_output(
                ['taskset','-c',str(cpu),decoder,'-b',streams[mode,qp],'-dph','1','-o',''],
                env={**os.environ,'TS_FIXED_PREDICTOR':mode},text=True)
            if pictures(output,150,True)!=expected[mode,qp] or f'TS_FIXED_PREDICTOR={mode};' not in output:
                raise ValueError(f'decoded pictures or runtime mode {mode} QP{qp}')
            cpu_s = seconds(output)
            elapsed = re.search(r'([0-9.]+) sec\. \[elapsed\]',output)
            timings.append(dict(qp=qp,order=i+1,mode=mode,decoder_cpu_s=cpu_s,
                                decoder_elapsed_s=float(elapsed[1]) if elapsed else '',matched_pocs=150))
    for qp in qps:
        times = {mode:[r['decoder_cpu_s'] for r in timings if r['qp']==qp and r['mode']==mode] for mode in modes}
        b,t = (statistics.median(times[m]) for m in modes)
        ratios = [100 * (tt/bb) for bb,tt in zip(times[base],times[test])]
        comparisons.append(dict(qp=qp,current_median_s=b,median_median_s=t,ratio_pct=100*t/b,
                                paired_min_pct=min(ratios),paired_max_pct=max(ratios)))
    ratio = 100*sum(r['median_median_s'] for r in comparisons)/sum(r['current_median_s'] for r in comparisons)
    write_csv(args.out/'trials.csv',timings)
    write_csv(args.out/'per_qp.csv',comparisons)
    (args.out/'summary.json').write_text(json.dumps(dict(cpu=cpu,result='sum of per-QP medians',ratio_pct=ratio,
        rounds_per_mode_qp=4,matched_pictures=len(timings)*150,decoder_sha256=digest),indent=2)+'\n')
    print(f'{ratio:.4f}%')

if __name__ == '__main__':
    main()
