"""Verify the optional implementation switch, two native parent routes and public test binary."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--binaries',type=Path,default=ROOT/'runs/ts_amp/release_pair_v10')
    args=p.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    with TemporaryDirectory() as folder:
        binary=Path(folder)/'switch'
        cmd=['c++','-Werror','-Wall','-Wextra','-std=c++17','-I',ROOT/'source/Lib/CommonLib',
             ROOT/'scripts/ts_fixed_mode_probe.cpp','-o',binary]
        reports=[]
        profiles=('r8_reject_sparse_max','r8_minimax','r16_pps_minimax_reject')
        for flag in (None,0,1):
            flags=[] if flag is None else [f'-DJVET_BJUT_TS_R8_PAIR_EXACT_OPT={flag}']
            subprocess.run(cmd+flags,check=True)
            for profile in profiles:
                text=subprocess.check_output([binary],env={**os.environ,'TS_FIXED_PREDICTOR':profile},text=True)
                required=f'TS R8 pair-exact={flag or 0}; parents=11,17;'
                if f'ACTUAL_MODE={profile}' not in text or required not in text:
                    raise ValueError('incorrect switch identity')
                reports.append(dict(compiled=flag,runtime=profile,actual_banner=next(l for l in text.splitlines() if required in l)))
        bad=subprocess.run(cmd+['-DJVET_BJUT_TS_R8_PAIR_EXACT_OPT=2'],capture_output=True,text=True)
        if bad.returncode==0 or 'TS R8 pair exact optimization must be 0 or 1' not in bad.stderr:
            raise ValueError('invalid switch accepted')
    test=args.binaries/'TsFixedPredictorTest'
    identity=json.loads((ROOT/'docs/experiments/results/r16_spatial/catalog.json').read_text())['source_releases']['release_pair_v10']
    if any(sha(args.binaries/k)!=v for k,v in identity['binaries'].items()): raise ValueError('wrong release')
    native=subprocess.check_output([test],text=True)
    with args.out.open('x') as file:
        json.dump(dict(source_commit=identity['commit'],native_test=native.strip(),switch_cases=reports,
            invalid_value_rejected=True,release_sha256=identity['binaries']),file,indent=2)
        file.write('\n')

if __name__=='__main__':
    main()
