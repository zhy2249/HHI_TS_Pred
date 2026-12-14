#!/usr/bin/env python3
"""Re-emit fixed decisions directly from a re-trained Current stream, never conflating this with a normal encode."""
import argparse
import gzip
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha,SOURCE
from ts_r46_boundary import instrument
from ts_r80_rank import insert_once
from ts_r85_mirror import assemble,compile_mirror
from ts_r85_point import load,verify,RESULTS
from ts_r85_probe import AREA
from ts_wire_replay import add_flags

WORK=ROOT/'runs/ts_r96/ordered'
PROFILES=(82,85,86,87,89,92,100,102,109,114,122,123,126,131,136,142)


def patch(lib,src,trace):
    # The entropy reader stays on Current's original interval. An independent
    # branch uses the production final-row map with the active DPB, not the
    # POC-1 approximation in the historical low delay analysis.
    flags='#define TS_WIRE_R66 1\n#define TS_R48_WIRE 1\n#define TS_R48_PAIRED 1\n'
    src=flags+src
    src=insert_once(src,'const unsigned row=TsTemporal::arithmeticRow(ctxId,probModel.state_est());',
        'const unsigned row=probModel.state_est();\n  const unsigned targetRow=TsTemporal::arithmeticRow(ctxId,row);')
    live="""if (targetRow!=row) TsWire::trace.offer(28,ctxId,probModel.state(),targetRow*64+32);
  TsWire::trace.regular(ctxId,probModel.state(),bin);
  """
    prefix=flags+'#define TS_WIRE_R76 1\n#define TS_R78_RATE 1\n#define TS_R96_ORDERED 1\n'
    reader=prefix+instrument('CABACReader',(lib/'DecoderLib/CABACReader.cpp').read_text())
    tr=prefix+instrument('TrQuant',(lib/'CommonLib/TrQuant.cpp').read_text())
    vlc=(lib/'DecoderLib/VLCReader.cpp').read_text()
    tag='  const unsigned r82Mask = pcSPS->m_tsTwoReferenceSkip ? pcSPS->m_tsTemporalMask : 0;'
    vlc=insert_once(vlc,tag,r"""
  CHECK(pcSPS->m_tsTemporalMask || pcSPS->m_tsOnlineSkip || pcSPS->m_tsTwoReferenceSkip ||
        pcSPS->m_tsSignMarginMask || pcSPS->m_tsRaVersion, "not a plain Current stream");
  const char *target=std::getenv("HHI_R96_PROFILE");
  CHECK(!target, "missing fixed-decision target");
  const unsigned version=unsigned(std::atoi(target));
  CHECK(version!=82 && version!=85 && version!=86 && version!=87 && version!=89 && version!=92 &&
        version!=100 && version!=102 && version!=109 && version!=114 && version!=122 && version!=123 &&
        version!=126 && version!=131 && version!=136 && version!=142,
        "unknown fixed decision target");
  CHECK(version>pcSPS->tsRaMaxVersion,"target unavailable in this mirror");
  pcSPS->m_tsTemporalMask=7;
  pcSPS->m_tsOnlineSkip=true;
  pcSPS->m_tsTwoReferenceSkip=true;
  pcSPS->m_tsRaVersion=version==82?0:uint8_t(version);
  // Keep the original sign syntax here. TsR46/TsR48 intercept the original
  // bin, reconstruct its paired prediction error and insert it at CTU end.
  std::fprintf(stderr,"R96_TARGET %u\n",version);
""" +tag)
    return src,live,[('CABACReader',reader),('TrQuant',tr),('VLCReader',vlc)]


def sps(rbsp,version):
    encoded=add_flags(rbsp,28,'joint_two_reference')
    if version==82:return encoded
    bits=''.join(f'{v:08b}' for v in encoded)
    stop=bits.rfind('1')
    if bits[stop-11:stop]!=format(82,'08b')+'111':
        raise ValueError('expected joint extension')
    return int(bits[:stop-11]+format(version,'08b')+bits[stop-3:],2).to_bytes(len(encoded),'big')


