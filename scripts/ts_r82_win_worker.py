#!/usr/bin/env python3
"""Build two sealed MSVC programs, run only registered native pairs and preserve Windows process CPU accounting."""
import ctypes
from ctypes import wintypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import traceback
import zipfile

from check_bugfix_anchor import check_log

ROOT=Path(__file__).resolve().parent


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def publish(path,value):
    data=json.dumps(value,indent=2,ensure_ascii=False)+'\n'
    if path.is_file():
        if path.read_text(encoding='utf-8')!=data:raise ValueError(f'different signed point {path}')
        return
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8',newline='') as f:
        f.write(data);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)


def measured(cmd,cwd,env,log,err):
    with log.open('xb') as out,err.open('xb') as errors:
        start=time.monotonic()
        child=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=out,stderr=errors)
        code=child.wait();elapsed=time.monotonic()-start
        stamps=[wintypes.FILETIME() for _ in range(4)]
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        if not kernel.GetProcessTimes(wintypes.HANDLE(int(child._handle)),*[ctypes.byref(x) for x in stamps]):raise ctypes.WinError()
        cpu=sum(((x.dwHighDateTime<<32)+x.dwLowDateTime)/1e7 for x in stamps[2:])
        if code:raise subprocess.CalledProcessError(code,cmd)
    return dict(cpu=cpu,wall=elapsed)


def build(role,plan):
    d=ROOT/role;d.mkdir(exist_ok=True);build_dir=d/'build';receipt=d/'built.json'
    if receipt.is_file():
        reg=json.loads(receipt.read_text(encoding='utf-8'))
        if any(sha(d/key)!=v for key,v in reg['programs'].items()):raise ValueError('sealed native build differs')
        return {Path(k).stem:str(d/k) for k in reg['programs']}
    source=d/'src'
    if not (d/'source.json').exists():
        source.mkdir(exist_ok=True)
        if role=='reference':
            with tarfile.open(ROOT/'framework.tar.gz') as tar:tar.extractall(source,filter='data')
            files=plan['archive_files'];prefix='source_HHI_Next10_BugFix_retrainCABAC/'
            with zipfile.ZipFile(ROOT/'official.zip') as raw:
                for name,signature in files.items():
                    target=source/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw.read(prefix+name))
                    if sha(target)!=signature:raise ValueError(f'official source differs {name}')
        else:
            with tarfile.open(ROOT/'candidate.tar.gz') as tar:tar.extractall(source,filter='data')
        publish(d/'source.json',dict(role=role,input_files=plan['source_signatures']))
    src=source if role=='reference' else source/'codec-source'
    configure=[plan['cmake'],'-S',str(src),'-B',str(build_dir),'-G','Visual Studio 17 2022','-A','x64','-DNX2_ENABLE_LINK_TIME_OPT=OFF',
               '-DNX2_ENABLE_TRACING=FALSE','-DNX2_TOPLEVEL_OUTPUT_DIRS=OFF']
    flags=list(plan.get('common_cxx_flags',[]))
    if role=='candidate':flags.extend('/D'+v for v in plan['defines'])
    if flags:configure+=['-DCMAKE_CXX_FLAGS='+' '.join(flags)]
    make=[plan['cmake'],'--build',str(build_dir),'--config','Release','--target','EncoderApp','DecoderApp','--parallel','1','--','/m:1','/p:CL_MPCount=1','/nr:false']
    for cmd,name in ((configure,'configure'),(make,'build')):
        with (d/(name+'.log')).open('ab') as fp:subprocess.run(cmd,stdout=fp,stderr=subprocess.STDOUT,check=True)
    programs={}
    for n in ('EncoderApp','DecoderApp'):
        match=[p for p in build_dir.glob('bin/**/'+n+'.exe') if p.is_file()]
        if len(match)!=1:raise ValueError(f'expected exactly one release {n}.exe; found {match}')
        programs[str(match[0].relative_to(d))]=sha(match[0])
    publish(receipt,dict(configure=configure,make=make,programs=programs))
    return {Path(k).stem:str(d/k) for k in programs}


