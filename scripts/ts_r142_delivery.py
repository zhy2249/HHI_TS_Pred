#!/usr/bin/env python3
"""Export source-only R142-on patches in an isolated index and verify the full output tree for each input."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r142_macro import BASE,SWITCH,REV,RESULT,check_source
from ts_r85_point import load

CURRENT='0b22a341c7b58a517e5e0b04b990b9e24abf59ad'


def export(src,dst,record,parent):
    count=check_source(src)
    if not (src/SWITCH).is_file():raise ValueError('missing macro header')
    published=load(RESULT/'build.json')
    if published['source']!=REV or published['reference']!=CURRENT:raise ValueError('source identity')
    dst.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(dir=dst) as tmp:
        env={**os.environ,'GIT_INDEX_FILE':str(Path(tmp)/'index')}
        def run(*argv,stdin=None):
            return subprocess.check_output(['git',*argv],cwd=ROOT,env=env,input=stdin)
        def value(*argv):return run(*argv).decode().strip()
        tree=value('rev-parse',REV+':source')
        if tree!=published['programs']['tree']:raise ValueError('different implementation')
        run('read-tree',REV)
        header=value('hash-object','-w',str(src/SWITCH))
        run('update-index','--add','--cacheinfo','100644',header,SWITCH)
        delta=value('diff','--cached','--name-only',REV,'--','source')
        if delta!=SWITCH:raise ValueError('header change missing')
        variant=value('rev-parse',value('write-tree')+':source')
        packages={}
        for label,base in [('Current',CURRENT),('R82',BASE)]:
            run('read-tree',REV)
            run('update-index','--add','--cacheinfo','100644',header,SWITCH)
            payload=run('diff','--no-ext-diff','--no-textconv','--binary','--cached',base,'--','source')
            if not payload:raise ValueError('empty patch')
            artifact=dst/('R142-on-from-'+label+'.patch')
            with artifact.open('xb') as f:f.write(payload)
            run('read-tree',base)
            run('apply','--cached','--check','--whitespace=error',str(artifact))
            run('apply','--cached','--whitespace=error',str(artifact))
            files=value('diff','--cached','--name-only',base).splitlines()
            if not files or any(not f.startswith('source/') for f in files):raise ValueError('non-source changes')
            computed=value('rev-parse',value('write-tree')+':source')
            if computed!=variant or sha(artifact)!=hashlib.sha256(payload).hexdigest():raise ValueError('patch mismatch')
            packages[label]=dict(base=base,required_tree=value('rev-parse',base+':source'),changed=len(files),
                                 path=artifact.name,sha256=sha(artifact),verified=variant)
        parent_ref=value('rev-parse',parent+'^{commit}')
        if value('rev-parse',parent_ref+':source')!=packages['Current']['required_tree']:
            raise ValueError('parent sources diverged')
        run('read-tree',parent_ref)
        run('apply','--cached',str(dst/packages['Current']['path']))
        if value('rev-parse',value('write-tree')+':source')!=variant:raise ValueError('parent trial')
    meta=dict(revision=REV,tracked_files=count,original_tree=tree,enabled_tree=variant,header=SWITCH,
              active_header_sha256=sha(src/SWITCH),tested_parent_commit=parent_ref,patches=packages,
              scope='Use exactly one matching base. Patches change source only and set JVET_BJUT_TS_R142 to 1. No real checkout is modified.')
    text=json.dumps(meta,indent=2)+'\n'
    publish_text(dst/'identity.json',text)
    publish_text(dst/'SHA256SUMS',''.join(q['sha256']+'  '+q['path']+'\n' for q in packages.values()))
    sync_files(p for p in dst.iterdir() if p.is_file())
    publish_text(record,text)
    print(variant,[(label,q['changed']) for label,q in packages.items()])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('src','dst','record'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--parent',required=True,help='Local revision of the same retrained Current source tree')
    a=p.parse_args()
    export(a.src.resolve(),a.dst.resolve(),a.record.resolve(),a.parent)
