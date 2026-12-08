"""Compare the incumbent Lean decision with actual decoded minimax scores and ranks."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, pictures, sha


def native_rice(directory):
    binary = directory/'rice'
    src = """#include "CommonLib/TsFixedPrediction.h"
#include <iostream>
int main() {
  unsigned v, k, range;
  while (std::cin >> v >> k >> range)
    std::cout << "rice " << v << ' ' << k << ' ' << range << ' '
              << TsFixedPrediction::riceLength(v,k,range) << '\\n';
}
"""
    subprocess.run(['g++','-std=c++17','-O2','-I',ROOT/'source/Lib','-x','c++','-','-o',binary],
                   input=src,text=True,check=True)
    cases = set()
    for width in (10,15,16,20):
        for k in range(9):
            # Prefix transitions, upper Rice field bits and the native length cap.
            boundaries = [0, 1, 5 << k, (1 << width)-1]
            boundaries.extend((5 + (1 << prefix) - 1) << k for prefix in range(28-width))
            for center in boundaries:
                for delta in (-1,0,1):
                    if 0 <= center+delta < 1 << width:
                        cases.add((center+delta,k,width))
    text = ''.join(f'{v} {k} {width}\n' for v,k,width in sorted(cases))
    return subprocess.check_output([binary],input=text,text=True).splitlines()


def encoder_quant(args, points):
    row, = (r for r in points if r['sequence']=='BasketballPass' and r['qp']=='27')
    stem = args.runs/row['result']
    spec = json.loads(stem.with_suffix('.done.json').read_text())
    cmd = list(spec['command'])
    cmd[0] = str(args.quant_encoder.resolve())
    stream = (args.raw/'quant.bin').resolve()
    cmd[cmd.index('-b')+1] = str(stream)
    path = args.raw/'quant.log'
    with path.open('x') as log:
        subprocess.run(cmd, cwd=ROOT/'scripts/HHI测试cfg/LBeu', stdout=log,stderr=subprocess.STDOUT,
                       env={**os.environ,'TS_FIXED_PREDICTOR':args.mode},check=True)
    text = path.read_text()
    if (sha(stream)!=row['stream_sha'] or f'TS_FIXED_PREDICTOR={args.mode};' not in text or
            pictures(text,3,False)!=pictures(stem.with_suffix('.encode.log').read_text(),3,False)):
        raise ValueError('RDOQ observation changed codec output')
    rows = ['quant '+s.removeprefix('@R16MINQ ') for s in text.splitlines() if s.startswith('@R16MINQ ')]
    if len(rows)!=3*128:
        raise ValueError(f'incomplete RDOQ stratum coverage: {len(rows)}')
    return rows, dict(sequence=row['sequence'],qp=row['qp'],verified_frames=3,stream_sha256=sha(stream),
                      encoder_sha256=sha(args.quant_encoder),log_sha256=sha(path),command=cmd)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path,required=True)
    p.add_argument('--mode', choices=('r8_minimax','r16_minimax_sparse_min'), default='r8_minimax')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--decoder',type=Path,required=True)
    p.add_argument('--quant-encoder',type=Path,help='private TS_R16_REPLAY_QUANT build for the sparse-min profile')
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=False)
    lean = ROOT/'lean'
    hybrid = args.mode == 'r16_minimax_sparse_min'
    module = 'TSPred.MinimaxDomain' if hybrid else 'TSPred.Minimax'
    subprocess.run(['lake','build',module],cwd=lean,check=True)
    subprocess.run(['lake','env','leanchecker',module],cwd=lean,check=True)
    checker = ['lake','env','lean','--run','CheckMinimax.lean']
    with (args.results/'rd_points.csv').open() as f:
        points = [r for r in csv.DictReader(f) if r['mode']==args.mode]
    if len(points) != 8 or any(r['status']!='measured' for r in points):
        raise ValueError('requires both measured development curves')
    streams, rows = [], []
    for r in points:
        root = args.runs/r['result']
        stream = root.with_suffix('.bin')
        reference = root.with_suffix('.encode.log')
        frames = int(r['frames'])
        if sha(stream)!=r['stream_sha'] or sha(reference)!=r['encode_log_sha']:
            raise ValueError(f'changed source {root}')
        log = args.raw/(root.name+'.log')
        with log.open('x') as f:
            subprocess.run([args.decoder,'-b',stream,'-dph','1','-o',''],stdout=f,stderr=subprocess.STDOUT,
                           env={**os.environ,'TS_FIXED_PREDICTOR':args.mode,'TS_R8_MINIMAX_DUMP':'1'},check=True)
        text = log.read_text()
        if f'TS_FIXED_PREDICTOR={args.mode};' not in text or pictures(text,frames,True)!=pictures(reference.read_text(),frames,False):
            raise ValueError('native reconstruction mismatch')
        native = [line.removeprefix('@R8MIN ') for line in text.splitlines() if line.startswith('@R8MIN ')]
        rows.extend(native)
        streams.append(dict(sequence=r['sequence'],qp=int(r['qp']),matched_pictures=frames,records=len(native),
                            stream_sha256=sha(stream),observer_log_sha256=sha(log)))
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        proof = directory/'Axioms.lean'
        names = ['dense_feasible','scenario_min_le','selected_minimax','decoded_magnitude',
                 'erase_loss','cf10_bound','machine_score_bound']
        if hybrid:
            names.extend(['sparse_min_value','sparse_min_equiv_else','sparse_min_dense','sparse_min_minimax','sparse_min_roundtrip'])
            names.extend(['selected_bound','sparse_min_bound','sparse_min_legal_symbol','sparse_min_signed_reconstruction'])
        proof.write_text(f'import {module}\n'+''.join(f'#print axioms TSPred.R8Minimax.{n}\n' for n in names))
        axioms = subprocess.check_output(['lake','env','lean',proof],cwd=lean,text=True)
        basis = {s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',axioms) for s in g.split(',')}
        if not basis <= {'propext','Classical.choice','Quot.sound'} or not all(n in axioms for n in names):
            raise ValueError('unverified proof dependencies')
        rice_rows = native_rice(directory)
    quant_rows, quant_identity = (encoder_quant(args, points) if args.quant_encoder else ([],None))
    transcript = args.raw/'transcript.txt'
    prefix = 'hybrid ' if hybrid else ''
    transcript.write_text('\n'.join([prefix+r for r in rows]+rice_rows+quant_rows)+'\n')
    with transcript.open() as f:
        result = subprocess.check_output(checker,cwd=lean,stdin=f,text=True).strip()
    if hybrid and 'sparse_min_changes=' not in result:
        raise ValueError('no native differing sparse prediction tested')
    if quant_rows:
        if 'quant=384 changed_quant=128' not in result:
            raise ValueError(f'incomplete quant differential {result}')
        wrong = quant_rows[0].split()
        wrong[-1] = str(int(wrong[-1])+1)
        failure = subprocess.run(checker,cwd=lean,input=' '.join(wrong)+'\n',text=True,capture_output=True)
        if failure.returncode == 0 or 'native quant predictor, mapping or ordered candidates differ' not in failure.stderr+failure.stdout:
            raise ValueError('a corrupted quantization candidate was accepted')
        quant_identity['corrupted_candidate'] = 'rejected'
    # Change one actual dense candidate's regret while keeping its coefficients,
    # CABAC entries, predictor, reconstruction and every other score unchanged.
    line = next(r.split() for r in rows if int(r.split()[22]) > 1)
    line[-1] = str(int(line[-1])+1)
    broken = subprocess.run(checker,cwd=lean,input=prefix+' '.join(line)+'\n',text=True,capture_output=True)
    if broken.returncode == 0 or 'native score or regret mismatch' not in broken.stderr+broken.stdout:
        raise ValueError('corrupted native regret did not fail as expected')
    report = dict(checked=result, axioms=axioms.splitlines(), streams=streams, native_rice_cases=len(rice_rows),
                  kernel=f'leanchecker {module} passed', corrupted_regret='rejected',
                  observer_sha256=sha(args.decoder), transcript_sha256=sha(transcript))
    if quant_identity:
        report['native_rdoq'] = quant_identity
    with args.out.open('x') as f:
        json.dump(report,f,indent=2)
        f.write('\n')
    print(result)


if __name__ == '__main__':
    main()
