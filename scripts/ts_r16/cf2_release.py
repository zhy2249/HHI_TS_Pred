"""Check both cross-decoder directions, compiler switches and integer bounds for the encoder-only CF2 variant."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from cf2_verify import frozen_header
from pps12_full import decode_checked
from results import ROOT, sha

SUFFIX_SOURCE = '1b23300b633dcb4ddcbfcd26dc3fe64ae0481be4'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--suffix',action='store_true',help='check the independent early full-pass price correction')
    args=p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    args.runs=args.runs.resolve()
    with (args.panel/'rd_points.csv').open() as f:
        points=list(csv.DictReader(f))
    variant='suffix_cf2' if args.suffix else 'cf2'
    if {r['mode'] for r in points}!={'current','current_'+variant,'r8_minimax','r8_minimax_'+variant}:
        raise ValueError('requires the complete four-arm test')
    decoders={
        'current':ROOT.parent/'HHI_TS_pred/build/anchor-sync-20261201/ts/bin/DecoderApp',
        'r8_minimax':args.runs/'release_v7/DecoderApp',
        variant:args.runs/('release_suffix_v12' if args.suffix else 'release_cf2_v11')/'DecoderApp'}
    identities={k:sha(v) for k,v in decoders.items()}
    checked=[]
    for row in points:
        m,seq,qp,n=row['mode'],row['sequence'],row['qp'],int(row['frames'])
        if row['status']!='measured' or int(row['md5_pocs'])!=n:
            raise ValueError('incomplete original point')
        runtime=m.removesuffix('_'+variant)
        fresh=runtime!=m
        if fresh and row['decoder_sha']!=identities[variant]:
            raise ValueError('wrong original CF2 decoder')
        version=runtime if fresh else variant
        log=args.raw/f'{m}_{seq}_Q{qp}.log'
        decode_checked(row,decoders[version],runtime,{},log,args.runs)
        checked.append(dict(mode=m,sequence=seq,qp=int(qp),pocs=n,stream_sha256=row['stream_sha'],
                            cross_decoder_sha256=identities[version],log_sha256=sha(log)))
    flags=[]
    header=frozen_header(SUFFIX_SOURCE) if args.suffix else frozen_header()
    with TemporaryDirectory() as tmp:
        include=Path(tmp)
        (include/'TsR16QuantBudget.h').write_bytes(header)
        tests=[(None,1,None,True),(0,0,None,True),(0,1,None,True),(1,1,None,True),(1,0,None,False),(2,1,None,False)]
        if args.suffix:
            tests.extend([(1,1,1,True),(1,0,1,False),(1,1,2,False)])
        macro='JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2' if args.suffix else 'JVET_BJUT_TS_R16_RDOQ_CF2'
        for flag,master,other,valid in tests:
            cmd=['c++','-std=c++17','-x','c++','-fsyntax-only','-I',include,
                 f'-DJVET_BJUT_TS_FIXED_PREDICTOR={master}']
            if flag is not None:
                cmd.append(f'-D{macro}={flag}')
            if other is not None:
                cmd.append(f'-DJVET_BJUT_TS_R16_RDOQ_CF2={other}')
            r=subprocess.run(cmd+['-'],input='#include "TsR16QuantBudget.h"\n',capture_output=True,text=True)
            if (r.returncode==0)!=valid or (not valid and 'R16' not in r.stderr):
                raise ValueError('unexpected compiler switch behavior')
            flags.append(dict(suffix_cf2=flag,cf2=other,master=master,accepted=valid) if args.suffix
                         else dict(cf2=flag,master=master,accepted=valid))
    lean=ROOT/'lean'
    env={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    module='SuffixPrice' if args.suffix else 'CertifiedCF2'
    subprocess.run(['lake','build','TSPred.'+module],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker','TSPred.'+module],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as tmp:
        audit=Path(tmp)/'Axioms.lean'
        names=(['winner_charge','charged_as_original','actual_cf2','threshold_fits'] if args.suffix
               else ['debit_bound','accepted_integer','group_bounds','machine_bounds'])
        audit.write_text('import TSPred.'+module+'\n'+''.join('#print axioms TSPred.R16.'+module+'.'+n+'\n' for n in names))
        proofs=subprocess.check_output(['lake','env','lean',audit],cwd=lean,env=env,text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if not used <= {'propext','Quot.sound','Classical.choice'} or any('.'+n not in proofs for n in names):
            raise ValueError('unexpected axiom dependency')
    with args.out.open('x') as f:
        json.dump(dict(cross_decoded_pocs=sum(r['pocs'] for r in checked),decoder_sha256=identities,
            header_sha256=hashlib.sha256(header).hexdigest(),switches=flags,
            proofs=proofs.splitlines(),streams=checked),f,indent=2)
        f.write('\n')


if __name__=='__main__':
    main()
