#!/usr/bin/env python3
"""Read normal R82 streams, collecting only the sufficient data of explicit skip events."""
import argparse
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_window import ROOT, sha
from ts_r77_gate import build
from ts_r85_point import verify, load

AREA = ROOT/'runs/ts_r85'
RECORD = struct.Struct('=19i')


def patch(src):
    hook = '#include "CommonLib/TsTemporal.h"'
    wrapper = 'return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));'
    if src.count(hook)!=1 or src.count(wrapper)!=2:
        raise ValueError('unrecognized skip path')
    src = src.replace(hook,hook+f'\n#include "{ROOT}/scripts/ts_r85_observe.h"')
    src = src.replace(wrapper,'return TsR85Audit::audit.observe(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),[&](){'+wrapper+'});')
    pos = src.index('void CABACReader::coding_tree_unit(')
    end = src.index('\n}\n',pos)
    if 'return;' in src[pos:end] or 'coding_tree(cs, partitioner, cuCtx);' not in src[pos:end]:
        raise ValueError('unexpected CTU end')
    return src[:end]+'\n  TsR85Audit::audit.finish();'+src[end:]


def compile_observer(target):
    base = ROOT/'build/r85-probe'
    if target.exists():
        raise FileExistsError(target)
    build(ROOT,base,target,patch)
    files = [base/'lib/libDecoderLib.a',base/'lib/libCommonLib.a',target/'CABACReader.cpp',
             ROOT/'scripts/ts_r85_observe.h',ROOT/'source/Lib/CommonLib/TsTemporal.h',target/'DecoderApp']
    publish_text(target/'identity.json',json.dumps({str(k):sha(k) for k in files},indent=2)+'\n')


def probe(root, name, exe, work):
    m,normal=verify(root/name/'r82')
    frames=m['signature']['frames']
    if m['signature']['role']!='r82' or frames not in (33,65):
        raise ValueError('only registered short RA R82 sources')
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('different observer')
    original,rd=check_log(normal/'encode.log',frames,False,True)
    if check_log(normal/'decode.log',frames,True,True)[0]!=original:
        raise ValueError('bad R82')
    inputs=dict(receipt=sha(root/name/'r82/ok.json'),observer=sha(exe))
    dest=work/name
    dest.mkdir(exist_ok=True,parents=True)
    if (dest/'ok.json').exists():
        if verify(dest)[0]['inputs']!=inputs:
            raise ValueError('different input')
        return
    out=Path(tempfile.mkdtemp(prefix='audit_',dir=dest))
    events=out/'events.bin'
    log=out/'decode.log'
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
    with log.open('xb') as fp:
        subprocess.run([str(exe),'-b',str(normal/'stream.bin')],env=dict(env,HHI_R85_AUDIT=str(events)),
                       stdout=fp,stderr=subprocess.STDOUT,cwd=m['cwd'],timeout=300,check=True)
    if check_log(log,frames,True,True)[0]!=original:
        raise ValueError('observer changed reconstruction')
    blob=events.read_bytes()
    if not blob or len(blob)%RECORD.size:
        raise ValueError('incomplete events')
    zipped=out/'events.gz'
    zipped.write_bytes(gzip.compress(blob,compresslevel=3,mtime=0))
    if gzip.decompress(zipped.read_bytes())!=blob:
        raise ValueError('audit compression')
    sync_files([zipped,log])
    events.unlink()
    rec=dict(attempt=out.name,inputs=inputs,frames=frames,count=len(blob)//RECORD.size,
             picture_bits=sum(int(x[0]) for x in rd.values()),bytes=m['file_bytes'],
             outputs={k.name:sha(k) for k in (log,zipped)})
    publish_text(dest/'ok.json',json.dumps(rec,indent=2)+'\n')
    print(name,rec['count'],'events')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--programs',type=Path,default=AREA/'observer')
    p.add_argument('--work',type=Path,default=AREA/'observed')
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    if a.build:
        compile_observer(a.programs.resolve())
    for n in a.names:
        probe(AREA/'points',n,a.programs.resolve()/'DecoderApp',a.work.resolve())
