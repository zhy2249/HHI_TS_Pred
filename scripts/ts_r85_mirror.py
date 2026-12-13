#!/usr/bin/env python3
"""Paid R82 to R85 arithmetic replay in native coding order, including SPS, flush and escape bytes."""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT, sha
from ts_r76_prefix import VCL
from ts_r79_choice import split_file, type_of
from ts_r80_rank import insert_once
from ts_r85_fit import data, project, measure, TRAIN
from ts_r85_point import verify, load
from ts_r85_probe import AREA
from ts_wire_replay import escape, unescape


def compile_mirror(path, *, suffix_offer=None, build=None, anchor_patch=None):
    base=build or ROOT/('build/r86' if suffix_offer else 'build/r85-probe')
    path.mkdir(parents=True,exist_ok=True)
    lib=ROOT/'source/Lib'
    src=(lib/'DecoderLib/BinDecoder.cpp').read_text()
    hook='void BinDecoderBase::start()\n{'
    trace='#define TS_WIRE_R76 1\n#define TS_R78_RATE 1\n#include "'+str(ROOT/'scripts/ts_wire_trace.h')+'"\n'
    src=insert_once(src,hook,trace+hook+'\n  TsWire::trace.start(*m_bitstream);')
    for tag,action in [('void BinDecoderBase::finish()\n{','finish(*m_bitstream)'),
                       ('void BinDecoderBase::align()\n{','align()')]:
        src=insert_once(src,tag,tag+'\n  TsWire::trace.'+action+';')
    for args in ['bin,1','value,numBins','bins,numBins']:
        line='if (tsAudit) { tsAudit->ep('+args+'); }'
        src=insert_once(src,line,'TsWire::trace.ep('+args+');\n  '+line)
    lo=src.index('unsigned BinDecoderBase::decodeBinTrm()')
    hi=src.index('void BinDecoderBase::align()',lo)
    trm=src[lo:hi]
    for b in (0,1):
        tag='return '+str(b)+';'
        trm=insert_once(trm,tag,'TsWire::trace.term('+str(b)+'); '+tag)
    src=src[:lo]+trm+src[hi:]
    line='if (tsAudit) { tsAudit->bin(ctxId,bin,probModel.estFracBits(bin)); }'
    live="""
  if (ctxId>=Ctx::SkipFlag.Offset && ctxId<Ctx::SkipFlag.Offset+Ctx::SkipFlag.Size)
  {
    static std::ifstream symbols(std::getenv("HHI_R85_ROWS"));
    unsigned expected, original, actual, chosen;
    CHECK(!(symbols>>expected>>original>>actual>>chosen) || expected!=ctxId || original!=row ||
          actual!=bin || chosen>=512, "independent skip replay differs");
    if(chosen!=row)TsWire::trace.offer(28,ctxId,64*row+32,64*chosen+32);
  }
  TsWire::trace.regular(ctxId,64*row+32,bin);
  """
    if suffix_offer:
        live='TsWire::trace.regular(ctxId,64*row+32,bin);\n  '
    if anchor_patch:
        src,live,extras=anchor_patch(lib,src,trace)
    src=insert_once(src,line,live+line)
    # Original and changed rows have already been selected once. Never
    # apply the decoder's ambient coefficient/gate override a second time.
    enc=(lib/'EncoderLib/BinEncoder.cpp').read_text()
    enc=insert_once(enc,'TsTemporal::arithmeticRow(ctxId,probModel.state_est())','probModel.state_est()')
    flags=(base/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()
    cc=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cc+=shlex.split(next(line.split('=',1)[1] for line in flags if line.startswith(k+' =')))
    objects=[]
    files=[('BinEncoder',enc),('BinDecoder',src)]
    if anchor_patch:
        files.extend(extras)
    if suffix_offer:
        files.append(('CABACReader',suffix_offer((lib/'DecoderLib/CABACReader.cpp').read_text(),trace)))
    for name,source in files:
        cpp=path/(name+'.cpp')
        publish_text(cpp,source)
        obj=cpp.with_suffix('.o')
        flags_used=cc
        if name=='TrQuant':
            common=(base/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text().splitlines()
            flags_used=['c++']
            for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
                flags_used.extend(shlex.split(next(s.split('=',1)[1] for s in common if s.startswith(key+' ='))))
            flags_used+=['-I',str(lib/'CommonLib')]
        subprocess.run([*flags_used,'-I',str(lib/'EncoderLib'),'-c',str(cpp),'-o',str(obj)],cwd=base,check=True)
        objects.append(str(obj))
    exe=path/'DecoderApp'
    app=base/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    i=link.index('-o')
    link[i+1]=str(exe)
    link[i:i]=objects
    subprocess.run(link,cwd=app,check=True)
    files=[exe,*path.glob('*.cpp'),base/'lib/libCommonLib.a',base/'lib/libDecoderLib.a',
           ROOT/'scripts/ts_r78_account.h',ROOT/'scripts/ts_wire_trace.h']
    publish_text(path/'identity.json',json.dumps({str(k):sha(k) for k in files},indent=2)+'\n')


def set_version(rbsp,version):
    if version not in (85,86,87,89,92):
        raise ValueError('unregistered syntax')
    bits=''.join(f'{v:08b}' for v in rbsp)
    end=bits.rfind('1')
    prior={85:82,86:82,87:86,89:87,92:89}[version]
    if bits[end-20:end]!='1'+format(1,'08b')+format(prior,'08b')+'111':
        raise ValueError(f'expected R{prior} SPS with joint mask 7')
    return int(bits[:end-11]+format(version,'08b')+bits[end-3:],2).to_bytes(len(rbsp),'big')


def assemble(stream,tmp,rd,version=85,*,rewrite_sps=None):
    lead,nals=split_file(stream)
    dest=bytearray(lead)
    units=[];sps=0;header=0
    pocs=list(rd)
    measures={}
    for line in (tmp/'trace.log').read_text().splitlines():
        if line.startswith('R78_END '):
            i,arm,written,final,total,initial_log,final_log=map(int,line.split()[1:])
            measures[i,arm]=(written,total*8-written,initial_log-final_log)
    for start,nal in nals:
        typ,h=type_of(nal)
        changed=nal
        if typ==17:
            # None is reserved for a pricing diagnostic; its result must
            # never be distributed as a decodable version of the codec.
            if rewrite_sps:
                changed=nal[:h]+escape(rewrite_sps(unescape(nal[h:])))
            elif version is not None:
                changed=nal[:h]+escape(set_version(unescape(nal[h:]),version))
            sps+=1;header+=8*(len(changed)-len(nal))
        elif typ in VCL:
            i=len(units)
            body=unescape(nal[h:])
            ref,alt=[(tmp/f'segment_{i:06}_m{k}.bin').read_bytes() for k in (0,28)]
            if not ref or not body.endswith(ref) or escape(body)!=nal[h:]:
                raise ValueError('unrecognized arithmetic tail')
            changed=nal[:h]+escape(body[:-len(ref)]+alt)
            v0,a0,d0=measures[i,0];v1,a1,d1=measures[i,28]
            if (v1-v0)+(a1-a0)!=8*(len(alt)-len(ref)):
                raise ValueError('unaligned accounting')
            escape_delta=8*(len(changed)-len(nal)-len(alt)+len(ref))
            units.append(dict(index=i,poc=pocs[i],base_bits=int(rd[pocs[i]][0]),
                              interval_q15=(v1-v0)*32768+d1-d0,renorm=v1-v0,flush=a1-a0,
                              escape=escape_delta,sps=header,total=8*(len(changed)-len(nal))+header))
            header=0
        dest+=start+changed
    if sps<1 or len(units)!=len(rd) or header or sum(x['total'] for x in units)!=8*(len(dest)-stream.stat().st_size):
        raise ValueError('access-unit coverage')
    return bytes(dest),units


def mirror(name,model,exe,work,edge=None):
    m,base=verify(AREA/'points'/name/'r82')
    frames=m['signature']['frames']
    expected,rd=check_log(base/'encode.log',frames,False,True)
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('mirror changed')
    target=work/name
    target.mkdir(exist_ok=True,parents=True)
    inputs=dict(model=sha(model),stream=sha(base/'stream.bin'),mirror=sha(exe),
                observer=sha(AREA/'observed'/name/'ok.json'))
    version=85 if edge is None else 86
    if edge is not None:
        inputs['edge']=edge['identity']
    if (target/'ok.json').is_file():
        if verify(target)[0]['inputs']!=inputs:
            raise ValueError('input conflict')
        return
    model_info=load(model)
    if not model_info['training'] or set(model_info['inputs'])!=set(TRAIN):
        raise ValueError('use frozen masses only')
    mass=model_info['masses']
    _,events=data(AREA/'observed',name)
    choices=[project(mass,e) for e in events] if edge is None else edge['rows']
    if len(choices)!=len(events) or not all(0<=x<512 for x in choices):
        raise ValueError('wrong alternative rows')
    out=Path(tempfile.mkdtemp(prefix='pair_',dir=target))
    with tempfile.TemporaryDirectory(dir=out) as name_tmp:
        tmp=Path(name_tmp)
        with (tmp/'rows.txt').open('x') as f:
            for e,q in zip(events,choices):
                print(e.ctx,e.row,e.bit,q,file=f)
        env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_R','TS_','DMTCP_'))}
        with (out/'r82.log').open('xb') as lg,(tmp/'trace.log').open('xb') as tr:
            subprocess.run([str(exe),'-b',str(base/'stream.bin')],env=dict(env,TS_WIRE_DIR=str(tmp),
                            HHI_R85_ROWS=str(tmp/'rows.txt')),stdout=lg,stderr=tr,check=True,timeout=240)
        if check_log(out/'r82.log',frames,True,True)[0]!=expected:
            raise ValueError('mirror changed R82 decoding')
        payload,units=assemble(base/'stream.bin',tmp,rd,version)
        logs=(tmp/'trace.log').read_text().splitlines()
        rows=[list(map(int,x.split()[1:])) for x in logs if x.startswith('R78_P ')]
        totals=measure(events,mass)
        if edge is not None:
            totals['delta_q15']+=edge['delta_q15']
        for i,unit in enumerate(units):
            prices=[row for row in rows if row[0]==i]
            for k,idx in [('frac_q15',5),('rate_q15',6)]:
                unit[k]=sum((1 if row[1] else -1)*row[idx] for row in prices)
            if unit['interval_q15']!=unit['rate_q15']:
                raise ValueError('arithmetic potential mismatch')
        if (sum(row[3] for row in rows if row[1]==0 and row[2]==5)!=len(events)
                or sum(u['frac_q15'] for u in units)!=totals['delta_q15']):
            raise ValueError('local bin accounting differs')
        (out/f'r{version}.bin').write_bytes(payload)
        write_csv(out/'pictures.csv',units)
        publish_text(out/'trace.log','\n'.join(logs)+'\n')
    files=[out/f for f in ('trace.log','pictures.csv',f'r{version}.bin','r82.log')]
    sync_files(files)
    stats={k:sum(u[k] for u in units) for k in ('frac_q15','interval_q15','renorm','flush','escape','sps','total')}
    rec=dict(attempt=out.name,inputs=inputs,outputs={f.name:sha(f) for f in files},frames=frames,
             bytes=len(payload),delta=stats)
    publish_text(target/'ok.json',json.dumps(rec,indent=2)+'\n')
    print(name,stats,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--programs',type=Path,default=AREA/'mirror')
    p.add_argument('--work',type=Path,default=AREA/'wire')
    p.add_argument('--model',type=Path)
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    if a.build:
        compile_mirror(a.programs.resolve())
    for n in a.names:
        mirror(n,a.model,a.programs.resolve()/'DecoderApp',a.work.resolve())
