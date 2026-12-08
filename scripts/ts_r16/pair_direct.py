"""Exercise both public R8 modes directly with the optimized encoder and both original decoders."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess

from results import ROOT, pictures, sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/dev_pps_r8_3')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.runs=args.runs.resolve()
    if args.out.exists(): raise FileExistsError(args.out)
    with (args.results/'rd_points.csv').open() as f:
        grid={(r['sequence'],int(r['qp']),r['mode']):r for r in csv.DictReader(f)}
    args.raw.mkdir(parents=True,exist_ok=True)
    results=[]
    for seq,qp,mode in [('BasketballPass',27,'r8_minimax'),('BQSquare',32,'r8_reject_sparse_max')]:
        row=grid[seq,qp,mode]
        gate=grid[seq,qp,'r16_pps_minimax_reject']
        stem=args.runs/row['result']
        if row['stream_sha']!=gate['stream_sha'] or row['stream_sha']!=sha(stem.with_suffix('.bin')):
            raise ValueError('original direct parent and public gate are not equal')
        cmd=json.loads(stem.with_suffix('.done.json').read_text())['command']
        release=args.runs/'release_pair_v10'
        binary=release/'EncoderApp'
        stream=(args.raw/(mode+'.bin')).resolve()
        cmd[0]=str(binary)
        cmd[cmd.index('-b')+1]=str(stream)
        env={**os.environ,'TS_FIXED_PREDICTOR':mode}
        expected=pictures(stem.with_suffix('.encode.log').read_text(),3,False)
        checks=[]
        jobs=[('enc',binary,cmd,False,True)]
        for version in ('release_pair_v10','release_v9','release_v7'):
            dec=args.runs/version/'DecoderApp'
            jobs.append((version,dec,[dec,'-b',stream,'-dph','1','-o',''],True,version=='release_pair_v10'))
        for label,app,command,dec,exact in jobs:
            log=args.raw/(mode+'_'+label+'.log')
            if not log.is_file():
                temp=log.with_suffix('.partial')
                with temp.open('w') as file:
                    subprocess.run(command,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env=env,stdout=file,
                                   stderr=subprocess.STDOUT,check=True)
                temp.rename(log)
            text=log.read_text()
            if (pictures(text,3,dec)!=expected or f'TS_FIXED_PREDICTOR={mode};' not in text
                    or (exact and 'TS R8 pair-exact=1;' not in text) or sha(stream)!=row['stream_sha']):
                raise ValueError(f'direct parent bitstream, reconstruction or profile {log}')
            checks.append(dict(role=label,sha256=sha(app),log_sha256=sha(log)))
        results.append(dict(sequence=seq,qp=qp,mode=mode,original=str(stem),matched_stream_sha256=sha(stream),
                            matched_original_pocs=3,decoder_cross_checks=3,programs=checks))
    with args.out.open('x') as file:
        json.dump(results,file,indent=2)
        file.write('\n')

if __name__=='__main__':
    main()