def run_point(job,role,apps,plan):
    d=ROOT/'jobs'/job['name']/role;d.mkdir(parents=True,exist_ok=True);done=d/'ok.json'
    if done.is_file():
        m=json.loads(done.read_text(encoding='utf-8'));part=d/m['attempt']
        if any(sha(part/k)!=v for k,v in m['outputs'].items()):raise ValueError('previous Windows point changed')
        return m
    part=Path(tempfile.mkdtemp(prefix='attempt_',dir=d));stream=part/'stream.bin'
    cmd=[apps['EncoderApp'],'-c',str(ROOT/'cfg'/plan['common_cfg']),'-c',str(ROOT/'cfg'/job['sequence_cfg']),'-i',str(ROOT/'videos'/job['video']),
         '-q',str(job['qp']),'-b',str(stream),'-f',str(job['frames']),'--PrintHexPSNR=1','--SEIDecodedPictureHash=1',f"--FrameSkip={job['start']}",'-o','']
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))};active=role=='candidate'
    if active:env['TS_R82_MODE']='7'
    e=measured(cmd,ROOT,env,part/'encode.log',part/'encode.stderr');env.pop('TS_R82_MODE',None)
    run=[apps['DecoderApp'],'-b',str(stream)];dt=measured(run,ROOT,env,part/'decode.log',part/'decode.stderr')
    md,rd=check_log(part/'encode.log',job['frames'],False,active)
    if md!=check_log(part/'decode.log',job['frames'],True,active)[0]:raise ValueError('normal Windows receiver reconstruction mismatch')
    golden=job['expected'][role];linux=json.loads((ROOT/golden['rd_file']).read_text(encoding='utf-8'))
    wire=sha(stream)
    result=dict(name=job['name'],role=role,frames=job['frames'],attempt=part.name,encode=cmd,decode=run,
        encode_time=e,decode_time=dt,programs={k:sha(Path(v)) for k,v in apps.items()},
        exact_Linux_stream=(wire==golden['sha']),matching_Linux_MD5=sum(md[i]==linux[str(i)]['md5'] for i in md),
        matching_Linux_picture_bits=sum(int(rd[i][0])==linux[str(i)]['bits'] for i in rd),
        matching_Linux_hex_PSNR=sum(list(rd[i][1:])==linux[str(i)]['hex'] for i in rd),
        outputs={k:sha(part/k) for k in ('stream.bin','encode.log','encode.stderr','decode.log','decode.stderr')})
    publish(done,result);return result


def main():
    manifest=ROOT/'plan.json';plan=json.loads(manifest.read_text(encoding='utf-8'))
    cpu=plan['windows_logical_cpu'];kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    if not kernel.SetProcessAffinityMask(wintypes.HANDLE(-1),ctypes.c_size_t(1<<cpu)):raise ctypes.WinError()
    with (ROOT/'worker.lock').open('a+b') as lock:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        if any(sha(ROOT/key)!=sig for key,sig in plan['files'].items()):raise ValueError('native host inputs changed')
        (ROOT/'pid.txt').write_text(str(os.getpid()),encoding='ascii')
        apps={role:build(role,plan) for role in ('reference','candidate')};rows=[]
        for job in plan['jobs']:
            for role in job['order']:rows.append(run_point(job,role,apps[role],plan))
        publish(ROOT/'complete.json',dict(plan=sha(manifest),comparison='MSVC Release x64, same-host pairs, distinct from Linux baseline',
                logical_cpu=cpu,points=rows))


if __name__=='__main__':
    try:main()
    except BaseException:
        with (ROOT/'worker_errors.log').open('a',encoding='utf-8') as f:traceback.print_exc(file=f)
        raise
