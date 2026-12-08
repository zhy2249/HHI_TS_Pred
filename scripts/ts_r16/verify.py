"""Verify native R16 syntax, Lean replay, real quantizer traces and the control decoders."""
import argparse
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile

from results import ROOT, R16_MODE_NUMBERS, directory_name, pictures, sha

LEAN = ROOT / 'lean'
TOOLS = ROOT / 'scripts' / 'ts_r16'
AXIOMS = (
    'median_l1', 'greatest_supported', 'upper_bound', 'choose_bound', 'rank2_slots',
    'unmap_map', 'map_unmap', 'inverse_forward', 'forward_inverse', 'legal_symbol', 'zero_iff',
    'join_split', 'synchronized_step', 'scan_roundtrip', 'signed_reconstruction',
    'syntax_only_roles', 'quant_only_roles', 'component_roles', 'cu_roles', 'ibc_partition', 'pps32_roles', 'quant_candidates_nodup', 'quant_candidates_legal', 'pass_one_fits', 'pass_one_budget', 'pass_two_budget', 'group_budget', 'extra_preserves', 'extra_nodup', 'extra_new_legal', 'change_requires_strict', 'spatial_precedes', 'offset_precedes',
)


def run(args, *, cwd=ROOT, mode=None, data=None, expected=True):
    env = os.environ.copy()
    env.pop('TS_FIXED_PREDICTOR', None)
    if mode is not None:
        env['TS_FIXED_PREDICTOR'] = mode
    proc = subprocess.run(args, cwd=cwd, env=env, input=data, text=True, capture_output=True)
    output = proc.stdout + proc.stderr
    if (proc.returncode == 0) != expected:
        raise RuntimeError(f"unexpected exit {proc.returncode} from {args}\n{output[-1400:]}")
    return output


def require(value, reason):
    if not value:
        raise ValueError(reason)


def compile_switches(tmp):
    probe = tmp / 'mode_probe'
    cmd = ['c++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-Isource/Lib/CommonLib',
           'scripts/ts_fixed_mode_probe.cpp', '-o', probe]
    public = {'current': 0, **R16_MODE_NUMBERS}
    for name, number in public.items():
        run([*cmd, f'-DJVET_BJUT_TS_R16_MODE={number}'])
        out = run([probe])
        require(f'ACTUAL_MODE={name}\n' in out, f'compiled default {name}')
        require('ACTUAL_MODE=current\n' in run([probe], mode='current'), 'Current override')
        if number:
            require(f'public={number}; runtime={name}; master=1; mode-bits=0' in out, 'banner')
    run([*cmd, '-DJVET_BJUT_TS_FIXED_PREDICTOR=0'])
    require('ACTUAL_MODE=current' in run([probe]), 'master-disabled default')
    for name in R16_MODE_NUMBERS:
        require('master is OFF' in run([probe], mode=name, expected=False), 'master gate')
    for flags, diagnostic in [
        (['-DJVET_BJUT_TS_R16_MODE=-1'], 'Invalid TS R16 mode'),
        (['-DJVET_BJUT_TS_R16_MODE=15'], 'Invalid TS R16 mode'),
        (['-DJVET_BJUT_TS_R16_MODE=1', '-DJVET_BJUT_TS_FIXED_PREDICTOR=0'], 'exclusive compiled default'),
        (['-DJVET_BJUT_TS_R16_MODE=1', '-DJVET_BJUT_TS_R8_MODE=16'], 'exclusive compiled default'),
    ]:
        require(diagnostic in run([*cmd,*flags], expected=False), 'wrong compile-time rejection')
    return dict(public_defaults=public, current_overrides=len(public), master_off_runtime_rejections=len(R16_MODE_NUMBERS),
                invalid_or_conflicting_builds_rejected=4)


