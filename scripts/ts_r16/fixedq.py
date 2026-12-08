"""Reprice decoded TS blocks from their real entry contexts and check native reconstruction."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess

from results import ROOT, pictures, sha, write_csv


POLICIES = ('current', 'r16_median', 'r16_axial', 'r16_rank2')
SOURCES = (*POLICIES, 'r16_median_inter', 'r16_median_intra', 'r16_median_ibc', 'r16_median_nonibc', 'r16_median_pps32')
CU_KINDS = ('inter', 'intra', 'ibc', 'palette')
FIELDS = ('blocks', 'positions', 'nonzero', 'current_frac', 'median_frac', 'axial_frac',
          'rank2_frac', 'median_lower_blocks', 'median_higher_blocks', 'gain_frac', 'loss_frac')


def parse_replay(log, mode):
    cells = {}
    footer = None
    for line in log.splitlines():
        if line.startswith('@R16FIXEDQ '):
            comp, kind, *values = map(int, line.split()[1:])
            if (comp, kind) in cells or len(values) != len(FIELDS) or min(values) < 0:
                raise ValueError(f'invalid replay cell {line}')
            cell = dict(zip(FIELDS, values))
            if (cell['loss_frac'] - cell['gain_frac'] != cell['median_frac'] - cell['current_frac']
                    or cell['median_lower_blocks'] + cell['median_higher_blocks'] > cell['blocks']):
                raise ValueError(f'inconsistent fixed-q cost {line}')
            cells[comp, kind] = cell
        if line.startswith('@R16FIXEDQ_END '):
            if footer is not None:
                raise ValueError('duplicate replay footer')
            _, native, visited, bdpcm, checked = line.split()
            footer = (native, int(visited), int(bdpcm), int(checked))
    if set(cells) != {(c, i) for c in range(3) for i in range(len(CU_KINDS))} or footer is None:
        raise ValueError('incomplete replay')
    native, visited, bdpcm, checked = footer
    if native != mode or visited != bdpcm + checked or sum(c['blocks'] for c in cells.values()) != checked:
        raise ValueError('incomplete native comparison')
    return cells, visited, bdpcm


def actual_pps(text, qp, active_tus):
    observations = [tuple(map(int, line.split()[1:])) for line in text.splitlines()
                    if line.startswith('@R16PPS ')]
    expected = [(qp, active_tus)] if active_tus else []
    if observations != expected:
        raise ValueError(f'actual PPS initial QPs differ from the frozen LBeu working point: {observations}')
    return dict(observed_pps_initial_qp=qp if observations else '', checked_pps_tus=active_tus)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--decoder', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--runs', type=Path, default=ROOT / 'runs/ts_amp')
    parser.add_argument('--source-modes', nargs='+', choices=SOURCES, default=POLICIES)
    args = parser.parse_args()
    with (args.results / 'rd_points.csv').open() as f:
        points = [p for p in csv.DictReader(f) if p['mode'] in args.source_modes]
    args.raw.mkdir(parents=True, exist_ok=False)
    summary, detail = [], []
    for p in points:
        mode, sequence, qp, frames = p['mode'], p['sequence'], int(p['qp']), int(p['frames'])
        stem = args.runs / p['result']
        bitstream, encoded = stem.with_suffix('.bin'), stem.with_suffix('.encode.log')
        if p['status'] != 'measured' or sha(bitstream) != p['stream_sha'] or sha(encoded) != p['encode_log_sha']:
            raise ValueError(f'input does not match registered measurement {stem}')
        log = args.raw / f'{sequence}_QP{qp}_{mode}.log'
        command = [args.decoder.resolve(), '-b', bitstream.resolve(), '-dph', '1', '-o', '']
        with log.open('x') as f:
            subprocess.run(command, stdout=f, stderr=subprocess.STDOUT, check=True,
                           env={**os.environ, 'TS_FIXED_PREDICTOR': mode, 'TS_R16_FIXEDQ': '1'})
        output = log.read_text()
        if (pictures(output, frames, True) != pictures(encoded.read_text(), frames, False)
                or f'TS_FIXED_PREDICTOR={mode};' not in output):
            raise ValueError('replayed decoder changed pictures or mode')
        cells, visited, bdpcm = parse_replay(output, mode)
        keys = dict(phase=p['phase'], sequence=sequence, qp=qp, frames=frames, source_mode=mode)
        pps = {}
        if mode == 'r16_median_pps32':
            pps = actual_pps(output, qp, visited-bdpcm)
        for (c, kind), cell in cells.items():
            detail.append(dict(**keys, component=('Y','U','V')[c], cu_kind=CU_KINDS[kind], **cell))
        total = {k:sum(c[k] for c in cells.values()) for k in FIELDS}
        sums = {m + '_minus_current_bits':(total[m+'_frac'] - total['current_frac'])/32768
                for m in ('median','axial','rank2')}
        summary.append(dict(**keys, visited_ts=visited, skipped_bdpcm=bdpcm, **total, **sums, **pps,
                            stream_sha256=p['stream_sha'], observer_log_sha256=sha(log)))
    if not summary:
        raise ValueError('no registered streams for the observer')
    args.out.mkdir(parents=True, exist_ok=False)
    write_csv(args.out/'per_stream.csv', summary)
    write_csv(args.out/'components.csv', detail)
    identity = dict(observer_decoder_sha256=sha(args.decoder), fractional_bit_scale=32768,
                    stream_count=len(summary), checked_pictures=sum(s['frames'] for s in summary),
                    checked_native_blocks=sum(s['blocks'] for s in summary), raw_logs=str(args.raw),
                    unit='copied CABAC contexts at each native TU entry, selected coefficients held fixed')
    (args.out/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    print(identity)


if __name__ == '__main__':
    main()
