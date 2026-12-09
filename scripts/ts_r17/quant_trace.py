"""Validate TS-RDOQ integer prices and ordered choices on one 32-picture interval per joint method."""
import argparse
import json
import os
from pathlib import Path
import subprocess

from native import ROOT,RAW,sha
from compile_unit import relink
from results import pictures,picture_rd,write_csv
from verify import ENV,LEAN,verify_theorems
from window_batch import WINDOWS,release_file
from window_results import actual

QUANT=Path('source/Lib/CommonLib/QuantRDOQ.cpp')
METHODS=('r17_prefix','r17_price')


def build(args):
    args.probe.mkdir(parents=True,exist_ok=False)
    src=json.loads(release_file('r17_price').read_text())['source']
    text=subprocess.check_output(['git','show',f'{src}:{QUANT}'],cwd=ROOT,text=True)
    hook=Path(__file__).with_name('quant_probe.h').resolve()
    code=Path(__file__).with_name('quant_site.inc')
    head='void QuantRDOQ::xRateDistOptQuantTS('
    mark='                                    action.predictor,action.protect,multiAction);'
    if text.count(head)!=1 or text.count(mark)!=1:raise ValueError('wrong quantization hook')
    generated=args.probe/QUANT.name
    text=text.replace(head,f'#include "{hook}"\n'+head).replace(mark,mark+'\n'+code.read_text())
    generated.write_text(f'#line 1 "{ROOT/QUANT}"\n'+text)
    relink(args.build.resolve(),args.probe,ROOT/QUANT,generated,['EncoderApp'])
    info=dict(source=src,unit=sha(generated),header=sha(hook),instrumentation=sha(code),encoder=sha(args.probe/'EncoderApp'))
    (args.probe/'build.json').write_text(json.dumps(info,indent=2)+'\n')


def original(args,mode):
    spec=json.loads(WINDOWS.read_text())
    window=next(w for w in spec['panels'] if w['sequence']=='BasketballPass' and w['start']==96)
    release=json.loads(release_file(mode).read_text())
    r,_=actual(RAW,mode,window,27,spec,release,{})
    stem=RAW/r['result']
    return r,stem


def validated(args,mode):
    row,src=original(args,mode)
    manifest=json.loads((args.probe/'build.json').read_text())
    if manifest['encoder']!=sha(args.probe/'EncoderApp'):raise ValueError('wrong quantizer observer')
    base=args.raw/mode
    log=base.with_suffix('.log')
    bitstream=base.with_suffix('.bin')
    if not log.is_file() and args.action=='run':
        args.raw.mkdir(exist_ok=True,parents=True)
        if bitstream.exists():raise FileExistsError(bitstream)
        command=json.loads(src.with_suffix('.done.json').read_text())['command']
        command[0]=str(args.probe/'EncoderApp')
        command[command.index('-b')+1]=str(bitstream.resolve())
        with log.open('x') as f:
            subprocess.run(command,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env={**os.environ,'TS_FIXED_PREDICTOR':mode},
                           check=True,stdout=f,stderr=subprocess.STDOUT)
    reference=src.with_suffix('.encode.log')
    text=log.read_text()
    if (sha(bitstream)!=row['stream_sha'] or picture_rd(log)!=picture_rd(reference)
            or pictures(text,32,False)!=pictures(reference.read_text(),32,False)
            or f'TS_FIXED_PREDICTOR={mode};' not in text):
        raise ValueError('quantizer observer altered the official stream or reconstructed frames')
    return text,dict(mode=mode,nominal_qp=27,start=96,frames=32,stream=sha(bitstream),trace=sha(log))


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    names=['same_levels','rate_identity','local_minimum','bypass_identity']
    proofs=verify_theorems('TSPred.BinaryPrice','TSPred.R17.BinaryPrice',names)
    totals,points,selection=[],[],[]
    for mode in METHODS:
        lines,point=validated(args,mode)
        records=[];exchanged=0;components=set()
        for line in lines.splitlines():
            if line.startswith('@R17Q '):
                v=line.split()[1:]
                if int(v[0])!=int(mode=='r17_price'):raise ValueError('wrong trial role')
                exchanged+=v[14:16]!=v[16:18]
                records.append(' '.join(v))
            elif line.startswith('@R17QC '):
                c,n,a,nz,changed=map(int,line.split()[1:])
                if c in components or not (0<=changed<=a<=n and changed<=nz<=n):raise ValueError('invalid population')
                components.add(c)
                totals.append(dict(mode=mode,component=c,priced_positions=n,exchanged=a,
                                   chosen_nonzero=nz,chosen_nonzero_exchanged=changed))
        if components!={0,1,2} or not exchanged:raise ValueError('missing real price intervention')
        command=['lake','env','lean','--run','CheckBinaryPrice.lean']
        tested=subprocess.run(command,cwd=LEAN,env=ENV,input='\n'.join(records)+'\n',text=True,capture_output=True)
        if tested.returncode or tested.stdout.strip()!=f'PASS choices={len(records)} exchanged={exchanged}':
            raise ValueError(tested.stdout+tested.stderr)
        bad=records[0].split();bad[16]=str(int(bad[16])^1)
        rejected=subprocess.run(command,cwd=LEAN,env=ENV,input=' '.join(bad)+'\n',text=True,capture_output=True)
        if rejected.returncode==0 or 'native Q15 label' not in rejected.stderr:raise ValueError('corrupt price accepted')
        points.append(dict(**point,checked=tested.stdout.strip(),incorrect_price='rejected'))
        selection.extend(dict(mode=mode,state=row) for row in records)
    args.out.mkdir(parents=True)
    write_csv(args.out/'population.csv',totals)
    write_csv(args.out/'sample.csv',selection)
    data=dict(probe=json.loads((args.probe/'build.json').read_text()),points=points,proofs=proofs)
    (args.out/'identity.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','run','report'))
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_r17_v2')
    p.add_argument('--probe',type=Path,default=RAW/'quant_observer')
    p.add_argument('--raw',type=Path,default=RAW/'quant_traces')
    p.add_argument('--out',type=Path,default=WINDOWS.parent/'quant')
    p.add_argument('--mode',choices=METHODS)
    args=p.parse_args()
    args.probe=args.probe.resolve()
    if args.action=='build':build(args)
    elif args.action=='report':report(args)
    elif args.mode:validated(args,args.mode)
    else:p.error('select one of the two registered joint encodes')
