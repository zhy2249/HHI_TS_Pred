#!/usr/bin/env python3
"""Re-code all entropy bins of a decoded anchor, with exact native arithmetic and an SPS selector."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess

from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import read_arm, publish, write_csv
from ts_r20_window import sha
from ts_r23_projection import source_text


def build_probe(build,work,ordinary=False,extra_objects=(),compact=False,account=False):
    lib=ROOT/'source/Lib/DecoderLib'
    from ts_temporal_probe_source import current_cpp
    src=current_cpp((lib/'BinDecoder.cpp').read_text())
    def at(old,new):
        nonlocal src
        if src.count(old)!=1:raise ValueError(f'native arithmetic hook moved: {old}')
        src=src.replace(old,new)
    at('void BinDecoderBase::start()\n{',f'#include "{ROOT}/scripts/ts_wire_trace.h"\nvoid BinDecoderBase::start()\n{{\n  TsWire::trace.start(*m_bitstream);')
    at('void BinDecoderBase::finish()\n{','void BinDecoderBase::finish()\n{\n  TsWire::trace.finish(*m_bitstream);')
    at('  if (tsAudit) { tsAudit->ep(bin,1); }','  TsWire::trace.ep(bin,1);\n  if (tsAudit) { tsAudit->ep(bin,1); }')
    at('    if (tsAudit) { tsAudit->ep(value,numBins); }','    TsWire::trace.ep(value,numBins);\n    if (tsAudit) { tsAudit->ep(value,numBins); }')
    at('  if (tsAudit) { tsAudit->ep(bins,numBins); }','  TsWire::trace.ep(bins,numBins);\n  if (tsAudit) { tsAudit->ep(bins,numBins); }')
    a=src.index('unsigned BinDecoderBase::decodeBinTrm()');b=src.index('void BinDecoderBase::align()',a)
    src=src[:a]+src[a:b].replace('return 1;','TsWire::trace.term(1); return 1;').replace('return 0;','TsWire::trace.term(0); return 0;')+src[b:]
    at('void BinDecoderBase::align()\n{','void BinDecoderBase::align()\n{\n  TsWire::trace.align();')
    at('  if (tsAudit) { tsAudit->bin(ctxId,bin,probModel.estFracBits(bin)); }','  TsWire::trace.regular(ctxId,probModel.state(),bin);\n  if (tsAudit) { tsAudit->bin(ctxId,bin,probModel.estFracBits(bin)); }')
    if ordinary in ('joint_temporal','joint_online','joint_reduced'):
        from ts_r62_zero import instrument as gates
        from ts_r46_boundary import instrument as signs
        defines='#define TS_WIRE_R66 1\n#define TS_R61_WIRE 1\n#define TS_R62_WIRE 1\n#define TS_R65 1\n#define TS_R63 1\n#define TS_R48_WIRE 1\n#define TS_R48_PAIRED 1\n'
        if compact:defines+='#define TS_WIRE_R76 1\n'
        if account:defines+='#define TS_R78_RATE 1\n'
        if ordinary in ('joint_online','joint_reduced'):defines+='#define TS_R68 1\n#define TS_R69_DIRECT 1\n'
        if ordinary=='joint_reduced':defines+='#define TS_R72_RELATIVE 1\n'
        reader=defines+signs('CABACReader',gates('CABACReader',current_cpp((lib/'CABACReader.cpp').read_text()),True))
        src=defines+gates('BinDecoder',src,True)
        k='  TsWire::trace.regular('
        if src.count(k)!=1:raise ValueError('joint native bin hook moved')
        src=src.replace(k,'  TsR61::observed.event(ctxId,probModel,bin);\n'+k)
    elif ordinary=='deferred':
        from ts_r46_boundary import instrument
        reader='#define TS_WIRE_R48 1\n#define TS_R48_WIRE 1\n#define TS_R48_PAIRED 1\n'+instrument('CABACReader',current_cpp((lib/'CABACReader.cpp').read_text()))
        src='#define TS_WIRE_R48 1\n'+src
    elif ordinary=='signamplitude':
        from ts_r45_sign import instrument
        reader='#define TS_WIRE_R45 1\n#define TS_R45_WIRE 1\n'+instrument(current_cpp((lib/'CABACReader.cpp').read_text()),True)
        src='#define TS_WIRE_R45 1\n'+src
    elif ordinary=='axes':
        from ts_r44_axes import instrument
        reader='#define TS_WIRE_R44 1\n#define TS_R44_WIRE 1\n'+instrument(current_cpp((lib/'CABACReader.cpp').read_text()),True)
        src='#define TS_WIRE_R44 1\n'+src
    elif ordinary in ('zero_reference','adaptive_zero','ternary_skip','log_gate','area_gate','online_gate'):
        from ts_r62_zero import instrument
        defines='#define TS_WIRE_R62 1\n#define TS_R62_WIRE 1\n'
        if ordinary=='online_gate':defines+='#define TS_R68 1\n#define TS_R65 1\n#define TS_R63 1\n'
        if ordinary=='area_gate':defines+='#define TS_R67 1\n#define TS_R67_WIRE 1\n'
        if ordinary=='log_gate':defines+='#define TS_R65 1\n#define TS_R63 1\n'
        if ordinary=='adaptive_zero':defines+='#define TS_R63 1\n'
        if ordinary=='ternary_skip':defines+='#define TS_R64 1\n#define TS_R64_WIRE 1\n'
        reader=defines+instrument('CABACReader',current_cpp((lib/'CABACReader.cpp').read_text()),True)
        src=defines+instrument('BinDecoder',src,True)
    elif ordinary=='temporal':
        from ts_r61_reference import instrument
        defines='#define TS_WIRE_R61 1\n#define TS_R61_WIRE 1\n'
        reader=defines+instrument('CABACReader',current_cpp((lib/'CABACReader.cpp').read_text()),True)
        src=defines+instrument('BinDecoder',src,True)
    elif ordinary=='conditional':
        from ts_r42_odds import instrument_bins
        reader=current_cpp((lib/'CABACReader.cpp').read_text())
        src='#define TS_WIRE_R42 1\n#define TS_R42_WIRE 1\n'+instrument_bins(src,True)
    else:
        reader=source_text(True,wire=True)
    if ordinary and ordinary not in ('conditional','axes','signamplitude','deferred','temporal','zero_reference','adaptive_zero','ternary_skip','log_gate','area_gate','online_gate','joint_temporal','joint_online','joint_reduced'):
        if ordinary=='dqhazard':
            from ts_r40_hazard import instrument_reader
            flag,header,namespace='TS_WIRE_R40','ts_r40_probe.h','TsR40'
        elif ordinary=='endpoint':
            from ts_r30_endpoint import instrument_reader
            flag,header,namespace='TS_WIRE_R30','ts_r30_endpoint_probe.h','TsR30'
        elif ordinary=='hurdle':
            from ts_r28_template import instrument_reader
            flag,header,namespace='TS_WIRE_R28','ts_r28_probe.h','TsR28'
        elif ordinary=='scale':
            from ts_r27_scale import instrument_reader
            flag,header,namespace='TS_WIRE_R27','ts_r27_probe.h','TsR27'
        else:
            from ts_r26_last import instrument_reader
            flag,header,namespace='TS_WIRE_R26','ts_r26_last_probe.h','TsR26'
        reader=f'#define {flag} 1\n'+instrument_reader(reader)
        src=f'#define {flag} 1\n#define TS_RD_RECODE 1\n'+src
        needle='void BinDecoderBase::start()\n{'
        src=src.replace(needle,f'#include "{ROOT}/scripts/{header}"\n'+needle+f'\n  {namespace}::observed.reset();')
    flags=(build/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()
    compile=['c++']
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        compile.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(key+' ='))))
    objs=[]
    for name,text in [('Reader',reader),('Bin',src)]:
        path=work/(name+'.cpp');path.write_text(text);obj=work/(name+'.o')
        subprocess.run([*compile,'-I',str(lib),'-c',str(path),'-o',str(obj)],cwd=build,check=True);objs.append(str(obj))
    app=build/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(work/'DecoderApp')
    i=link.index('-o');link[i:i]=[*objs,*map(str,extra_objects)]
    link.insert(link.index('../../../lib/libCommonLib.a'),str(build/'lib/libEncoderLib.a'))
    subprocess.run(link,cwd=app,check=True)


def unescape(ebsp):
    return ebsp.replace(b'\x00\x00\x03', b'\x00\x00')


def escape(rbsp):
    result=bytearray();zeros=0
    for v in rbsp:
        if zeros==2 and v<=3:
            result.append(3);zeros=0
        result.append(v);zeros=zeros+1 if v==0 else 0
    return bytes(result)


def add_flags(rbsp,mask,profile):
    if not mask:return rbsp
    bits=''.join(f'{v:08b}' for v in rbsp)
    stop=bits.rfind('1')
    if stop<1 or bits[stop-1]!='0':raise ValueError('unexpected reference SPS extension')
    flags=(0x20 if mask&1 else 0)+(0x10 if mask&2 else 0)
    payload=''
    if profile.startswith('area_gate_'):
        model={'prior':0,'area':1,'joint':2}[profile[len('area_gate_'):]]
        flags=1;payload=f'{67:08b}{model:02b}{(mask>>2)&3:02b}'
    elif profile in ('joint_temporal','joint_online','joint_reduced','slice_choice','joint_two_reference'):
        if mask&3 or not 0<mask//4<8:raise ValueError('invalid joint temporal encoder mask')
        flags=1;version={'joint_temporal':66,'joint_online':69,'joint_reduced':72,'slice_choice':79,'joint_two_reference':82}[profile];payload=f'{version:08b}{mask//4:03b}'
    elif profile in ('hurdle','endpoint','dqhazard','conditional','axes','signamplitude','deferred','temporal','zero_reference','adaptive_zero','ternary_skip','log_gate','area_gate','online_gate') and mask&12:
        flags|=1
        version={'hurdle':28,'endpoint':30,'dqhazard':40,'conditional':42,'axes':44,'signamplitude':45,'deferred':48,'temporal':61,'zero_reference':62,'adaptive_zero':63,'ternary_skip':64,'log_gate':65,'area_gate':67,'online_gate':68}[profile]
        payload=f'{version:08b}{(mask>>2)&3:02b}'
    elif profile=='scale':flags+=(0x04 if mask&4 else 0)+(0x02 if mask&8 else 0)
    elif mask&4:flags+=0x08
    bits=bits[:stop-1]+'1'+f'{flags:08b}'+payload+'1'
    bits+='0'*(-len(bits)%8)
    return int(bits,2).to_bytes(len(bits)//8,'big')


def repack(raw,segments,mask,profile='last',picture_detail=None):
    # Preserve every original start code and non-VCL NAL. Each studied LBeu slice has one substream.
    parts=re.split(b'(\x00\x00(?:\x00)?\x01)',raw);count=sps=pending=0
    for i in range(2,len(parts),2):
        n=parts[i];h=n[0];nh=1+(h&1)
        typ=((h>>7)<<4)+(h&8)+(((n[1]>>1)&1)<<2 if h&1 else 0)+((h>>1)&3)
        if typ!=17 and typ not in (8,9,10,11,24,25,26,27):continue
        rbsp=unescape(n[nh:])
        if typ==17:
            payload=add_flags(rbsp,mask,profile);sps+=1
        else:
            a,b=segments[count];count+=1
            if not rbsp.endswith(a):raise ValueError(f'slice {count} lacks verified tail; requires entry-point rewriting')
            payload=rbsp[:-len(a)]+b
        if escape(rbsp)!=n[nh:]:raise ValueError('noncanonical NAL escape layout')
        parts[i]=n[:nh]+escape(payload)
        delta=8*(len(parts[i])-len(n))
        if typ==17:pending+=delta
        else:
            if picture_detail is not None:picture_detail.append((delta,pending))
            pending=0
    if count!=len(segments) or not sps:raise ValueError('slice/SPS count mismatch')
    return b''.join(parts)


def run_case(work,out,case,decoder,policies=(0,1,2,3),profile='last',reference=None,mirror=None,validate_masks=None):
    ref,anchor=reference if reference is not None else read_arm(case.resolve(),'reference');sig=ref['signature']
    program=mirror if mirror is not None else work/'DecoderApp'
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    outputs=work/case.name;outputs.mkdir(exist_ok=True)
    log=outputs/'read.log';events=outputs/'trace.log'
    with log.open('w') as f,events.open('w') as e:
        subprocess.run([str(program),'-b',str(anchor/'stream.bin')],env=dict(env,TS_WIRE_DIR=str(outputs)),
                       stdout=f,stderr=e,check=True)
    frames=int(sig['frames'])
    pics,rd=check_log(anchor/'encode.log',frames,False,False)
    if pics!=check_log(log,frames,True,True)[0]:raise ValueError('anchor readback')
    records=[list(map(int,l.split()[1:])) for l in events.read_text().splitlines() if l.startswith('WIRE_SEG ')]
    if len(records)!=frames:raise ValueError(f'{len(records)} entropy segments for {frames} frames')
    raw=(anchor/'stream.bin').read_bytes();rows=[]
    for arm,mask in enumerate(policies):
        segs=[]
        for count,(i,offset,n,regular,ep,changed,*lengths) in enumerate(records):
            a=(outputs/f'segment_{i:06}_m0.bin').read_bytes();b=(outputs/f'segment_{i:06}_m{mask}.bin').read_bytes()
            if i!=count or len(a)!=n or len(b)!=lengths[arm]:raise ValueError('stale substream')
            segs.append((a,b))
        detail=[]
        stream=repack(raw,segs,mask,profile,detail)
        if sum(a+b for a,b in detail)!=8*(len(stream)-len(raw)) or len(detail)!=len(rd):
            raise ValueError('access-unit accounting mismatch')
        write_csv(outputs/f'm{mask}_picture_bits.csv',[dict(poc=i,anchor_bits=int(rd[i][0]),vcl_delta=v,sps_delta=h,
                  test_bits=int(rd[i][0])+v+h) for i,(v,h) in zip(rd,detail)])
        if mask==0 and stream!=raw:raise ValueError('whole anchor failed bit-exact replay')
        streamfile=outputs/f'wire_m{mask}.bin';streamfile.write_bytes(stream)
        decoded=False
        if decoder and (validate_masks is None or mask in validate_masks):
            dst=outputs/f'm{mask}.decode.log'
            with dst.open('w') as f:
                subprocess.run([str(decoder),'-b',str(streamfile)],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
            if pics!=check_log(dst,frames,True,True)[0]:raise ValueError(f'mask {mask}: reconstruction changed')
            decoded=True
        picture_bits=sum(int(x[0]) for x in rd.values())
        delta=8*(len(stream)-len(raw))
        rows.append(dict(sequence=sig['sequence'],start=sig['start'],qp=sig['qp'],mask=mask,
                    segments=len(records),changed_offers=sum(r[5] for r in records),raw_cabac_delta=8*sum(len(b)-len(a) for a,b in segs),
                    file_delta_bits=delta,anchor_picture_bits=picture_bits,pct_of_picture_bits=100*delta/picture_bits,
                    stream_sha=hashlib.sha256(stream).hexdigest(),decoded_pics=frames if decoded else 0))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases',nargs='+',type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--decoder',type=Path)
    args=p.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True)
    build_probe(args.build.resolve(),w);rows=[]
    for case in args.cases:rows.extend(run_case(w,args.out,case,args.decoder.resolve() if args.decoder else None))
    args.out.mkdir(parents=True,exist_ok=True);write_csv(args.out/'wire.csv',rows)
    src={n:sha(w/n) for n in ('Reader.cpp','Bin.cpp','DecoderApp')}
    if args.decoder:src['production_decoder']=sha(args.decoder)
    publish(args.out/'wire_identity.json',json.dumps(src,indent=2)+'\n')


if __name__=='__main__':main()
