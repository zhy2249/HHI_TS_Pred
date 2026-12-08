"""Re-encode measured public profiles with a fresh release and check its default-off build."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess

from results import ROOT, pictures, sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binaries', type=Path, required=True)
    p.add_argument('--master-off', type=Path, required=True)
    p.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    p.add_argument('--results', type=Path, default=ROOT/'docs/experiments/results/r16_spatial')
    p.add_argument('--raw', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True, exist_ok=False)
    with (args.results/'incumbent3/rd_points.csv').open() as f:
        refs = {r['mode']:r for r in csv.DictReader(f) if r['sequence']=='BasketballPass' and r['qp']=='37'}
    checks = []
    profiles = [(args.binaries,m) for m in ('current','r16_median','r8_minimax')]
    profiles.append((args.master_off, 'current'))
    for bins, mode in profiles:
        r = refs[mode]
        stem = args.runs/r['result']
        if r['status']!='measured' or sha(stem.with_suffix('.bin'))!=r['stream_sha']:
            raise ValueError(f'changed reference {stem}')
        expected = pictures(stem.with_suffix('.encode.log').read_text(),3,False)
        master = bins != args.master_off
        env = os.environ.copy()
        env.pop('TS_FIXED_PREDICTOR', None)
        if master:
            env['TS_FIXED_PREDICTOR'] = mode
        prefix = args.raw/(mode if master else 'master_off')
        bitstream = prefix.with_suffix('.bin').resolve()
        encoder = json.loads(stem.with_suffix('.done.json').read_text())['command']
        encoder[0] = str((bins/'EncoderApp').resolve())
        encoder[encoder.index('-b')+1] = str(bitstream)
        decoder = [str((bins/'DecoderApp').resolve()),'-b', str(bitstream),'-dph','1','-o','']
        logs = []
        for decoding, cmd in ((False,encoder),(True,decoder)):
            path = prefix.with_suffix('.decode.log' if decoding else '.encode.log')
            with path.open('x') as log:
                subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
            text = path.read_text()
            if pictures(text,3,decoding)!=expected or (master and f'TS_FIXED_PREDICTOR={mode};' not in text):
                raise ValueError(f'profile or reconstructed pictures differ for {prefix}')
            logs.append(sha(path))
        if sha(bitstream)!=r['stream_sha']:
            raise ValueError(f'coded bytes changed {prefix}')
        checks.append(dict(master=master,mode=mode,sequence=r['sequence'],qp=37,verified_frames=3,
            stream_sha256=sha(bitstream),reference=str(stem),encoder_sha256=sha(bins/'EncoderApp'),
            decoder_sha256=sha(bins/'DecoderApp'),encode_log_sha256=logs[0],decode_log_sha256=logs[1],
            encoder_command=encoder,decoder_command=decoder))
    with args.out.open('x') as f:
        json.dump(checks,f,indent=2,ensure_ascii=False)
        f.write('\n')


if __name__ == '__main__':
    main()
