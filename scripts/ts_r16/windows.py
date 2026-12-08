"""Recalculate prefix RD tuples inside the completed full-length streams."""
import argparse
import csv
from pathlib import Path
import struct

from results import PANELS, WHOLE_PANELS, ROOT, QPS, matched, sequence_result, sha, write_csv
from check_bugfix_anchor import FRAME, RD


def undouble(hex_bits):
    return struct.unpack('>d', int(hex_bits,16).to_bytes(8,'big'))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    args = parser.parse_args()
    points = {}
    with (args.results/'rd_points.csv').open() as f:
        rows = list(csv.DictReader(f))
    if not rows or rows[0]['phase'] not in WHOLE_PANELS:
        raise ValueError('requires complete full-length four-QP curves')
    phase = rows[0]['phase']
    seq, frames = WHOLE_PANELS[phase]
    if len(rows)!=4*len(PANELS[phase][2]):
        raise ValueError('missing full-length curves')
    fps = {'RaceHorses':30,'BlowingBubbles':50}[seq]
    lengths = [n for n in (1,3,8,16,32,64,96,150,200,250) if n <= frames]
    if any(r['sequence']!=seq or r['phase']!=phase or r['status']!='measured' or int(r['frames'])!=frames for r in rows):
        raise ValueError('incomplete sequence')

    for row in rows:
        mode, qp = row['mode'], int(row['qp'])
        path = (args.runs/row['result']).with_suffix('.encode.log')
        if sha(path)!=row['encode_log_sha']:
            raise ValueError(f'changed original log {path}')
        samples = []
        for line in path.read_text().splitlines():
            if line.startswith('POC'):
                poc, rd = FRAME.search(line), RD.search(line)
                if not rd or not poc or int(poc[1])!=len(samples):
                    raise ValueError('expected chronological LB pictures and hex PSNR')
                samples.append((int(rd[1]),*[undouble(rd[i]) for i in (2,3,4)]))
        if len(samples)!=frames:
            raise ValueError('truncated input')
        for n in lengths:
            totals = [sum(p[c] for p in samples[:n]) for c in range(4)]
            metrics = ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')
            # Match the reported 4-decimal tuple before calling the project's BD evaluator.
            values = [round(totals[0]*fps/(1000*n),4),*[round(v/n,4) for v in totals[1:]]]
            if n==frames and values != [float(row[k]) for k in metrics]:
                raise ValueError(f'rebuilt endpoint differs from measured curve: {mode} QP{qp}')
            points[mode,qp,n] = dict(mode=mode,qp=qp,frames=n,status='measured',
                input_sha=row['input_sha'],cfg_sha=row['cfg_sha'],**dict(zip(metrics,values)))
    curves = []
    pairs = [('current','r16_median')] if phase!='pps_r8_race150' else [
        ('current','r8_minimax'), ('current','r16_pps_minimax_reject'), ('r8_minimax','r16_pps_minimax_reject')]
    for n in lengths:
        for base,test in pairs:
            paired = [matched(points[base,qp,n],points[test,qp,n]) for qp in QPS]
            result = sequence_result(paired)
            if n==frames and result['status']!='complete':
                raise ValueError(f'invalid full endpoint {n}: {result}')
            if len(pairs)>1:
                result = dict(anchor=base,test=test,**result)
            curves.append(dict(frames=n,scope='logged prefix of the same full stream' if n!=frames else 'full INI endpoint',
                               **result))
    args.out.mkdir(parents=True,exist_ok=False)
    write_csv(args.out/'points.csv',list(points.values()))
    write_csv(args.out/'curves.csv',curves)
    print([(r['frames'],round(r['bd_611_pct'],6) if r['status']=='complete' else r['status']) for r in curves])

if __name__ == '__main__':
    main()
