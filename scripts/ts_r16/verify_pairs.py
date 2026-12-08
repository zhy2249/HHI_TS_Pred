"""Replay audited native R8 and optional PPS/RDOQ states through C++, Lean and both parents."""
import argparse
import collections
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, sha

MODULE = 'TSPred.BinaryParents'
NAMES = ('deleted_gap','identity_risk','level_risk','cached_delta','sum_deltas','raw_two',
         'minimax_two','reject_two','scan_invariant','binary_candidates','unit_candidates',
         'fast_equivalent','cache_machine_bounds','scan_support','fast_legal','fast_signed')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    p.add_argument('--results', type=Path, default=ROOT/'docs/experiments/results/r16_spatial')
    p.add_argument('--pps', choices=('dev','full'), help='include actual PPS parent and available RDOQ observations')
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True, exist_ok=True)
    obs = [('minimax',args.runs/'minimax_actual/transcript.txt',args.results/'minimax_verification.json')]
    if args.pps:
        name = 'pps_r8_'+args.pps+'_verification'
        obs.append(('pps',args.runs/name/'transcript.txt',args.results/(name+'.json')))
    inputs, quant, identities = [], [], {}
    counts = collections.Counter()
    for kind, path, proof in obs:
        identity = json.loads(proof.read_text())
        if sha(path) != identity['transcript_sha256']:
            raise ValueError('native replay input differs from the validated capture')
        identities[str(path)] = dict(transcript_sha256=sha(path),report_sha256=sha(proof))
        for line in path.read_text().splitlines():
            fields = line.split()
            if fields[0] == 'rice':
                continue
            if fields[0] == 'quant':
                _,delta,parent,*data = fields
                if int(parent) != (17 if int(delta) < 6 else 11):
                    raise ValueError('quant parent mismatch')
                state = data[:19]
                src,scale,bits,pred,up,code = data[19:25]
                header = [parent,pred,code,up]
                quant.append(' '.join(['quant',*state,parent,src,scale,bits,pred,up,code,*data[25:]]))
                counts['rdoq_'+parent] += 1
            else:
                parent = fields[1] if kind=='pps' else '17'
                data = fields[5:] if kind=='pps' else fields
                state = data[:19]
                code,level,pred = data[19:22]
                header = [parent,pred,code,level]
                counts[kind+'_'+parent] += 1
            inputs.append(' '.join(header+state))
    native_in = args.raw/'replay.txt'
    native_in.write_text('\n'.join(inputs)+'\n')
    source = ROOT/'scripts/ts_r16/pair_check.cpp'
    probe = args.raw/'probe'
    cpp = ['g++','-std=c++17','-O2','-DJVET_BJUT_TS_R8_PAIR_EXACT_OPT=1',
           '-I',ROOT/'source/Lib',source,'-o',probe]
    subprocess.run(cpp,check=True)
    with native_in.open() as f:
        proc = subprocess.run([probe],stdin=f,capture_output=True,text=True,check=True)
    lean = ROOT/'lean'
    env = {**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    check = ['lake','env','lean','--run','CheckBinary.lean']
    transcript = args.raw/'native.txt'
    transcript.write_text(proc.stdout+''.join(q+'\n' for q in quant))
    subprocess.run(['lake','build',MODULE],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',MODULE],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as temp:
        file = Path(temp)/'Axioms.lean'
        file.write_text(f'import {MODULE}\n'+''.join(f'#print axioms TSPred.R8Minimax.Binary.{n}\n' for n in NAMES))
        dep = subprocess.check_output(['lake','env','lean',file],cwd=lean,env=env,text=True)
        axioms = {x.strip() for group in re.findall(r'depends on axioms: \[(.*?)\]',dep) for x in group.split(',')}
        if not axioms <= {'propext','Classical.choice','Quot.sound'} or not all('.'+n in dep for n in NAMES):
            raise ValueError('unexpected proof dependencies')
    with transcript.open() as f:
        lean_result = subprocess.check_output(check,cwd=lean,env=env,stdin=f,text=True).strip()
    if not re.fullmatch(r'PASS states=\d+ pair=\d+ quant='+str(len(quant)),lean_result):
        raise ValueError(lean_result)
    pair = next(line.split() for line in proc.stdout.splitlines() if line.split()[21]=='2')
    pair[-1] = str(int(pair[-1])+1)
    tamper = subprocess.run(check,cwd=lean,env=env,input=' '.join(pair)+'\n',capture_output=True,text=True)
    if tamper.returncode == 0 or 'binary risk' not in tamper.stderr:
        raise ValueError('changed regret escaped the Lean replay')
    bad = inputs[0].split()
    bad[1] = str(int(bad[1])+1)
    native_tamper = subprocess.run([probe],input=' '.join(bad)+'\n',capture_output=True,text=True)
    if native_tamper.returncode == 0 or 'native recorded predictor' not in native_tamper.stderr:
        raise ValueError('changed recorded decision escaped the native replay')
    if quant:
        wrong = quant[0].split()
        wrong[-1] = str(int(wrong[-1])+1)
        altered = subprocess.run(check,cwd=lean,env=env,input=' '.join(wrong)+'\n',capture_output=True,text=True)
        if altered.returncode == 0 or 'ordered quant trials or rank' not in altered.stderr:
            raise ValueError('changed quantizer output escaped the Lean replay')
    with args.out.open('x') as f:
        json.dump(dict(native_states=dict(counts),synthetic_states=5*9*5*1024,cpp_report=proc.stderr.splitlines(),
            lean_replay=lean_result,kernel=MODULE,proof_dependencies=dep.splitlines(),inputs=identities,
            input_sha256=sha(native_in),transcript_sha256=sha(transcript),probe_source_sha256=sha(source),
            probe_sha256=sha(probe),invalid_mode_and_magnitudes_rejected=3,corrupted_native_predictor_rejected=True,
            corrupted_lean_risk_rejected=True,corrupted_quant_rejected=True if quant else None),f,indent=2)
        f.write('\n')

if __name__=='__main__':
    main()