def native(name,version):
    if version==82:
        return verify(AREA/'points'/name/'r82')[1]/'stream.bin'
    return verify(ROOT/f'runs/ts_r{version}/wire'/name)[1]/f'r{version}.bin'


def replay(name,version,decoder,work=WORK,check=True,archived=None):
    if version not in PROFILES:
        raise ValueError(version)
    if archived is None:
        ref,origin=verify(AREA/'points'/name/'reference')
        receipt=origin.parent/'ok.json'
        target=None
    else:
        ref,origin,receipt,target=archived
        if version!=82 or ref['signature']['configuration']!='LB':
            raise ValueError('only the original short LB reference may be supplied')
        check=True
    sig=ref['signature']
    n=sig['frames']
    if ((AREA/'points'/name/'r82/ok.json').exists() if version==82
            else (ROOT/f'runs/ts_r{version}/wire'/name/'ok.json').exists()):
        check=True
    if check and target is None:
        target=native(name,version)
    if not ((sig['configuration']=='RA' and n in (33,65)) or
            (sig['configuration']=='LB' and n==32 and version==82)):
        raise ValueError('unsupported window')
    official=load(RESULTS/'retrained_cabac_anchor_20261211.json')['build']['binaries']['reference']
    if sig['programs']!=official or sig['revision']!=SOURCE:
        raise ValueError('not registered Current')
    pics,rd=check_log(origin/'encode.log',n,False,False)
    if check_log(origin/'decode.log',n,True,False)[0]!=pics:
        raise ValueError('invalid anchor')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('unregistered mirror')
    if sha(decoder)!=load(decoder.parent/'identity.json')['programs']['DecoderApp']:
        raise ValueError('unregistered independent decoder')
    dest=work/f'v{version}'/name
    dest.mkdir(parents=True,exist_ok=True)
    inputs=dict(source=sha(origin/'stream.bin'),mirror=sha(exe),decoder=sha(decoder),version=version,
                reference_receipt=sha(receipt))
    if not (dest/'ok.json').is_file():
        out=Path(tempfile.mkdtemp(prefix='trace_',dir=dest))
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with tempfile.TemporaryDirectory(dir=out) as td:
            tmp=Path(td)
            with (tmp/'trace.log').open('xb') as err,(out/'current.log').open('xb') as f:
                subprocess.run([str(exe),'-b',str(origin/'stream.bin')],cwd=ref['cwd'],stdout=f,stderr=err,
                    env=dict(env,HHI_R96_PROFILE=str(version),TS_WIRE_DIR=str(tmp)),timeout=240,check=True)
            if check_log(out/'current.log',n,True,True)[0]!=pics:
                raise ValueError('mirror differs from official decode')
            trace=(tmp/'trace.log').read_text().splitlines()
            if f'R96_TARGET {version}' not in trace or not any(x.startswith('R76_SIGNS ') for x in trace):
                raise ValueError('missing target or sign closure')
            payload,units=assemble(origin/'stream.bin',tmp,rd,rewrite_sps=lambda b:sps(b,version))
            costs=[list(map(int,row.split()[1:])) for row in trace if row.startswith('R78_P ')]
            for u in units:
                ix=[v for v in costs if v[0]==u['index']]
                u['frac_q15']=sum((1 if v[1] else -1)*v[5] for v in ix)
                if sum((1 if v[1] else -1)*v[6] for v in ix)!=u['interval_q15']:
                    raise ValueError('broken interval chain')
            publish_text(out/'account.log','\n'.join(t for t in trace if t.startswith(
                        ('R78_P ','R78_END ','WIRE_SEG ','R76_SIGNS ','R96_TARGET ')))+'\n')
        (out/'stream.bin').write_bytes(payload)
        write_csv(out/'pictures.csv',units)
        if check and payload!=target.read_bytes():
            raise ValueError(f'output mismatch with pre-existing R{version} stream')
        with (out/'decode.log').open('xb') as f:
            subprocess.run([str(decoder),'-b',str(out/'stream.bin')],env=env,stdout=f,stderr=f,
                           cwd=ref['cwd'],timeout=300,check=True)
        if check_log(out/'decode.log',n,True,True)[0]!=pics:
            raise ValueError('independent receiver differs')
        log=(out/'decode.log').read_text()
        if any(f'TS R{v} decoder compiled=1 enabled={int(v==version if v==102 else v<=version)}' not in log
               for v in PROFILES if v<=max(version,92) or f'TS R{v} decoder compiled=1' in log):
            raise ValueError('unexpected syntax at receiver')
        files=[out/k for k in ('stream.bin','pictures.csv','account.log','current.log','decode.log')]
        if version in (122,123,126,131,136,142):
            events=''.join(t[len('R122_CBF '):]+'\n' for t in trace if t.startswith('R122_CBF '))
            if not events:raise ValueError('R122 requires a support observer')
            (out/'events.gz').write_bytes(gzip.compress(events.encode(),mtime=0))
            files.append(out/'events.gz')
        if version in (123,126,131,136,142):
            extra=''.join(t[len('R123_STATE '):]+'\n' for t in trace if t.startswith('R123_STATE '))
            (out/'survival.gz').write_bytes(gzip.compress(extra.encode(),mtime=0))
            files.append(out/'survival.gz')
        if version in (126,131,136,142):
            edges=''.join(t[len('R126_STATE '):]+'\n' for t in trace if t.startswith('R126_STATE '))
            if not edges:raise ValueError('R126 requires its edge observer')
            (out/'neighbours.gz').write_bytes(gzip.compress(edges.encode(),mtime=0))
            files.append(out/'neighbours.gz')
        if version in (131,136,142):
            footprint=''.join(t[len('R131_STATE '):]+'\n' for t in trace if t.startswith('R131_STATE '))
            if not footprint:raise ValueError('missing footprint')
            (out/'footprint.gz').write_bytes(gzip.compress(footprint.encode(),mtime=0))
            files.append(out/'footprint.gz')
        if version in (136,142):
            borders=''.join(t[len('R136_STATE '):]+'\n' for t in trace if t.startswith('R136_STATE '))
            if not borders:raise ValueError('missing border state')
            (out/'borders.gz').write_bytes(gzip.compress(borders.encode(),mtime=0))
            files.append(out/'borders.gz')
        if version==142:
            mixture=''.join(t[len('R142_STATE '):]+'\n' for t in trace if t.startswith('R142_STATE '))
            if not mixture:raise ValueError('missing transition state')
            (out/'mixture.gz').write_bytes(gzip.compress(mixture.encode(),mtime=0))
            files.append(out/'mixture.gz')
        sync_files(files)
        delta=8*(len(payload)-ref['file_bytes'])
        publish_text(dest/'ok.json',json.dumps(dict(inputs=inputs,frames=n,attempt=out.name,
                    outputs={p.name:sha(p) for p in files},base_bits=ref['vcl_log_bits'],delta=delta,
                    delta_q15=sum(x['frac_q15'] for x in units)),indent=2)+'\n')
    rec,out=verify(dest)
    if rec['inputs']!=inputs or (check and sha(target)!=rec['outputs']['stream.bin']):
        raise ValueError('input or output changed')
    print(name,version,rec['delta'],flush=True)
    return rec,out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*')
    p.add_argument('--versions',type=int,choices=PROFILES,nargs='+',default=[82,92])
    p.add_argument('--build',action='store_true')
    p.add_argument('--build-base',type=Path,default=ROOT/'build/r95')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--decoder',type=Path,default=ROOT/'runs/ts_r92/native/DecoderApp')
    p.add_argument('--new',action='store_true',help='new anchor-only point; no independent normal encoder claimed')
    a=p.parse_args()
    if a.build:
        place=a.work.resolve()/'mirror'
        if place.exists():raise FileExistsError(place)
        compile_mirror(place,build=a.build_base.resolve(),anchor_patch=patch)
        sync_files(x for x in place.iterdir() if x.is_file())
    for n,v in itertools.product(a.names,a.versions):
        replay(n,v,a.decoder.resolve(),a.work.resolve(),check=not a.new)


if __name__=='__main__':
    main()
