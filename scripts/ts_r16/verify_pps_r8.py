"""Cross-decode the native PPS profile using its frozen parents and replay real TU and RDOQ decisions in Lean."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, pictures, sha

MODE = 'r16_pps_minimax_reject'
MODULE = 'TSPred.PpsRegret'
NAMES = ('raw_min', 'raw_feasible', 'pps_low', 'pps_high', 'positive_survives_deletion', 'positive_iff_survives',
         'reject_sparse', 'reject_bound', 'pps_legal_symbol', 'margin_int64', 'cf10_margin_int64',
         'pps_signed_reconstruction', 'selected_minimax', 'machine_score_bound','signed_pps_payload_roundtrip',
         'stored_pps_limits','signaled_pps_parent','regular_gop8_parent','regular_gop16_parent')


def decode(exe, stream, mode, path, expected, observe=False):
    env = {**os.environ, 'TS_FIXED_PREDICTOR': mode, 'TS_R16_PPS_R8_DUMP': '1' if observe else '0'}
    with path.open('x') as log:
        subprocess.run([exe, '-b', stream, '-dph', '1', '-o', ''], env=env, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    text = path.read_text()
    if f'TS_FIXED_PREDICTOR={mode};' not in text or pictures(text,len(expected),True) != expected:
        raise ValueError(f'decoder identity or reconstruction mismatch {path}')
    return text.splitlines()


def verify_proofs(lean):
    subprocess.run(['lake','build',MODULE],cwd=lean,check=True)
    subprocess.run(['lake','env','leanchecker',MODULE],cwd=lean,check=True)
    with TemporaryDirectory() as tmp:
        proof = Path(tmp)/'Axioms.lean'
        proof.write_text(f'import {MODULE}\n'+''.join(f'#print axioms TSPred.R8Minimax.{n}\n' for n in NAMES))
        text = subprocess.check_output(['lake','env','lean',proof],cwd=lean,text=True)
    used = {s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',text) for s in g.split(',')}
    if not used <= {'propext','Classical.choice','Quot.sound'} or not all(n in text for n in NAMES):
        raise ValueError('unexpected proof dependencies')
    return text.splitlines()


def check_quant(args, row, delta, parent):
    recorded = args.runs/row['result']
    cmd = json.loads(recorded.with_suffix('.done.json').read_text())['command']
    cmd[0] = str(args.quant_encoder.resolve())
    stem = args.raw/('quant_qp'+row['qp'])
    stream = stem.with_suffix('.bin').resolve()
    cmd[cmd.index('-b')+1] = str(stream)
    path = stem.with_suffix('.log')
    with path.open('x') as log:
        subprocess.run(cmd, cwd=ROOT/'scripts/HHI测试cfg/LBeu', env={**os.environ,'TS_FIXED_PREDICTOR':MODE},
                       stdout=log,stderr=subprocess.STDOUT,check=True)
    text = path.read_text()
    if (f'TS_FIXED_PREDICTOR={MODE};' not in text or sha(stream)!=row['stream_sha'] or
            pictures(text,3,False)!=pictures(recorded.with_suffix('.encode.log').read_text(),3,False)):
        raise ValueError('observing the quantizer changed the measured stream')
    samples = [s.removeprefix('@R16PPSQ ') for s in text.splitlines() if s.startswith('@R16PPSQ ')]
    if not samples or any(s.split()[:2]!=[str(delta),str(parent)] for s in samples):
        raise ValueError('encoder did not observe the actual signed PPS field')
    return ['quant '+s for s in samples], dict(sequence=row['sequence'],qp=int(row['qp']),records=len(samples),
        stream_sha256=sha(stream),encoder_sha256=sha(args.quant_encoder),log_sha256=sha(path),command=cmd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,required=True)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--decoder',type=Path,required=True)
    parser.add_argument('--quant-encoder',type=Path,help='re-encode measured BasketballPass at QP27 and QP32')
    parser.add_argument('--raw',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    with (args.results/'rd_points.csv').open() as f:
        table = {(r['sequence'],int(r['qp']),r['mode']):r for r in csv.DictReader(f)}
    points = [r for (*_,mode),r in table.items() if mode==MODE]
    layouts = {'dev_pps_r8_3':(8,3,8), 'pps_r8_race150':(4,150,2)}
    phase, = {r['phase'] for r in points}
    size,frames,parent_count = layouts[phase]
    if len(points)!=size or any(r['frames']!=str(frames) or r['status']!='measured' for r in table.values()):
        raise ValueError('incomplete registered panel')
    if args.quant_encoder and phase!='dev_pps_r8_3':
        raise ValueError('RDOQ differential uses the development panel')
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=False)
    lean = ROOT/'lean'
    parent_bin = args.runs/'release_v7/DecoderApp'
    releases = json.loads((ROOT/'docs/experiments/results/r16_spatial/catalog.json').read_text())['source_releases']
    if sha(parent_bin)!=releases['release_v7']['binaries']['DecoderApp']:
        raise ValueError('parent decoder provenance')
    axioms = verify_proofs(lean)
    native_rows,quant_rows,streams,quant_streams = [],[],[],[]
    for row in points:
        qp = int(row['qp'])
        seq = row['sequence']
        delta = qp-26
        parent = 11 if delta>=6 else 17
        parent_mode = 'r8_reject_sparse_max' if parent==11 else 'r8_minimax'
        stem = args.runs/row['result']
        stream, reference = stem.with_suffix('.bin'),stem.with_suffix('.encode.log')
        if (sha(stream)!=row['stream_sha'] or sha(reference)!=row['encode_log_sha'] or
                row['encoder_sha']!=releases['release_v9']['binaries']['EncoderApp'] or
                row['decoder_sha']!=releases['release_v9']['binaries']['DecoderApp']):
            raise ValueError(f'measurement provenance {stem}')
        expected = pictures(reference.read_text(),frames,False)
        path = args.raw/(stem.name+'.log')
        lines = decode(args.decoder,stream,MODE,path,expected,observe=True)
        tus = [int(s.split()[1]) for s in lines if s.startswith('@R16PPSTU ')]
        samples = [s.removeprefix('@R16PPSCASE ') for s in lines if s.startswith('@R16PPSCASE ')]
        if not tus or set(tus)!={delta} or not samples or any(s.split()[:2]!=[str(delta),str(parent)] for s in samples):
            raise ValueError(f'missing native PPS coverage or wrong active parent {stem}')
        native_rows.extend(samples)
        parent_log = args.raw/(stem.name+'.parent.log')
        decode(parent_bin,stream,parent_mode,parent_log,expected)
        control = table.get((seq,qp,parent_mode))
        if control and sha((args.runs/control['result']).with_suffix('.bin'))!=sha(stream):
            raise ValueError(f'native parent and candidate encoded different bytes {stem}')
        streams.append(dict(sequence=seq,qp=qp,matched_pictures=frames,ts_tus=len(tus),records=len(samples),
            pps_delta=delta,parent=parent_mode,stream_sha256=sha(stream),observer_log_sha256=sha(path),
            parent_decode_log_sha256=sha(parent_log),parent_encoded_stream_sha256=control['stream_sha'] if control else None))
        if args.quant_encoder and (seq,qp) in (('BasketballPass',27),('BasketballPass',32)):
            rows,identity = check_quant(args,row,delta,parent)
            quant_rows.extend(rows)
            quant_streams.append(identity)
    if sum(s['parent_encoded_stream_sha256'] is not None for s in streams)!=parent_count:
        raise ValueError('unexpected number of independently encoded parent controls')
    transcript = args.raw/'transcript.txt'
    transcript.write_text('\n'.join(native_rows+quant_rows)+'\n')
    checker = ['lake','env','lean','--run','CheckPpsR8.lean']
    with transcript.open() as f:
        checked = subprocess.check_output(checker,cwd=lean,stdin=f,text=True).strip()
    counts = {k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',checked)}
    if (counts['low']+counts['high']!=len(native_rows) or not 0<counts['dense']<len(native_rows) or
            min(counts[k] for k in ('low','high','nonzero_raw_veto'))==0):
        raise ValueError(f'incomplete native coverage {checked}')
    if args.quant_encoder and (len(quant_streams)!=2 or min(counts[k] for k in ('quant_low','quant_high'))==0 or
            counts['quant_low']+counts['quant_high']!=len(quant_rows)):
        raise ValueError('missing RDOQ coverage of either parent')

    def reject(line, want):
        attempt = subprocess.run(checker,cwd=lean,input=' '.join(line)+'\n',capture_output=True,text=True)
        if attempt.returncode==0 or want not in attempt.stdout+attempt.stderr:
            raise ValueError(f'corruption control failed for {want}')
    dense_row = next(s.split() for s in native_rows if int(s.split()[27])>1)
    dense_row[4] = str(int(dense_row[4])+1)
    reject(dense_row,'raw winner, signed gain or margin')
    if quant_rows:
        wrong = quant_rows[0].split()
        wrong[-1] = str(int(wrong[-1])+1)
        reject(wrong,'native quant predictor, mapping or ordered candidates differ')
    result = dict(phase=phase,kernel='leanchecker '+MODULE+' passed',axioms=axioms,
        checked=checked,observer_sha256=sha(args.decoder),parent_decoder_sha256=sha(parent_bin),
        transcript_sha256=sha(transcript),corrupted_margin='rejected',streams=streams,native_rdoq=quant_streams)
    if quant_rows:
        result['corrupted_quant_candidate']='rejected'
    with args.out.open('x') as f:
        json.dump(result,f,indent=2,ensure_ascii=False)
        f.write('\n')
    print(checked)


if __name__=='__main__':
    main()
