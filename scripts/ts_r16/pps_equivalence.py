"""Check the native PPS gate against the original, independently encoded QP streams."""
import argparse
import csv
import os
from pathlib import Path
import subprocess

from results import QPS, ROOT, pictures, sha, write_csv


def points(folder):
    with (folder / 'rd_points.csv').open() as source:
        return {(r['sequence'], r['mode'], int(r['qp'])): r for r in csv.DictReader(source)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT/'docs/experiments/results/r16_spatial')
    parser.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    gate = 'r16_median_pps32'
    checks = []
    for panel, reference_panel in (('dev_pps3', 'prefix3'), ('independent_pps9', 'independent_pps9'),
                                   ('lb150', 'lb150'), ('bubbles250', 'bubbles250')):
        trial = points(args.results / panel)
        ref = points(args.results / reference_panel)
        for sequence in sorted({k[0] for k in trial}):
            for qp in QPS:
                selected = 'r16_median' if qp >= 32 else 'current'
                if panel in ('lb150', 'bubbles250'):
                    source = ref[sequence, selected, qp]
                    receiver, version = gate, 'release_v7'
                else:
                    source = trial[sequence, gate, qp]
                    receiver, version = selected, 'release_v1'
                frames = int(source['frames'])
                stem = args.runs / source['result']
                log = stem.with_suffix('.encode.log')
                stream = stem.with_suffix('.bin')
                if (source['status'] != 'measured' or int(source['md5_pocs']) != frames
                        or sha(stream) != source['stream_sha'] or sha(log) != source['encode_log_sha']):
                    raise ValueError(f'unverified stream {stem}')
                reference = ref.get((sequence, selected, qp))
                same_bytes = ''
                if panel in ('dev_pps3', 'independent_pps9') and reference is not None:
                    reference_file = (args.runs / reference['result']).with_suffix('.bin')
                    same_bytes = sha(reference_file) == reference['stream_sha'] == sha(stream)
                    if not same_bytes:
                        raise ValueError(f'PPS gate changed bytes at fixed QP: {stream}')
                decoder = args.runs / version / 'DecoderApp'
                command = [decoder, '-b', stream, '-dph', '1', '-o', '']
                text = subprocess.check_output(command, env={**os.environ, 'TS_FIXED_PREDICTOR': receiver}, text=True)
                if (f'TS_FIXED_PREDICTOR={receiver};' not in text
                        or pictures(text, frames, True) != pictures(log.read_text(), frames, False)):
                    raise ValueError(f'PPS gate reconstruction or selected profile {stem}')
                checks.append(dict(panel=panel, sequence=sequence, qp=qp, frames=frames,
                    source_mode=source['mode'], decoded_as=receiver, identical_reencode=same_bytes,
                    matched_pictures=frames, stream_sha256=sha(stream), decoder_sha256=sha(decoder)))
    write_csv(args.out, checks)


if __name__ == '__main__':
    main()
