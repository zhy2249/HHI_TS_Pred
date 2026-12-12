#!/usr/bin/env python3
"""Transcode the same normal R69 symbols at two actual arithmetic partitions and read both outputs normally."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_r76_prefix import VCL
from ts_r79_choice import split_file,type_of
from ts_r80_rank import insert_once
from ts_r82_target import inputs
from ts_wire_replay import add_flags,escape,unescape


def mirror(w):
    base=ROOT/'runs/ts_r77/sealed_temporal_only';source=base/'source-tree/source/Lib';build=base/'build'
    seal=json.loads((base/'ok.json').read_text())
    if seal['inputs']['revision']!='ea60e53919638d69e015811c2a4af618e0dccb41':raise ValueError('wrong R69 comparison base')
    w.mkdir(parents=True,exist_ok=True)
    common=source/'CommonLib';lib=source/'DecoderLib'
    include='#define TS_WIRE_R76 1\n#include "'+str(ROOT/'scripts/ts_wire_trace.h')+'"\n'
    temporal=(common/'TsTemporal.h').read_text()
    temporal=re.sub(r'^#include "(\w+.h)"',r'#include "CommonLib/\1"',temporal,flags=re.M)
    temporal=insert_once(temporal,'#include <cstdlib>','#include <cstdlib>\n'+include)
    hook='#if JVET_BJUT_TS_R69\ntemplate<class F> inline unsigned onlineSkip'
    temporal=insert_once(temporal,hook,'#include "'+str(ROOT/'scripts/ts_r82_wire_offer.h')+'"\n'+hook)
    gate='  gateOverride=TsTemporalOnline::combine(reference,learned,state.skipOuter)+1;'
    temporal=insert_once(temporal,gate,gate+'\n  supportPrice.before(id,gateOverride-1,region);')
    later='  if(band<5)state.evidence[0][band]='
    temporal=insert_once(temporal,later,'  supportPrice.after(value);\n'+later)
    header=w/'Temporal.h';publish(header,temporal)
    reader=insert_once((lib/'CABACReader.cpp').read_text(),'#include "CommonLib/TsTemporal.h"',f'#include "{header}"')
    src=(lib/'BinDecoder.cpp').read_text()
    for old,new in [
        ('void BinDecoderBase::start()\n{',include+'\nvoid BinDecoderBase::start()\n{\n  TsWire::trace.start(*m_bitstream);'),
        ('void BinDecoderBase::finish()\n{','void BinDecoderBase::finish()\n{\n  TsWire::trace.finish(*m_bitstream);'),
        ('  if (tsAudit) { tsAudit->ep(bin,1); }','  TsWire::trace.ep(bin,1);\n  if (tsAudit) { tsAudit->ep(bin,1); }'),
        ('    if (tsAudit) { tsAudit->ep(value,numBins); }','    TsWire::trace.ep(value,numBins);\n    if (tsAudit) { tsAudit->ep(value,numBins); }'),
        ('  if (tsAudit) { tsAudit->ep(bins,numBins); }','  TsWire::trace.ep(bins,numBins);\n  if (tsAudit) { tsAudit->ep(bins,numBins); }'),
        ('void BinDecoderBase::align()\n{','void BinDecoderBase::align()\n{\n  TsWire::trace.align();')]:
        src=insert_once(src,old,new)
    first=src.index('unsigned BinDecoderBase::decodeBinTrm()');end=src.index('void BinDecoderBase::align()',first)
    src=src[:first]+src[first:end].replace('return 1;','TsWire::trace.term(1); return 1;').replace('return 0;','TsWire::trace.term(0); return 0;')+src[end:]
    hook='  if (tsAudit) { tsAudit->bin(ctxId,bin,probModel.estFracBits(bin)); }'
    mirror_call='''  {
    const auto *slots=TsTemporal::coefficientSlots;
    const unsigned saved=TsTemporal::gateOverride;
    TsTemporal::coefficientSlots=nullptr; TsTemporal::gateOverride=0;
    TsWire::trace.regular(ctxId,64*row+32,bin);
    TsTemporal::coefficientSlots=slots; TsTemporal::gateOverride=saved;
  }
'''
    src=insert_once(src,hook,mirror_call+hook)
    files=[(w/'Reader.cpp',reader),(w/'Bin.cpp',src)]
    for p,text in files:publish(p,text)
    exe=w/'DecoderApp';done=w/'build.json'
    if not done.is_file():
        flags=(build/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines();cmd=['c++']
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
            cmd+=shlex.split(next(v.split('=',1)[1] for v in flags if v.startswith(k+' =')))
        objects=[]
        for path,_ in files:
            obj=path.with_suffix('.o');subprocess.run([*cmd,'-I',str(lib),'-c',str(path),'-o',str(obj)],cwd=build,check=True);objects.append(str(obj))
        app=build/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
        i=link.index('-o');link[i+1]=str(exe);link[i:i]=objects
        link.insert(link.index('../../../lib/libCommonLib.a'),str(build/'lib/libEncoderLib.a'))
        subprocess.run(link,cwd=app,check=True)
    signature=dict(program=sha(exe),sealed_base=sha(base/'ok.json'),inputs={p.name:sha(p) for p in
        [header,*(f for f,_ in files),ROOT/'scripts/ts_r82_wire_offer.h',ROOT/'scripts/ts_wire_trace.h']})
    publish(done,json.dumps(signature,indent=2)+'\n');return exe


def assemble(original,baseline,directory,frames):
    prefix,initial=split_file(original);lead,nals=split_file(baseline)
    if prefix!=lead or len(initial)!=len(nals):raise ValueError('normal R69 NAL layout changed')
    new=bytearray(lead);poc=0;seen_sps=0;pending=[0,0];lengths=[]
    for (start,base),(oldstart,old) in zip(nals,initial):
        typ,hs=type_of(base)
        if start!=oldstart or (typ,hs)!=type_of(old) or old[:hs]!=base[:hs]:raise ValueError('different native NAL headers')
        rate=unescape(base[hs:]);changed=base
        if typ==17:
            original_sps=unescape(old[hs:])
            if add_flags(original_sps,28,'joint_online')!=rate:raise ValueError('source SPS is not registered R69 mode 7')
            changed=base[:hs]+escape(add_flags(original_sps,28,'joint_two_reference'))
            seen_sps+=1;pending[0]+=8*(len(base)-len(old));pending[1]+=8*(len(changed)-len(base))
        elif typ in VCL:
            pre=(directory/f'segment_{poc:06}_m0.bin').read_bytes();alt=(directory/f'segment_{poc:06}_m28.bin').read_bytes()
            if not pre or not rate.endswith(pre):raise ValueError('normal slice failed the arithmetic-tail identity')
            changed=base[:hs]+escape(rate[:-len(pre)]+alt)
            lengths.append((8*(len(base)-len(old))+pending[0],8*(len(changed)-len(base))+pending[1]));pending=[0,0];poc+=1
        elif base!=old:raise ValueError('unexpected bytes outside coded payload and SPS')
        new+=start+changed
    if not seen_sps or frames!=poc or any(pending):raise ValueError('missing a registered native picture')
    return bytes(new),lengths


def collect(name,w,exe):
    anchor,base,frames,ref=inputs(name);dest=w/name;dest.mkdir(exist_ok=True);ok=dest/'wire.json'
    signature=dict(input=ref,original=sha(anchor/'stream.bin'),r69=sha(base),mirror=sha(exe))
    if ok.is_file():
        m=json.loads(ok.read_text())
        if signature!=m['inputs'] or any(sha(dest/k)!=v for k,v in m['files'].items()):raise ValueError('signed R82 source or output changed')
        return m
    directory=Path(tempfile.mkdtemp(prefix='entropy_',dir=dest));log=directory/'r69.log';note=directory/'trace.log'
    with log.open('xb') as dst,note.open('xb') as err:
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))}
        subprocess.run([str(exe),'-b',str(base)],stdout=dst,stderr=err,env=dict(env,TS_WIRE_DIR=str(directory)),check=True)
    md,rd=check_log(anchor/'encode.log',frames,False,False)
    if check_log(log,frames,True,False)[0]!=md:raise ValueError('normal R69 arithmetic source reconstruction differs')
    rows=[list(map(int,l.split()[1:])) for l in note.read_text().splitlines() if l.startswith('R82_PAID ')]
    if len(rows)!=1:raise ValueError('missing actual R69/R82 price totals')
    gates,eligible,changed,frac=rows[0]
    raw,price=assemble(anchor/'stream.bin',base,directory,frames)
    stream=directory/'r82.bin';stream.write_bytes(raw);pics=[]
    for i,(r69,ext) in enumerate(price):
        r0=int(rd[i][0]);pics.append(dict(poc=i,anchor_bits=r0,r69_bits=r0+r69,r82_bits=r0+r69+ext,increment_bits=ext,xY=rd[i][1],xU=rd[i][2],xV=rd[i][3]))
    write_csv(directory/'pictures.csv',pics);total=sum(r['anchor_bits'] for r in pics);diff=sum(r['increment_bits'] for r in pics)
    if diff!=8*(len(raw)-base.stat().st_size):raise ValueError('whole file change differs from charged per-picture changes')
    included=[stream,log,note,directory/'pictures.csv']
    sync_files(included);m=dict(inputs=signature,name=name,frames=frames,anchor_bits=total,r69_delta_bits=sum(x[0] for x in price),
        r82_minus_r69_bits=diff,r82_total_delta_bits=diff+sum(x[0] for x in price),integer_frac_delta=frac,
        eligible=eligible,changed=changed,gates=gates,active_stream=str(stream.relative_to(dest)),pixels_checked=frames,
        files={str(p.relative_to(dest)):sha(p) for p in included})
    publish(ok,json.dumps(m,indent=2)+'\n');return m


def receive(name,w,seal):
    anchor,base,frames,ref=inputs(name);d=w/name;m=json.loads((d/'wire.json').read_text());stream=d/m['active_stream']
    if any(sha(d/k)!=s for k,s in m['files'].items()) or m['inputs']['input']!=ref or m['inputs']['r69']!=sha(base):raise ValueError('different R82 receive source')
    registry=json.loads((seal/'ok.json').read_text());dec=seal/'programs/DecoderApp'
    if registry['programs']['DecoderApp']!=sha(dec) or '-DJVET_BJUT_TS_R82=1' not in registry['inputs']['compiler_features']:
        raise ValueError('wrong R82 receiving binary')
    ok=d/'received.json';log=d/'r82_decode.log';sig=dict(wire=sha(d/'wire.json'),receiver=sha(dec))
    if not ok.exists():
        with log.open('wb') as f:
            subprocess.run([str(dec),'-b',str(stream)],stdout=f,stderr=subprocess.STDOUT,check=True,
                           env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))})
        if check_log(log,frames,True,True)[0]!=check_log(anchor/'encode.log',frames,False,False)[0]:raise ValueError('normal R82 reconstruction differs')
        sync_files([log]);publish(ok,json.dumps(dict(signature=sig,decoded_pictures=frames,decode_log=sha(log)),indent=2)+'\n')
    signed=json.loads(ok.read_text())
    if signed['signature']!=sig or sha(log)!=signed['decode_log']:raise ValueError('changed normal receiver result')
    return m


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('wire','receive'));p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--targets',type=Path,nargs='+',required=True);p.add_argument('--seal',type=Path,default=ROOT/'runs/ts_r82/sealed_native')
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    prices={r['name']:r for dr in a.targets for r in csv.DictReader((dr/'points.csv').open())}
    exe=mirror(w/'arithmetic') if a.action=='wire' else None
    table=[];ids=[]
    for n in a.names:
        m=collect(n,w,exe) if exe else receive(n,w,a.seal.resolve())
        if m['integer_frac_delta']!=round(float(prices[n]['two_history_delta_bits'])*32768) or m['eligible']!=int(prices[n]['eligible']):
            raise ValueError('actual native arithmetic choices do not reproduce the independent fractional model')
        table.append({k:m[k] for k in ('name','frames','anchor_bits','r69_delta_bits','r82_minus_r69_bits','r82_total_delta_bits','integer_frac_delta','eligible','changed','gates')})
        ids.append(dict(name=n,wire=sha(w/n/'wire.json'),independent_receiver=sha(w/n/'received.json') if not exe else None))
    write_csv(out/'wire.csv',table);publish(out/'identity.json',json.dumps(dict(stage=a.action,points=ids,full_points=0),indent=2)+'\n')


if __name__=='__main__':
    main()