def altered_by_component(transcript):
    counts = dict.fromkeys(('Y','U','V'), 0)
    kinds = dict.fromkeys(('inter','intra','ibc','palette'), 0)
    for line in transcript.splitlines():
        fields = line.split()
        if fields[0] == 'T':
            width, height = map(int, fields[1:3])
            component = ('Y','U','V')[int(fields[7])]
            kind = ('inter','intra','ibc','palette')[int(fields[9])] if len(fields) >= 10 else None
            state = [0] * (width*height)
        elif fields[0] == 'C':
            _, index, signed, prediction, protect, cutoff, mapped, *_ = fields
            index, signed, cutoff = int(index), int(signed), int(cutoff)
            x, y = index % width, index // width
            hi = max(state[index-1] if x else 0, state[index-width] if y else 0)
            a = abs(signed)
            baseline = 0 if not a else 1 if a == hi else a + int(a < hi)
            if cutoff > 0 and int(mapped) != baseline and (int(prediction) != hi or int(protect)):
                counts[component] += 1
                if kind is not None:
                    kinds[kind] += 1
            state[index] = a
    return counts, kinds


def native_replay(runs, corpus, tmp):
    vectors = run(['python3', TOOLS/'vectors.py', corpus, '--components'])
    require(vectors == (runs/'vectors_v4.txt').read_text(), 'archived signed-q fixtures changed')
    cu_vectors = run(['python3', TOOLS/'vectors.py', corpus, '--components', '--cu-kinds'])
    require(cu_vectors.startswith(vectors), 'archived fixture prefix changed')
    checker = ['lake', 'env', 'lean', '--run', 'CheckR16.lean']
    report = {}
    gate_binaries = {'r16_median_inter':'release_v5', 'r16_median_intra':'release_v5',
                     'r16_median_ibc':'release_v6', 'r16_median_nonibc':'release_v6'}
    for mode in R16_MODE_NUMBERS:
        if mode == 'r16_minimax_sparse_min':
            # The native frozen-CABAC trace includes its loss table, candidate
            # scores and sparse decisions. Those fields do not occur in CheckR16.
            report[mode] = {'separate_checker': 'verify_minimax.py --mode r16_minimax_sparse_min'}
            continue
        if mode == 'r16_pps_minimax_reject':
            report[mode] = {'separate_checker':'verify_pps_r8.py'}
            continue
        if mode == 'r16_median_pps32':
            checks = {}
            # Keep CU QP and slice type unchanged while moving the signed PPS
            # field across the decision boundary and its configured extrema.
            for delta in (-14, 5, 6, 37):
                rows = []
                for line in cu_vectors.splitlines():
                    fields = line.split()
                    fields.insert(10, str(delta))
                    rows.append(' '.join(fields))
                native = run([runs/'release_v7/TsR16Replay'], mode=mode, data='\n'.join(rows)+'\n')
                transcript = tmp/f'pps_delta_{delta}.native'
                transcript.write_text(native)
                result = run(checker, cwd=LEAN, data=native).strip()
                require(result.startswith('PASS blocks=327 positions=42732'), f'PPS fixtures {delta}')
                changes, _ = altered_by_component(native)
                require(all((n > 0) == (delta >= 6) for n in changes.values()), f'PPS gate {delta}')
                checks[delta] = dict(result=result, regular_symbol_changes=changes, transcript_sha256=sha(transcript))
            report[mode] = checks
            continue
        gated = mode in gate_binaries
        binary = runs/gate_binaries.get(mode,'replay_budget')/'TsR16Replay'
        native = run([binary], mode=mode, data=cu_vectors if gated else vectors)
        path = tmp / (mode + '.native')
        path.write_text(native)
        result = run(checker, cwd=LEAN, data=native).strip()
        expected = '327 positions=42732' if gated else '303 positions=41580'
        require(result.startswith('PASS blocks='+expected), f'incomplete {mode} replay')
        changed, kinds = altered_by_component(native)
        report[mode] = dict(result=result, transcript_sha256=sha(path), regular_symbol_changes=changed)
        if gated:
            selected = mode.rsplit('_',1)[1]
            allowed = {'inter','intra','palette'} if selected == 'nonibc' else {selected}
            require(all((n > 0) == (k in allowed) for k,n in kinds.items()), 'wrong CU class for changed symbols')
            report[mode]['changes_by_cu'] = kinds
        if mode == 'r16_median_y':
            require(changed['Y'] > 0 and changed['U'] == changed['V'] == 0, 'Y-only scope')
        if mode == 'r16_median_uv':
            require(changed['Y'] == 0 and min(changed['U'],changed['V']) > 0, 'UV-only scope')
        if mode == 'r16_median':
            lines = native.splitlines()
            fields = lines[1].split()
            fields[3] = str(int(fields[3])+1)
            lines[1] = ' '.join(fields)
            require('native mismatch' in run(checker, cwd=LEAN, data='\n'.join(lines)+'\n', expected=False),
                    'checker accepted corrupted native predictor')
            lines = native.splitlines()
            j = next(i for i,line in enumerate(lines) if line.startswith('G '))
            kind, index, remaining = lines[j].split()
            lines[j] = f'{kind} {index} {int(remaining)+1}'
            require('native budget mismatch' in run(checker, cwd=LEAN, data='\n'.join(lines)+'\n', expected=False),
                    'checker accepted corrupted native group budget')
    return report


