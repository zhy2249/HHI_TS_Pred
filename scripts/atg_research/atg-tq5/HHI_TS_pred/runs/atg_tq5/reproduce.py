#!/usr/bin/env python3
"""Run one native test, using one of the two three-frame experiments and your own media."""
from pathlib import Path
import csv, sys, argparse, hashlib, subprocess, re, json
P=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def go():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--hhi',required=True,type=Path,help='compiled project with ATG=3 and TQ5 set to --mode')
    cli.add_argument('--input',required=True,type=Path,help='matching unmodified 8-bit 4:2:0 raw file')
    cli.add_argument('--sequence',choices=['RaceHorsesC','FourPeople'],required=True)
    cli.add_argument('--mode',choices=[3,5],type=int,required=True)
    cli.add_argument('--qp',type=int,required=True,choices=(22,27,32,37))
    cli.add_argument('--output',type=Path,required=True,help='new directory only')
    cli.add_argument('--decode-only',action='store_true',help='verify a supplied stream rather than encode')
    cli.add_argument('--stream',type=Path,help='bitstream for --decode-only')
    args=cli.parse_args()
    d=args.output.resolve();base=args.hhi.resolve();name=args.sequence
    if args.decode_only != bool(args.stream):cli.error('pass both --decode-only and --stream, or neither')
    (w,h,start)=(832,480,160)if name=='RaceHorsesC'else(1280,720,448)
    key=f'lowdelay_{name}_s{start}_f3_q{args.qp}'
    def rows(f):
        with (P/'data'/f).open()as fp:return list(csv.DictReader(fp))
    cond=next(q for q in rows('anchor.csv')if q['key']==key)
    rec=next(q for q in rows('ablation_signals.csv')if q['key']==key and q['method']==f'J3-Add+F{args.mode}')
    with args.input.open('rb')as fp:
        size=w*h*3//2;fp.seek(size*start)
        if hashlib.sha256(fp.read(size*3)).hexdigest()!=cond['raw']:raise ValueError('source segment mismatch')
    cfg=base/'cfg/encoder_lowdelay_nx2High.cfg';seq=base/f'cfg/per-sequence/{name}.cfg'
    if sha(cfg)!=cond['config']or sha(seq)!=cond['sequence']:raise ValueError('configuration mismatch')
    td=(base/'source/Lib/CommonLib/TypeDef.h').read_text()
    for macro,value in [('JVET_BJUT_ATG_E10',3),('JVET_BJUT_TQ5',args.mode),('CABAC_RETRAINED_INIT',1)]:
        if not re.search(r'^#define\s+'+macro+r'\s+'+str(value)+r'\s*$',td,re.M):raise ValueError(macro)
    d.mkdir(parents=True,exist_ok=False)
    stream=args.stream.resolve() if args.stream else d/'out.bin'
    def call(program,opts):
        command=[str(base/'bin/release'/program),*map(str,opts)]
        (d/(program+'.json')).write_text(json.dumps(command,indent=2))
        output=d/(program+'.log')
        with output.open('w')as f:subprocess.run(command,stdout=f,stderr=f,cwd=d,check=True)
        text=output.read_text()
        if 'identity=0xD5%d3'%args.mode not in text:raise RuntimeError('wrong program profile')
        return text
    if not args.decode_only:
        call('EncoderApp',['-c',cfg,'-c',seq,'-i',args.input.resolve(),'-fs',start,'-f',3,'-q',args.qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--OutputBitDepth=10','--SEIDecodedPictureHash=1','-o','enc.yuv','-b',stream])
    log=call('DecoderApp',['-b',stream,'-o','dec.yuv','--OutputBitDepth=10','--SEIDecodedPictureHash=1'])
    image=d/'dec.yuv'
    if log.count('(OK)')!=3 or image.stat().st_size!=3*w*h*3:raise RuntimeError('frame verification failed')
    if not args.decode_only and sha(image)!=sha(d/'enc.yuv'):raise RuntimeError('sample mismatch')
    print('3 frames matched. Stream and reconstruction hashes',sha(stream),sha(image))
    if sha(stream)!=rec['stream'] or sha(image)!=rec['output']:raise RuntimeError('different from measured HHI build')
    print('PASS')
if __name__=='__main__':go()
