"""Locate the initial reconstructed/RD difference and measure the actual first-I bit share."""
import argparse
import csv
import json
from pathlib import Path

from picture_differences import parse
from results import ROOT,QPS,sha,write_csv
from batch_test import _read_framerate_from_cfg


def read(panel):
    with (panel/'rd_points.csv').open() as f:
        return list(csv.DictReader(f))


def decoded(row, runs):
    base=runs/row['result']
    saved=json.loads(base.with_suffix('.done.json').read_text())
    args=saved['command']
    cfgs=[Path(args[i+1]) for i,v in enumerate(args) if v=='-c']
    if ' '.join(sha(c) for c in cfgs)!=row['cfg_sha'] or saved['fingerprint']!=row['resume_fingerprint']:
        raise ValueError('changed original configuration or receipt')
    fps=_read_framerate_from_cfg(cfgs[-1])
    if not fps or sha(base.with_suffix('.bin'))!=row['stream_sha']:
        raise ValueError('unexpected source or frame rate')
    pictures=parse(row,runs,fps)
    if pictures[0].slice_type!='I' or any(p.slice_type!='B' for p in pictures[1:]):
        raise ValueError('requires the registered initial I and subsequent low-delay B pictures')
    return pictures


def shares(frames):
    bits=sum(p.bits for p in frames)
    return dict(frames=len(frames),first_I_bits=frames[0].bits,all_bits=bits,first_I_pct=100*frames[0].bits/bits)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--race',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/pps_r8_race150')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--suffix',action='store_true')
    args=p.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    points=read(args.panel)
    grid={(r['sequence'],int(r['qp']),r['mode']):r for r in points}
    seqs=sorted({r['sequence'] for r in points})
    if len(points)!=32 or len(grid)!=32 or len(seqs)!=2: raise ValueError('requires 32 complete paired points')
    onsets=[]
    for seq in seqs:
        for qp in QPS:
            for parent in ('current','r8_minimax'):
                r=grid[seq,qp,parent]
                b=grid[seq,qp,parent+('_suffix_cf2' if args.suffix else '_cf2')]
                left,right=decoded(r,args.runs),decoded(b,args.runs)
                if (r['input_sha'],r['cfg_sha'],r['frames'])!=(b['input_sha'],b['cfg_sha'],b['frames']):
                    raise ValueError('unmatched intervention')
                both=list(zip(left,right))
                if any((a.poc,a.slice_type,a.tid)!=(b.poc,b.slice_type,b.tid) for a,b in both):
                    raise ValueError('different coding order')
                first_recon=next((a.poc for a,b in both if a.hashes!=b.hashes),None)
                first_rd=next((a.poc for a,b in both if (a.bits,a.psnr)!=(b.bits,b.psnr)),None)
                if r['stream_sha']==b['stream_sha'] and (first_recon is not None or first_rd is not None):
                    raise ValueError('identical stream with different decoded/output metrics')
                onsets.append(dict(sequence=seq,qp=qp,parent=parent,**shares(left),new_first_I_bits=right[0].bits,
                    delta_bits_I=right[0].bits-left[0].bits,delta_bits_after_I=sum(b.bits-a.bits for a,b in both[1:]),
                    first_reconstruction_change=first_recon,first_rd_change=first_rd,
                    equal_stream=int(r['stream_sha']==b['stream_sha']),parent_stream=r['stream_sha'],corrected_stream=b['stream_sha']))
    reference=[]
    for row in read(args.race):
        if row['mode']!='r8_minimax':continue
        if row['sequence']!='RaceHorses' or row['frames']!='150':raise ValueError('wrong full R8-17 reference')
        frames=decoded(row,args.runs)
        for n in (3,9,len(frames)):
            reference.append(dict(sequence=row['sequence'],qp=int(row['qp']),parent=row['mode'],
                                  **shares(frames[:n]),stream=row['stream_sha']))
    if len(reference)!=12: raise ValueError('requires four full-length parent points')
    args.out.mkdir(parents=True)
    write_csv(args.out/'first_difference.csv',onsets)
    write_csv(args.out/'race150_I_share.csv',reference)


if __name__=='__main__':
    main()
