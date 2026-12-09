"""Run an isolated 32-picture LBeu window on the frozen physical source frames."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
WINDOWS=ROOT/'docs/experiments/results/r17_binary/windows.json'
RAW=ROOT/'runs/ts_amp_r17'
MODES=('current','r17_prefix','r17_syntax','r17_quant')


PRICE_MODES=('r17_price','r17_price_syntax','r17_price_quant')
PARTITION_MODES=('r17_partition','r17_partition_syntax','r17_partition_quant')


def release_file(mode):
    if mode in PARTITION_MODES:return WINDOWS.parent/'release_partition.json'
    return WINDOWS.parent/('release_price.json' if mode in PRICE_MODES else 'release.json')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_inputs(spec,start):
    panels=[p for p in spec['panels'] if p['start']==start]
    base=ROOT/'scripts/HHI测试cfg/LBeu/cfg'
    for p in panels:
        name=p['sequence']
        configs=[base/'encoder_lowdelay_nx2High.cfg',base/'per-sequence'/f'{name}.cfg']
        source=Path(p['input'])
        frame=416*240*3//2
        if ([digest(path) for path in configs]!=p['configuration_sha256'] or digest(source)!=p['input_sha256']
                or p['frames']!=32 or start+32>p['configured_frames'] or p['last']!=start+31):
            raise ValueError(f'unregistered input or configuration {name}')
        with source.open('rb') as f:
            f.seek(start*frame)
            block=f.read(32*frame)
        if len(block)!=32*frame or hashlib.sha256(block).hexdigest()!=p['interval_sha256']:
            raise ValueError(f'unexpected interval {name}')
    if len(panels)!=spec.get('sequences_per_offset',2):
        raise ValueError('incomplete registered sequence windows')
    return panels


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--start',type=int,choices=(96,352),required=True)
    p.add_argument('--mode',choices=MODES+PRICE_MODES+PARTITION_MODES,default='current')
    p.add_argument('--sequence',choices=('BasketballPass','BQSquare'))
    p.add_argument('--qp',type=int,choices=(22,27,32,37))
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--output',type=Path,default=RAW)
    args=p.parse_args()
    if (args.sequence is None)!=(args.qp is None):
        p.error('a single worker takes both --sequence and --qp')
    run_point(args,json.loads(WINDOWS.read_text()))


def run_point(args,spec):
    panels=checked_inputs(spec,args.start)
    bins=Path(spec['anchor_directory'])
    identities=spec['anchor_programs']
    if args.mode!='current':
        release=json.loads(release_file(args.mode).read_text())
        bins=RAW/release['directory']
        identities=release['binaries']
    if any(digest(bins/k)!=v for k,v in identities.items()):
        raise ValueError('unexpected frozen executables')
    out=args.output.resolve()/args.mode/f's{args.start:04d}'
    qps=spec['qp']
    if args.sequence:
        panels=[p for p in panels if p['sequence']==args.sequence]
        if len(panels)!=1 or args.qp not in qps:
            raise ValueError('unregistered single-point worker')
        qps=[args.qp]
        out=out/f'{args.sequence}_q{args.qp}'
    cmd=[sys.executable,ROOT/'scripts/batch_test.py','--encoder',bins/'EncoderApp','--decoder',bins/'DecoderApp',
         '--input-dir',Path.home()/'videos','--out-dir',out,'--fixed-predictors',args.mode,
         '--no-recon','--decode-md5','--no-xlsm-report','--jobs','1','--frames','32',
         '--run','LBeu:D:'+','.join(r['sequence'] for r in panels),'--qps',','.join(map(str,qps)),
         f'--extra-args=--PrintHexPSNR=1 --SEIDecodedPictureHash=1 --FrameSkip={args.start}']
    if args.dry_run:cmd.append('--dry-run')
    print(json.dumps([str(v) for v in cmd],ensure_ascii=False),flush=True)
    subprocess.run(cmd,cwd=ROOT,check=True)


if __name__=='__main__':
    main()