def quantizer_replay(runs):
    results = {}
    for mode, probe, release in [('r16_median','quant_probe','r16'), ('r16_axial','quant_probe','r16'),
                                 ('r16_rank2','quant_probe_rank2','rank2')]:
        sub = Path(directory_name(mode))/'LBeu_BasketballPass/LBeu_BasketballPass_QP37'
        trace = runs/probe/sub
        regular = runs/'dev'/release/sub
        lines = [line for line in trace.with_suffix('.encode.log').read_text().splitlines()
                 if line.startswith(('R16Q ', 'R16Q2 '))]
        result = run(['lake','env','lean','--run','CheckR16.lean'], cwd=LEAN, data='\n'.join(lines)+'\n').strip()
        require(len(lines)==768 and result.endswith('quant_lists=768'), f'trial coverage {mode}')
        traced_sha = sha(trace.with_suffix('.bin'))
        require(traced_sha == sha(regular.with_suffix('.bin')), 'quantizer observation changed bitstream')
        protected = sum(line.startswith('R16Q2 ') and line.split()[6]=='1' for line in lines)
        results[mode] = dict(result=result,protected_candidate_lists=protected,stream_sha256=traced_sha,
                             trace_log_sha256=sha(trace.with_suffix('.encode.log')))
    return results


def extended_replay(runs):
    result, transcript = [], []
    rejected = False
    for mode, original in [('current','current'),('r16_median','r16')]:
        for seq in ('BasketballPass','BQSquare'):
            for qp in (22,27,32,37):
                sub = Path(directory_name(mode))/f'LBeu_{seq}'/f'LBeu_{seq}_QP{qp}'
                trial = runs/'dev/level_apply'/sub
                base = runs/'dev'/original/sub
                log = trial.with_suffix('.encode.log').read_text()
                require(f'TS R16 extra-level=apply-v1; syntax={mode}; mode-bits=0' in log, 'inactive candidate update')
                records = [row for row in log.splitlines() if row.startswith(('R16P ', 'R16J '))]
                transcript.extend(records)
                lists = sum(row.startswith('R16P ') for row in records)
                decisions = len(records)-lists
                require(lists > 0 and decisions > 0, 'no real list/score records')
                if not rejected:
                    bad = next(row.split() for row in records if row.startswith('R16J '))
                    bad[-1] = str(int(bad[-1])+1)
                    answer = run(['lake','env','lean','--run','CheckR16.lean'],cwd=LEAN,
                                 data=' '.join(bad)+'\n',expected=False)
                    require('binary64 winner/state mismatch' in answer,'accepted wrong budget in winning record')
                    rejected = True
                parts = [row.split() for row in log.splitlines() if row.startswith('R16_LEVEL_AUDIT ')]
                require({row[1] for row in parts}=={'0','1','2'}, 'missing component counters')
                result.append(dict(mode=mode,sequence=seq,qp=qp,candidate_records=lists,score_records=decisions,
                    scored=sum(int(row[7]) for row in parts),strict_wins=sum(int(row[8]) for row in parts),
                    local_bit_equivalents=sum(float(row[10]) for row in parts),
                    identical_stream=sha(trial.with_suffix('.bin'))==sha(base.with_suffix('.bin'))))
    check = run(['lake','env','lean','--run','CheckR16.lean'],cwd=LEAN,data='\n'.join(transcript)+'\n').strip()
    return dict(checker=check,negative_control='altered committed bin count rejected',points=result)


