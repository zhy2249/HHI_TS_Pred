#!/usr/bin/env python3
"""Export the compiled-profile source and the update from the original R142 source tree."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import tarfile
import zipfile

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha

REV='b1da4dfc7afe0b5a1f268b1c012575dea5c88b57'
PRIOR='a692cee4c4fb0164fe53912f098a7919c8d9410c'
HEADER='source/Lib/CommonLib/TypeDef.h'


def source(revision):
    payload=subprocess.check_output(['git','archive',revision,'source'],cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(payload)) as tar:
        return {p.name:tar.extractfile(p).read() for p in tar if p.isfile()}


def export(out):
    data=source(REV)
    old=source(PRIOR)
    if set(old)!=set(data):raise ValueError('the update expects no file removals or additions')
    if data[HEADER].count(b'#define JVET_BJUT_TS_R142 0')!=1:raise ValueError('different switch')
    data[HEADER]=data[HEADER].replace(b'#define JVET_BJUT_TS_R142 0',b'#define JVET_BJUT_TS_R142 1')
    update=sorted(n for n in data if data[n]!=old[n])
    if len(update)!=6 or len(data)!=410:raise ValueError('different release')
    result=dict(implementation=REV,predecessor=PRIOR,header=HEADER,macros={'JVET_BJUT_TS_R82':1,'JVET_BJUT_TS_R142':1},
                changed_files=update,packages={})
    out.mkdir(parents=True,exist_ok=False)
    for label,names in [('source',sorted(data)),('update',update)]:
        path=out/f'R142-compiled-{label}.zip'
        with zipfile.ZipFile(path,'x') as archive:
            for name in names:
                info=zipfile.ZipInfo(name,(2026,12,14,0,0,0))
                info.external_attr=0o100644<<16
                archive.writestr(info,data[name],compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
        with zipfile.ZipFile(path) as archive:
            if archive.namelist()!=names or any(archive.read(n)!=data[n] for n in names):
                raise ValueError('archive differs from selected sources')
        result['packages'][path.name]=dict(files=len(names),bytes=path.stat().st_size,sha256=sha(path))
    publish_text(out/'identity.json',json.dumps(result,indent=2)+'\n')
    publish_text(out/'SHA256SUMS',''.join(v['sha256']+'  '+n+'\n' for n,v in result['packages'].items()))
    sync_files(out.iterdir())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    export(p.parse_args().out.resolve())
