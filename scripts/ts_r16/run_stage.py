"""Run or resume a single frozen R16 encoder/decoder batch using batch_test.py."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
D_PREFIX = ['LBeu:D:BasketballPass,BQSquare']
D_FULL = ['LBeu:D:RaceHorses']
TRANSFER = ['LBeu:C:BasketballDrill', 'LBeu:E:KristenAndSara']
# Each entry is a finite work unit. Jobs within it share a process pool.
STAGES = {
    # Two parent-preserving observer encodes reuse exact commands from their
    # receipts. Their per-sequence QPs differ, so they use the native probe.
    'probe-cf2-owner': None,
    'dev-current': ('dev/current', 'anchor', 'current', D_PREFIX, 3),
    'dev-spatial': ('dev/r16', 'release_v1', 'r16_median,r16_axial', D_PREFIX, 3),
    'dev-rank2': ('dev/rank2', 'release_v2', 'r16_rank2', D_PREFIX, 3),
    'dev-r8': ('dev/r8control', 'release_v2', 'r8_complete_sparse_max', D_PREFIX, 3),
    'dev-incumbent': ('dev/incumbent', 'release_v7', 'r8_minimax', D_PREFIX, 3),
    'dev-sparse-controls': ('dev/sparse_controls', 'release_v7', 'r8_raw_sparse_max,r8_raw_sparse_min', D_PREFIX, 3),
    'dev-sparse-minimax': ('dev/sparse_minimax', 'release_v8', 'r16_minimax_sparse_min', D_PREFIX, 3),
    'dev-pps-r8': ('dev/pps_r8','release_v9','r16_pps_minimax_reject,r8_reject_sparse_max',D_PREFIX,3),
    'held-cf2-parents': ('held_cf2/parents','release_v7','current,r8_minimax',
                         ['LBeu:C:PartyScene','LBeu:E:FourPeople'],9),
    'held-cf2-new': ('held_cf2/new','release_cf2_v11','current,r8_minimax',
                      ['LBeu:C:PartyScene','LBeu:E:FourPeople'],9),
    'dev-cf2': ('dev/cf2','release_cf2_v11','current,r8_minimax',D_PREFIX,3),
    'dev-suffix-cf2': ('dev/suffix_cf2','release_suffix_v12','current,r8_minimax',D_PREFIX,3),
    'dev-pair14': ('dev/pps_r8_exact', 'release_pair_v10', 'r16_pps_minimax_reject', D_PREFIX, 3),
    'race-pair14': ('pps_r8_race/exact', 'release_pair_v10', 'r16_pps_minimax_reject', D_FULL, None),
    'dev-roles': ('dev/controls', 'release_v3', 'r16_median_syntax,r16_median_quant', D_PREFIX, 3),
    'dev-components': ('dev/components', 'release_v4', 'r16_median_y,r16_median_uv', D_PREFIX, 3),
    'dev-extra-level': ('dev/level_apply', 'level_apply_binary', 'current,r16_median', D_PREFIX, 3),
    'transfer': ('transfer', 'release_v1', 'current,r16_median', TRANSFER, 3),
    'transfer-components': ('transfer_components', 'release_v4', 'r16_median_y,r16_median_uv', TRANSFER, 3),
    'dev-cu': ('dev/cu', 'release_v5', 'r16_median_inter,r16_median_intra', D_PREFIX, 3),
    'transfer-cu': ('transfer_cu', 'release_v5', 'r16_median_inter,r16_median_intra', TRANSFER, 3),
    'dev-ibc': ('dev/ibc', 'release_v6', 'r16_median_ibc,r16_median_nonibc', D_PREFIX, 3),
    'transfer-ibc': ('transfer_ibc', 'release_v6', 'r16_median_ibc,r16_median_nonibc', TRANSFER, 3),
    'dev-pps': ('dev/pps', 'release_v7', 'r16_median_pps32', D_PREFIX, 3),
    'independent-pps': ('independent_pps', 'release_v7', 'current,r16_median_pps32',
                        ['LBeu:C:RaceHorsesC', 'LBeu:E:Johnny'], 9),
    'independent-sparse': ('independent_sparse','release_v8','r8_minimax,r16_minimax_sparse_min',
                           ['LBeu:C:RaceHorsesC','LBeu:E:Johnny'],9),
    'bubbles-current': ('bubbles250/current','release_v1','current',['LBeu:D:BlowingBubbles'],None),
    'bubbles-median': ('bubbles250/r16','release_v1','r16_median',['LBeu:D:BlowingBubbles'],None),
    'race-current': ('lb150/current', 'release_v1', 'current', D_FULL, None),
    'race-median': ('lb150/r16', 'release_v1', 'r16_median', D_FULL, None),
    'bubbles-pps12': ('pps12_full/bubbles','release_v7','r16_median_pps32',['LBeu:D:BlowingBubbles'],None),
    'racec-pps12-high': ('pps12_full/racec_high','release_v7','r16_median_pps32',['LBeu:C:RaceHorsesC'],None),
    'johnny-pps12-high': ('pps12_full/johnny_high','release_v7','r16_median_pps32',['LBeu:E:Johnny'],None),
    'racec-control37': ('pps12_full/racec_control','release_v7','current',['LBeu:C:RaceHorsesC'],None),
    'johnny-control37': ('pps12_full/johnny_control','release_v7','current',['LBeu:E:Johnny'],None),
    'race-incumbent': ('pps_r8_race/incumbent','release_v8','r8_minimax',D_FULL,None),
    'race-pps-r8': ('pps_r8_race/candidate','release_v9','r16_pps_minimax_reject',D_FULL,None),
}

STAGE_QPS = {'racec-pps12-high':'32,37', 'johnny-pps12-high':'32,37',
             'racec-control37':'37', 'johnny-control37':'37'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=STAGES)
    p.add_argument('--output',type=Path,default=ROOT/'runs/ts_amp/reproduction')
    p.add_argument('--binaries',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--anchor',type=Path,default=ROOT.parent/'HHI_TS_pred/build/anchor-sync-20261201/ts/bin')
    p.add_argument('--input-dir',type=Path,default=Path.home()/'videos')
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--dry-run',action='store_true')
    args = p.parse_args()
    if args.jobs < 1:
        p.error('--jobs must be positive')
    if args.stage=='probe-cf2-owner':
        from cf2_owner import CASES, sources
        rows=sources()
        if args.dry_run:
            for seq,qp in CASES:
                print(seq,qp,rows[seq,qp]['frames'],rows[seq,qp]['stream_sha'])
        else:
            subprocess.run([sys.executable,ROOT/'scripts/ts_r16/cf2_owner.py','capture',
                            '--probe',args.binaries.resolve()/'cf2_owner_probe',
                            '--runs',args.binaries.resolve(),'--raw',args.output.resolve()/'cf2_owner_cases'],
                           cwd=ROOT,check=True)
        return
    sub, version, modes, selectors, frames = STAGES[args.stage]
    out = args.output.resolve()/sub
    bins = args.anchor if version == 'anchor' else args.binaries/version
    if args.stage=='dev-spatial' and out == ROOT/'runs/ts_amp/dev/r16':
        p.error('the original dev-spatial markers use a historical live build path; use a fresh output root')
    cmd = [sys.executable,ROOT/'scripts/batch_test.py','--encoder',(bins/'EncoderApp').resolve(),
           '--decoder',(bins/'DecoderApp').resolve(),'--input-dir',args.input_dir,'--out-dir',out,
           '--fixed-predictors',modes,'--no-recon','--decode-md5','--no-xlsm-report','--jobs',str(args.jobs),
           '--qps',STAGE_QPS.get(args.stage,'22,27,32,37')]
    for selector in selectors:
        cmd.extend(['--run',selector])
    if frames is not None:
        cmd.extend(['--frames',str(frames)])
    if args.dry_run:
        cmd.append('--dry-run')
    subprocess.run(cmd,cwd=ROOT,check=True)

if __name__ == '__main__':
    main()
