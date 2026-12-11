#!/usr/bin/env python3
"""Run one registered 32-frame R20 arm, with immutable receipts and native MD5 checks."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_directory,sync_files

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'scripts/HHI测试cfg/LBeu'
WINDOWS = {'BasketballPass': (96, 50), 'BQSquare': (96, 60),
           'RaceHorses': (160, 30), 'BlowingBubbles': (256, 50)}
SOURCE = '0b22a341c7b58a517e5e0b04b990b9e24abf59ad'
RETRAINED = 'codex/ts-predictor-retrained-cabac'


def sha(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else block_hash(src)


def block_hash(src):
    h = hashlib.sha256()
    for part in iter(lambda: src.read(1024 * 1024), b''):
        h.update(part)
    return h.hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=['reference', 'shadow', 'apply'])
    parser.add_argument('sequence', choices=WINDOWS)
    parser.add_argument('--qp', type=int, choices=[27,32], default=27)
    parser.add_argument('--videos', required=True, type=Path, help='class D directory')
    parser.add_argument('--bin', required=True, type=Path, help='directory with both programs')
    parser.add_argument('--out', type=Path, default=ROOT/'runs/ts_r20/windows')
    args = parser.parse_args()
    start, fps = WINDOWS[args.sequence]
    src = (args.videos/f'{args.sequence}_416x240_{fps}.yuv').resolve()
    configs = [SITE/'cfg/encoder_lowdelay_nx2High.cfg', SITE/f'cfg/per-sequence/{args.sequence}.cfg']
    enc, dec = [(args.bin/name).resolve() for name in ('EncoderApp','DecoderApp')]
    case = args.out.resolve()/f'{args.sequence}_s{start}_q{args.qp}'/args.role
    case.mkdir(parents=True, exist_ok=True)
    with (case/'.running').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f'arm already running: {case}')
        run_arm(args, start, src, configs, enc, dec, case)


def run_arm(args, start, src, configs, enc, dec, case, *, width=416, height=240, timeout=2100, frame_count=32):
    if src.stat().st_size < (start+frame_count)*width*height*3//2:
        raise ValueError(f'truncated input {src}')
    identity = {str(path): sha(path) for path in (src, *configs, enc, dec)}
    upstream = {ref: git('rev-parse', ref) for ref in (RETRAINED, 'origin/'+RETRAINED)}
    upstream['tested_anchor'] = SOURCE
    upstream['source_tree'] = git('rev-parse', SOURCE+':source')
    upstream['parent_source_tree'] = git('rev-parse', RETRAINED+':source')
    upstream['remote_tracking_source_tree'] = git('rev-parse', 'origin/'+RETRAINED+':source')
    if any(upstream[key] != upstream['source_tree'] for key in ('parent_source_tree','remote_tracking_source_tree')):
        print(f'New upstream codec source detected. This registered pair uses {SOURCE}.', flush=True)
    if args.role == 'reference':
        official = json.loads((ROOT/'docs/experiments/results/retrained_cabac_anchor_20261211.json').read_text())
        for path in (enc, dec):
            if identity[str(path)] != official['build']['binaries']['reference'][path.name]:
                raise ValueError(f'official reference signature mismatch {path}')
    env = {k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    if args.role != 'reference':
        env.update(TS_R20='0' if args.role=='shadow' else '1', TS_R20_SHADOW='1' if args.role=='shadow' else '0')
    signature = dict(role=args.role, sequence=args.sequence, start=start, frames=frame_count, qp=args.qp,
                     anchor=SOURCE, identity=identity, env={k:v for k,v in env.items() if k.startswith('TS_')})
    ok = case/'ok.json'
    if ok.exists():
        previous = json.loads(ok.read_text())
        if previous['signature'] != signature:
            raise ValueError(f'different execution already occupies {case}')
        for name, expected in previous['outputs'].items():
            if sha(case/previous['attempt']/name) != expected:
                raise ValueError(f'changed output {name}')
        print(f'verified {ok}', flush=True)
        return
    out = Path(tempfile.mkdtemp(prefix='attempt_',dir=case))
    stream = out/'stream.bin'
    encode = [str(enc), '-c', str(configs[0]), '-c', str(configs[1]), '-i', str(src),
              '-q', str(args.qp), '-b', str(stream), '-f',str(frame_count),'--PrintHexPSNR=1','--SEIDecodedPictureHash=1',
              f'--FrameSkip={start}', '-o','']
    decode = [str(dec), '-b', str(stream)]
    record = dict(signature=signature, upstream=upstream, cpu_affinity=sorted(os.sched_getaffinity(0)), attempt=out.name, cwd=str(SITE), encode=encode, decode=decode)
    (out/'plan.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    for cmd, name in ((encode,'encode'),(decode,'decode')):
        with (out/f'{name}.log').open('xb') as f, (out/f'{name}.stderr').open('xb') as err:
            subprocess.run(cmd,cwd=SITE,env=env,stdout=f,stderr=err,timeout=timeout,check=True)
    frames, _ = check_log(out/'encode.log',frame_count,False,args.role!='reference')
    read, _ = check_log(out/'decode.log',frame_count,True,args.role!='reference')
    if frames != read:
        raise ValueError('encoder and decoder disagree')
    if args.role != 'reference':
        expected = f"TS R20 compiled=1 encoder={int(args.role=='apply')} shadow={int(args.role=='shadow')}"
        if expected not in (out/'encode.log').read_text() or 'TS R20 compiled=1 decoder=follow-SPS' not in (out/'decode.log').read_text():
            raise ValueError('mode mismatch')
    record['outputs'] = {name:sha(out/name) for name in ['encode.log','encode.stderr','decode.log','decode.stderr','stream.bin','plan.json']}
    record['pictures'] = len(frames)
    tmp = out/'receipt.json'
    sync_files(out/name for name in record['outputs'])
    publish_text(tmp,json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    os.link(tmp,ok)
    sync_directory(case)
    print(f'validated {ok}',flush=True)


if __name__ == '__main__':
    main()
