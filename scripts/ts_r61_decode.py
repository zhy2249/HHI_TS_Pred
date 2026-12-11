#!/usr/bin/env python3
"""Build a standalone SPS-driven temporal-magnitude reader and verify the four arithmetic streams."""
import argparse
import csv
import json
import shlex
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r46_boundary import replace
from ts_r61_reference import instrument
from ts_temporal_probe_source import current_cpp


def build(base,work,frozen,version=61,second=None):
    m=json.loads((frozen/'frozen.json').read_text());table=frozen/'table.txt'
    if sha(table)!=m['table']:raise ValueError('unspecified codebook')
    t=[[int(x) for x in l.split()] for l in table.read_text().splitlines()]
    header='inline constexpr int frozen[18][3]={\n'+',\n'.join('{'+','.join(map(str,r))+'}' for r in t)+'\n};\n'
    if version in (62,63,64,65,67,68):
        header='inline constexpr int frozen[18][3]={};\n'+header.replace('frozen[18][3]','zeroFrozen[5][5]')
    if version==64:
        extra=json.loads((second/'frozen.json').read_text());file=second/'table.txt'
        if extra['table']!=sha(file) or extra['gate']!=sha(frozen/'frozen.json'):raise ValueError('wrong conditional skip table')
        h=[[int(x) for x in l.split()] for l in file.read_text().splitlines()]
        header+='inline constexpr int skipFrozen[5][5]={\n'+',\n'.join('{'+','.join(map(str,row))+'}' for row in h)+'\n};\n'
    if version==67:
        data=json.loads((second/'frozen.json').read_text())
        if data['coding']!='v2_prefix_stop_and_split':raise ValueError('unverified area-tree code')
        def array(x):
            return '{'+','.join(array(y) for y in x)+'}' if isinstance(x,list) else str(x)
        for mode in ('prior','area','joint'):
            if data['tables'][mode]!=sha(second/(mode+'.txt')):raise ValueError('wrong area model')
        header+='inline constexpr int areaFrozen[3][5][16][6]='+array([data['model'][mode]['table'] for mode in ('prior','area','joint')])+';\n'
    publish(work/'ts_r61_frozen.h',header)
    lib=ROOT/'source/Lib/DecoderLib';objects=[]
    flags=(base/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()
    cc=['c++','-DTS_R61_ACTIVE=1','-I',str(work),'-I',str(lib)]
    if version in (62,63,64,65,67,68):cc+=['-DTS_R62_ACTIVE=1','-DTS_R62=1']
    if version in (63,65,68):cc.append('-DTS_R63=1')
    if version==64:cc+=['-DTS_R64=1','-DTS_R64_ACTIVE=1']
    if version in (65,68):cc.append('-DTS_R65=1')
    if version==68:cc.append('-DTS_R68=1')
    if version==67:cc+=['-DTS_R67=1','-DTS_R67_ACTIVE=1']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cc+=shlex.split(next(x.split('=',1)[1] for x in flags if x.startswith(k+' =')))
    for name in ('CABACReader','BinDecoder','VLCReader'):
        src=current_cpp((lib/(name+'.cpp')).read_text())
        if name=='VLCReader':
            k='#include "VLCReader.h"';src=replace(src,k,k+f'\n#include "{ROOT}/scripts/ts_r61_reference.h"')
            k='  pcSPS->m_tsIntervalRank = false;';src=replace(src,k,k+'\n  TsR61::spsMasks.at(pcSPS->m_spsId)=0;')
            a=src.index('        case SPS_EXT__TS_SIGN_MARGIN:');e=src.index('          break;',a)
            src=src[:a]+'''        case SPS_EXT__TS_SIGN_MARGIN:
          xReadCode(8,uiCode,"temporal_amp_version");
          CHECK(uiCode!=61,"unsupported temporal amplitude version");
          xReadCode(2,uiCode,"temporal_amp_mask");
          CHECK(!uiCode,"empty temporal amplitude mask");
          TsR61::spsMasks.at(pcSPS->m_spsId)=uiCode;
          std::fprintf(stderr,"R61_SPS %u\\n",uiCode);
'''.replace('uiCode!=61',f'uiCode!={version}')+src[e:]
            if version==67:
                cmd='          xReadCode(2,uiCode,"temporal_amp_mask");'
                src=replace(src,cmd,'          xReadCode(2,uiCode,"temporal_area_model");\n          CHECK(uiCode>2,"bad area model");\n          TsR61::areaModels.at(pcSPS->m_spsId)=uiCode;\n          std::fprintf(stderr,"R67_ID %u\\n",uiCode);\n'+cmd)
        elif name=='CABACReader':
            if version in (62,63,64,65,67,68):
                from ts_r62_zero import instrument as zero_instrument
                src=zero_instrument(name,src)
            else:src=instrument(name,src)
        else:
            k='void BinDecoderBase::start()\n{';src=replace(src,k,f'#include "{ROOT}/scripts/ts_r61_reference.h"\n'+k)
            k='  uint32_t      lpsRange  = probModel.getLPS(m_range);'
            if version in (62,63,64,65,67,68):
                src=src.replace('scripts/ts_r61_reference.h','scripts/ts_r62_zero.h')
                src=replace(src,k,k+'\n  TsR62::observed.split(probModel,m_range,bin,lpsRange);')
                k='  if (tsAudit) { tsAudit->bin('
                src=replace(src,k,'  TsR62::observed.native(ctxId,probModel,bin);\n'+k)
            else:src=replace(src,k,k+'\n  TsR61::observed.split(ctxId,probModel,m_range,bin,lpsRange);')
        source=work/(name+'.cpp');source.write_text(src);obj=work/(name+'.o')
        subprocess.run([*cc,'-c',str(source),'-o',str(obj)],cwd=base,check=True);objects.append(str(obj))
    app=base/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    i=link.index('-o');link[i+1]=str(work/'DecoderApp');link[i:i]=objects;subprocess.run(link,cwd=app,check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wire',type=Path,required=True);p.add_argument('--source',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--frozen',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--second',type=Path)
    p.add_argument('--version',type=int,choices=(61,62,63,64,65,67,68),default=61)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():build(a.build.resolve(),w,a.frozen,a.version,a.second)
    rows=[]
    for v in csv.DictReader((a.source/'wire.csv').open()):
        n=f"{v['sequence']}_s{v['start']}_q{v['qp']}";mask=int(v['mask']);_,base=read_arm(folder(n),'reference')
        stream=a.wire/n/f'wire_m{mask}.bin';dr=w/n;dr.mkdir(exist_ok=True);log=dr/f'decode_{mask}.log'
        if sha(stream)!=v['stream_sha']:raise ValueError('arithmetic stream changed')
        with log.open('w') as fp:
            r=subprocess.run([str(w/'DecoderApp'),'-b',str(stream)],stdout=fp,stderr=subprocess.PIPE,check=True,text=True)
        if check_log(base/'encode.log',32,False,False)[0]!=check_log(log,32,True,True)[0]:raise ValueError('independent temporal reconstruction differs')
        selections=[int(s.split()[1]) for s in r.stderr.splitlines() if s.startswith('R61_SPS ')]
        if a.version==67:
            model=json.loads((a.source/'identity.json').read_text())['model'];expected=('prior','area','joint').index(model)
            chosen=[int(s.split()[1]) for s in r.stderr.splitlines() if s.startswith('R67_ID ')]
            if chosen!=([expected] if mask else []):raise ValueError('area model was not conveyed in the SPS')
        if selections!=([mask//4] if mask else []):raise ValueError('wrong or external decoder selector')
        rows.append(dict(name=n,mask=mask,decoded_pics=32,stream=sha(stream),native_log=sha(log),file_delta_bits=v['file_delta_bits']))
    write_csv(out/'checked.csv',rows)
    publish(out/'identity.json',json.dumps(dict(input=sha(a.source/'wire.csv'),decoder=sha(w/'DecoderApp'),
        frozen=sha(a.frozen/'frozen.json'),sources={f:sha(w/f) for f in ('VLCReader.cpp','BinDecoder.cpp','CABACReader.cpp','ts_r61_frozen.h')}),indent=2)+'\n')


if __name__=='__main__':main()