def cross_decode(runs, anchor):
    checks = {}
    for encoded, decoded, decoder in [
        ('r16_median_syntax','r16_median',runs/'release_v1/DecoderApp'),
        ('r16_median_quant','current',anchor/'DecoderApp'),
    ]:
        digests = []
        for seq in ('BasketballPass','BQSquare'):
            for qp in (22,27,32,37):
                stem = runs/'dev/controls'/directory_name(encoded)/f'LBeu_{seq}'/f'LBeu_{seq}_QP{qp}'
                stream = stem.with_suffix('.bin')
                output = run([decoder, '-b', stream, '-dph', '1', '-o', ''], mode=decoded)
                require(f'EXPERIMENT: TS_FIXED_PREDICTOR={decoded};' in output, 'cross decoder mode')
                require(pictures(output,3,True)==pictures(stem.with_suffix('.encode.log').read_text(),3,False),
                        f'cross decoder output {stream}')
                digests.append(sha(stream))
        checks[encoded] = dict(decoder_method=decoded, decoder_sha256=sha(decoder), streams=digests, matched_pictures=24)
    archived_bin = ROOT.parent/'HHI_TS_pred/runs/anchor_sync_20261201/bugfix-anchor-n4l3kj9e/LB.ref.bin'
    require(sha(archived_bin) == sha(runs/'current_off/LB.bin'), 'reference and experimental Current streams differ')
    for mode, previous in [('current','current'),('r16_median','r16')]:
        sub = Path(directory_name(mode))/'LBeu_BasketballPass/LBeu_BasketballPass_QP37'
        new = runs/'v4_compat'/sub
        old = runs/'dev'/previous/sub
        require(sha(new.with_suffix('.bin')) == sha(old.with_suffix('.bin')), f'v4 reencode changed {mode}')
        require(pictures(new.with_suffix('.decode.log').read_text(),3,True) ==
                pictures(old.with_suffix('.encode.log').read_text(),3,False), 'v4 compatibility decode')
        checks['v4_' + mode] = dict(stream_sha256=sha(new.with_suffix('.bin')), matched_pictures=3)
    expected = pictures((runs/'current_off/LB.enc.log').read_text(),5,False)
    for name in ('r16_to_ref','ref_to_r16'):
        require(pictures((runs/f'current_off/{name}.log').read_text(),5,True)==expected, 'Current cross-decode')
    checks['current_off'] = dict(stream_sha256=sha(runs/'current_off/LB.bin'), matched_pictures_each_direction=5)
    return checks


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    ap.add_argument('--corpus',type=Path,default=ROOT.parent/'HHI_TS_pred/runs/ts_rule_lab_20261026/corpus')
    ap.add_argument('--anchor-bins',type=Path,default=ROOT.parent/'HHI_TS_pred/build/anchor-sync-20261201/ts/bin')
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--extra',action='store_true',help='also check the completed candidate-application panel')
    args = ap.parse_args()
    run(['lake','build'], cwd=LEAN)
    run(['lake','env','lean','CheckR16.lean'],cwd=LEAN)
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        proof = tmp/'Axioms.lean'
        proof.write_text('import TSPred.Supported\n' + ''.join(f'#print axioms TSPred.R16.{n}\n' for n in AXIOMS))
        axioms = run(['lake','env','lean',proof],cwd=LEAN)
        basis = {s.strip() for group in re.findall(r'depends on axioms: \[(.*?)\]', axioms) for s in group.split(',')}
        require(basis <= {'propext','Classical.choice','Quot.sound'} and all(n in axioms for n in AXIOMS),
                'unexpected axiom or incomplete proof audit')
        report = dict(lean_version=run(['lake','env','lean','--version'],cwd=LEAN).strip(),
                      axioms=axioms.splitlines(), switches=compile_switches(tmp),
                      native=native_replay(args.runs,args.corpus,tmp), fixture_sha256=sha(args.runs/'vectors_v4.txt'),
                      quantizer=quantizer_replay(args.runs), cross_decode=cross_decode(args.runs,args.anchor_bins),
                      negative_replay='altered native predictor and altered group budget independently rejected')
    if args.extra:
        report['extra_candidates'] = extended_replay(args.runs)
    with args.out.open('x') as out:
        json.dump(report,out,indent=2,ensure_ascii=False)
        out.write('\n')
    print(f'PASS {args.out}')

if __name__ == '__main__':
    main()
