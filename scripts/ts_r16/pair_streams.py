"""Verify identical coded bytes, per-picture RD and both cross-decoder directions."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess

from results import QPS, ROOT, pictures, sha
from check_bugfix_anchor import RD

PROFILE = 'r16_pps_minimax_reject'


def picture_rd(path):
    rows = []
    for line in path.read_text().splitlines():
        if line.startswith('POC'):
            match = RD.search(line)
            if match is None:
                raise ValueError(f'missing bits or hex PSNR in {path}')
            rows.append(match.groups())
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    args = parser.parse_args()
    args.runs = args.runs.resolve()
    with (args.results/'rd_points.csv').open() as file:
        rows = list(csv.DictReader(file))
    pairs = {}
    for row in rows:
        if row['mode'] in (PROFILE, PROFILE+'_exact'):
            if row['status'] != 'measured':
                raise ValueError('incomplete pair')
            pairs.setdefault((row['sequence'], int(row['qp'])), {})[row['mode']] = row
    if not pairs or set(q for _,q in pairs) != set(QPS) or args.out.exists():
        raise ValueError('requires complete four-QP data and a new report')
    args.raw.mkdir(parents=True, exist_ok=True)
    summary = []
    for (sequence, qp), profiles in sorted(pairs.items()):
        a,b = profiles[PROFILE],profiles[PROFILE+'_exact']
        stems = [args.runs/row['result'] for row in (a,b)]
        keys = ('frames','input_sha','cfg_sha','stream_bytes','stream_sha','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')
        if any(a[k] != b[k] for k in keys) or any(sha(s.with_suffix('.bin')) != a['stream_sha'] for s in stems):
            raise ValueError(f'bitstream/summary mismatch {sequence} QP{qp}')
        n = int(a['frames'])
        logs = [s.with_suffix('.encode.log') for s in stems]
        rd = picture_rd(logs[0])
        expected = pictures(logs[0].read_text(), n, False)
        if len(rd) != n or rd != picture_rd(logs[1]) or pictures(logs[1].read_text(),n,False) != expected:
            raise ValueError('picture bits, hex PSNR or encoder reconstruction differ')
        checks = []
        for index,(version,row) in enumerate((('release_v9',a),('release_pair_v10',b))):
            decoder = args.runs/version/'DecoderApp'
            stream = stems[1-index].with_suffix('.bin')
            if sha(decoder) != row['decoder_sha']:
                raise ValueError('incorrect frozen decoder')
            path = args.raw/f'{sequence}_Q{qp}_{version}.log'
            if not path.is_file():
                temp = path.with_suffix('.partial')
                with temp.open('w') as file:
                    subprocess.run([decoder,'-b',stream,'-dph','1','-o',''],cwd=ROOT,
                                   env={**os.environ,'TS_FIXED_PREDICTOR':PROFILE},
                                   stdout=file,stderr=subprocess.STDOUT,check=True)
                temp.rename(path)
            text = path.read_text()
            if pictures(text,n,True) != expected or f'TS_FIXED_PREDICTOR={PROFILE};' not in text:
                raise ValueError('cross-decoder reconstruction or mode')
            checks.append(dict(decoder_sha256=sha(decoder), stream=str(stream), log_sha256=sha(path)))
        summary.append(dict(sequence=sequence,qp=qp,frames=n,stream_sha256=a['stream_sha'],
            bits_hexpsnr_sha256=hashlib.sha256(json.dumps(rd).encode()).hexdigest(), cross_decodes=checks))
    with args.out.open('x') as file:
        json.dump(dict(points=len(summary), matched_encoder_pictures=sum(r['frames'] for r in summary),
            cross_decoded_pictures=2*sum(r['frames'] for r in summary), pairs=summary),file,indent=2)
        file.write('\n')


if __name__ == '__main__':
    main()
