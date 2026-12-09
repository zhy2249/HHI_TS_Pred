"""Cross-read matched streams with the companion role and check the default-off encoder."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from window_batch import RAW,ROOT,WINDOWS,MODES,PRICE_MODES,PARTITION_MODES,release_file
from window_results import actual
from results import picture_rd,pictures,sha,write_csv
from batch_test import _r17_startup_matches


def programs():
    spec=json.loads(WINDOWS.read_text())
    release=json.loads(release_file('r17_partition').read_text())
    old=Path(spec['anchor_directory'])/'DecoderApp'
    new=RAW/release['directory']/'DecoderApp'
    if sha(old)!=spec['anchor_programs']['DecoderApp'] or sha(new)!=release['binaries']['DecoderApp']:
        raise ValueError('unregistered cross-reader')
    roles={'current':('r17_partition_quant',new)}
    for joint,syntax,quant in (MODES[1:],PRICE_MODES,PARTITION_MODES):
        roles[joint]=(syntax,new)
        roles[syntax]=(joint,new)
        roles[quant]=('current',old)
    return roles


def run_log(cmd,path,mode):
    if path.exists():return
    env=os.environ.copy()
    if mode is None:env.pop('TS_FIXED_PREDICTOR',None)
    else:env['TS_FIXED_PREDICTOR']=mode
    temp=path.with_suffix('.partial')
    with temp.open('x') as log:
        subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env=env,check=True,
                       stdout=log,stderr=subprocess.STDOUT)
    temp.rename(path)


def cross(row,roles,raw):
    m=row['mode']
    mode,decoder=roles[m]
    stem=RAW/row['result']
    stream=stem.with_suffix('.bin')
    encoded=stem.with_suffix('.encode.log')
    if sha(stream)!=row['stream_sha'] or sha(encoded)!=row['encode_log_sha'] or row['status']!='measured':
        raise ValueError(f'changed source {stem}')
    raw.mkdir(parents=True,exist_ok=True)
    log=raw/f"{m}_{row['sequence']}_{row['start']}_q{row['qp']}.log"
    run_log([decoder,'-b',stream,'-dph','1','-o',''],log,mode)
    text=log.read_text()
    if (f'TS_FIXED_PREDICTOR={mode};' not in text or not _r17_startup_matches(text,mode) or
            pictures(text,32,True)!=pictures(encoded.read_text(),32,False)):
        raise ValueError(f'wrong role or mismatching picture {log}')
    return dict(sequence=row['sequence'],start=int(row['start']),qp=int(row['qp']),encoded=m,reader=mode,
                frames=32,stream_sha256=sha(stream),decoder_sha256=sha(decoder),log_sha256=sha(log))


def disabled(args):
    if args.out.exists():raise FileExistsError(args.out)
    spec=json.loads(WINDOWS.read_text())
    case=next(c for c in spec['panels'] if c['sequence']=='BasketballPass' and c['start']==96)
    ref,_=actual(RAW,'current',case,37,spec,None,{})
    stem=RAW/ref['result']
    cmd=json.loads(stem.with_suffix('.done.json').read_text())['command']
    args.raw.mkdir(parents=True,exist_ok=False)
    bitstream=args.raw.resolve()/'off.bin'
    cmd[0]=str(args.build.resolve()/'bin/EncoderApp')
    cmd[cmd.index('-b')+1]=str(bitstream)
    decoder=args.build.resolve()/'bin/DecoderApp'
    enc=args.raw/'off.encode.log'
    dec=args.raw/'off.decode.log'
    run_log(cmd,enc,None)
    run_log([decoder,'-b',bitstream,'-dph','1','-o',''],dec,None)
    reference=stem.with_suffix('.encode.log')
    if (any('TS_FIXED_PREDICTOR=current;' not in p.read_text() for p in (enc,dec)) or
            sha(bitstream)!=ref['stream_sha'] or picture_rd(enc)!=picture_rd(reference) or
            pictures(enc.read_text(),32,False)!=pictures(reference.read_text(),32,False) or
            pictures(dec.read_text(),32,True)!=pictures(reference.read_text(),32,False)):
        raise ValueError('default-off path differs from repaired Current')
    info=dict(mode='default, no override',sequence=case['sequence'],start=case['start'],qp=37,frames=32,
              reference=ref['result'],stream=sha(bitstream),encoder=sha(Path(cmd[0])),decoder=sha(decoder),
              encode_log=sha(enc),decode_log=sha(dec))
    with args.out.open('x') as f:json.dump(info,f,indent=2);f.write('\n')


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    with (args.panel/'rd_points.csv').open() as f:rows=list(csv.DictReader(f))
    keys={(r['sequence'],r['start'],r['qp'],r['mode']) for r in rows}
    if len(keys)!=len(rows) or len(keys)!=16*len({r['mode'] for r in rows}) or not keys:
        raise ValueError('requires complete matched window data')
    roles=programs()
    verified=[cross(r,roles,args.raw) for r in rows]
    with TemporaryDirectory(dir=args.out.parent) as tmp:
        output=Path(tmp)/'cross'
        output.mkdir()
        write_csv(output/'streams.csv',verified)
        info=dict(streams=len(verified),pictures=sum(r['frames'] for r in verified),
                  input_panel=sha(args.panel/'rd_points.csv'))
        (output/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
        output.rename(args.out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('disabled','cross'))
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_r17_off')
    p.add_argument('--panel',type=Path,default=WINDOWS.parent/'complete')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--raw',type=Path,required=True)
    args=p.parse_args()
    (disabled if args.action=='disabled' else report)(args)
