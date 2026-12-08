"""Pin interleaved repeated CPU-time measurements to one core for a full native pair."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import statistics
import subprocess

from results import EXTRA_RUNTIME, PANELS, WHOLE_PANELS, ROOT, pictures, seconds, sha, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--current-decoder',type=Path,help='use the independently audited repaired Current executable')
    parser.add_argument('--anchor',default='current')
    parser.add_argument('--test',default='r16_median')
    args = parser.parse_args()
    with (args.results/'rd_points.csv').open() as f:
        rows = list(csv.DictReader(f))
    modes = (args.anchor,args.test)
    if modes[0]==modes[1] or (args.current_decoder and modes[0]!='current'):
        parser.error('select distinct profiles; the reference executable requires a Current anchor')
    points = {(r['mode'],int(r['qp'])):r for r in rows if r['mode'] in modes}
    qps = (22,27,32,37)
    if not rows or rows[0]['phase'] not in WHOLE_PANELS:
        raise ValueError('requires a complete full-length panel')
    phase = rows[0]['phase']
    seq, frames = WHOLE_PANELS[phase]
    if set(points) != {(m,q) for m in modes for q in qps} or any(
            r['phase']!=phase or r['sequence']!=seq or r['frames']!=str(frames) or r['status']!='measured' for r in rows):
        raise ValueError('requires all eight validated points of the same sequence')
    cpu = min(os.sched_getaffinity(0))
    frozen = {m: args.runs/b/'DecoderApp' for m,_,b in PANELS[phase][2] if m in modes}
    decoders = frozen.copy()
    if args.current_decoder:
        snapshot = ROOT/'docs/experiments/results/r16_spatial/baseline.json'
        if sha(args.current_decoder) != json.loads(snapshot.read_text())['baseline_decoder_sha256']:
            raise ValueError('baseline decoder does not match the independent audited TS build')
        decoders['current'] = args.current_decoder
    expected, streams = {}, {}
    for k,row in points.items():
        stem = args.runs/row['result']
        streams[k] = stem.with_suffix('.bin')
        if sha(streams[k]) != row['stream_sha'] or row['decoder_sha'] != sha(frozen[k[0]]):
            raise ValueError('decoder or bitstream provenance')
        expected[k] = pictures(stem.with_suffix('.encode.log').read_text(),frames,False)
    if args.out.exists():
        raise FileExistsError(args.out)
    timings, comparisons = [], []
    base, test = modes
    # Two ABBA blocks, opposite starting order. Both streams have four trials per QP.
    load = os.getloadavg()
    for qp in qps:
        for i,mode in enumerate((base,test,test,base,test,base,base,test)):
            runtime = EXTRA_RUNTIME.get(mode, mode)
            output = subprocess.check_output(
                ['taskset','-c',str(cpu),decoders[mode],'-b',streams[mode,qp],'-dph','1','-o',''],
                env={**os.environ,'TS_FIXED_PREDICTOR':runtime},text=True)
            if pictures(output,frames,True)!=expected[mode,qp] or f'TS_FIXED_PREDICTOR={runtime};' not in output:
                raise ValueError(f'decoded pictures or runtime mode {mode} QP{qp}')
            cpu_s = seconds(output)
            elapsed = re.search(r'([0-9.]+) sec\. \[elapsed\]',output)
            timings.append(dict(qp=qp,order=i+1,mode=mode,decoder_cpu_s=cpu_s,
                                decoder_elapsed_s=float(elapsed[1]) if elapsed else '',matched_pocs=frames))
    for qp in qps:
        times = {mode:[r['decoder_cpu_s'] for r in timings if r['qp']==qp and r['mode']==mode] for mode in modes}
        b,t = (statistics.median(times[m]) for m in modes)
        ratios = [100 * (tt/bb) for bb,tt in zip(times[base],times[test])]
        comparisons.append(dict(qp=qp,anchor_median_s=b,test_median_s=t,ratio_pct=100*t/b,
                                paired_min_pct=min(ratios),paired_max_pct=max(ratios)))
    ratio = 100*sum(r['test_median_s'] for r in comparisons)/sum(r['anchor_median_s'] for r in comparisons)
    args.out.mkdir(parents=True,exist_ok=False)
    write_csv(args.out/'trials.csv',timings)
    write_csv(args.out/'per_qp.csv',comparisons)
    (args.out/'summary.json').write_text(json.dumps(dict(cpu=cpu,anchor=base,test=test,result='sum of per-QP medians',ratio_pct=ratio,
        rounds_per_mode_qp=4,matched_pictures=len(timings)*frames,decoder_sha256={m:sha(p) for m,p in decoders.items()},
        load_average_before=load,load_average_after=os.getloadavg()),indent=2)+'\n')
    print(f'{ratio:.4f}%')

if __name__ == '__main__':
    main()
