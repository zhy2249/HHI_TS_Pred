#!/usr/bin/env python3
"""Build an immutable experimental binary from a registered Git archive, preserving source and program identities."""
import argparse
import fcntl
import json
import os
import shutil
import sys
import subprocess
import tempfile
from pathlib import Path
from ts_durable_result import sync_directory,sync_files
from ts_r20_results import publish
from ts_r20_window import ROOT,git,sha


def audit_incomplete_objects(build,work):
    if not sys.platform.startswith('linux') or not build.exists():
        return
    invalid=[]
    for obj in build.rglob('*.o'):
        with obj.open('rb') as data:
            header=data.read(64)
        if len(header)<64 or header[:4] not in (b'\x7fELF',b'BC\xc0\xde'):
            invalid.append(obj)
    if invalid:
        archive=Path(tempfile.mkdtemp(prefix='invalid_objects_',dir=work))
        record=[]
        for obj in invalid:
            rel=obj.relative_to(build);saved=archive/rel;saved.parent.mkdir(parents=True,exist_ok=True)
            record.append(dict(object=str(rel),size=obj.stat().st_size,sha256=sha(obj)))
            obj.rename(saved)
        publish(archive/'inventory.json',json.dumps(record,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--revision',required=True);p.add_argument('--work',required=True,type=Path)
    p.add_argument('--version',type=int,choices=(66,69,72,79,82),required=True);p.add_argument('--layout',type=int,choices=range(4),default=0)
    p.add_argument('--historical-off',action='store_true',help='compile out the earlier selectable TS research family; temporal tools remain separately selected')
    p.add_argument('--temporal-impl',type=int,choices=range(4),default=0)
    p.add_argument('--jobs',type=int,choices=range(1,7),default=1);a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    rev=git('rev-parse','--verify',a.revision+'^{commit}');src=w/'source-tree';build=w/'build';tar=w/'source.tar'
    versions=(48,56,66,69,82) if a.version==82 else tuple(v for v in (48,56,66,69,72,79) if v<=a.version)
    features=[f'-DJVET_BJUT_TS_R{v}=1' for v in versions]
    if a.layout:features.append(f'-DJVET_BJUT_TS_R73_LAYOUT={a.layout}')
    if a.historical_off:features.append('-DJVET_BJUT_TS_FIXED_PREDICTOR=0')
    if a.temporal_impl:features.append(f'-DJVET_BJUT_TS_R74_IMPL={a.temporal_impl}')
    expected=dict(revision=rev,source_tree=git('rev-parse',rev+':source'),compiler_features=features)
    with (w/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);params=w/'recipe.json'
        publish(params,json.dumps(expected,indent=2)+'\n')
        target=w/'programs';target.mkdir(exist_ok=True);done=w/'ok.json'
        if done.is_file():
            m=json.loads(done.read_text())
            if expected!=m['inputs'] or sha(tar)!=m['archive_sha'] or any(sha(target/k)!=s for k,s in m['programs'].items()):
                raise ValueError('archived build differs')
            return
        archive_receipt=w/'archive.json'
        known=json.loads(archive_receipt.read_text()) if archive_receipt.exists() else None
        if not known or not tar.is_file() or sha(tar)!=known['sha256']:
            fd,name=tempfile.mkstemp(prefix='source_',suffix='.tar',dir=w);os.close(fd)
            candidate=Path(name)
            subprocess.run(['git','archive','--format=tar','--output',name,rev],cwd=ROOT,check=True)
            sig=sha(candidate)
            if known and (known['revision']!=rev or known['sha256']!=sig):raise ValueError('registered source archive changed')
            if tar.is_file() and sha(tar)==sig:candidate.unlink()
            else:
                if tar.exists():
                    recovery=Path(tempfile.mkdtemp(prefix='invalid_archive_',dir=w));tar.rename(recovery/tar.name)
                    if build.exists():build.rename(recovery/'build')
                    if src.exists():src.rename(recovery/'source-tree')
                os.replace(candidate,tar)
            sync_files([tar]);publish(archive_receipt,json.dumps(dict(revision=rev,sha256=sig),indent=2)+'\n')
        audit_incomplete_objects(build,w)
        src.mkdir(exist_ok=True)
        # Re-extract the committed inputs on recovery; the build and run outputs live outside this directory.
        subprocess.run(['tar','-xf',str(tar),'-C',str(src)],check=True)
        config=['cmake','-S',str(src),'-B',str(build),'-DCMAKE_BUILD_TYPE=Release','-DNX2_TOPLEVEL_OUTPUT_DIRS=OFF','-DNX2_ENABLE_LINK_TIME_OPT=OFF',
               '-DNX2_ENABLE_TRACING=FALSE','-DCMAKE_CXX_FLAGS='+' '.join(features)]
        make=['cmake','--build',str(build),'--target','EncoderApp','DecoderApp','-j'+str(a.jobs)]
        for label,cmd in (('configure',config),('build',make)):
            with (w/(label+'.log')).open('a') as fp:subprocess.run(cmd,stdout=fp,stderr=subprocess.STDOUT,check=True)
        binaries={}
        for name in ('EncoderApp','DecoderApp'):
            original=build/'bin'/name;output=target/name
            if not output.exists():shutil.copy2(original,output)
            binaries[name]=sha(original)
            if sha(output)!=binaries[name]:raise ValueError('wrong published executable')
        sync_files(target/name for name in binaries);sync_directory(w)
        publish(done,json.dumps(dict(inputs=expected,archive_sha=sha(tar),configure=config,build=make,affinity=sorted(os.sched_getaffinity(0)),
              programs=binaries),indent=2)+'\n')


if __name__=='__main__':main()
