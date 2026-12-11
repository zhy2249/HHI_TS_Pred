#!/usr/bin/env python3
"""Assemble and verify the portable R69 release from the registered full-test plan."""
import argparse
import ast
import fcntl
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_directory, sync_files
from ts_r20_results import read_arm
from ts_r20_window import ROOT, git, sha
from ts_r42_odds import folder


def local_imports():
    pending = ['ts_r69_full']
    seen = set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        path = ROOT / 'scripts' / (name + '.py')
        for node in ast.parse(path.read_text()).body:
            candidates = [node.module] if isinstance(node, ast.ImportFrom) else (
                [a.name for a in node.names] if isinstance(node, ast.Import) else [])
            pending.extend(c for c in candidates if c and (path.parent / (c + '.py')).is_file())
    return [ROOT/'scripts'/(name+'.py') for name in sorted(seen)]


def source_archive(revision, output):
    names = subprocess.check_output(['git', 'ls-tree', '-rz', '--name-only', revision, 'scripts'], cwd=ROOT)
    tests = [os.fsdecode(s) for s in names.split(b'\0') if s and Path(os.fsdecode(s)).suffix in ('.cpp', '.h', '.cmake')]
    inputs = ['CMakeLists.txt','CMakePresets.json','Makefile','COPYING','README.md','cmake','source','thirdparty','cfg','models','tests',*tests]
    subprocess.run(['git','archive','--format=tar.gz','--prefix=codec-source/','-o',str(output),revision,'--',*inputs],cwd=ROOT,check=True)


README = """# R69 LBeu C/E 全帧验证

本包提供官方重训练 Current、R69 的 Linux x86-64 程序、同一份 LBeu 配置及可离线配置的实验源码。R69 以既有变换幅度和解码器状态预测显著性、零残差与符号概率。编码端环境 TS_R69_MODE=7 启用三个工具，解码端只从 SPS 读取开关。

正式范围是 C/E 七序列全部帧、QP 22/27/32/37。每种程序都实际编码并解码，每个分量先独立计算四点 PCHIP BD，再以 (6Y+U+V)/8 组合，七序列等权。场景、程序及视频的 SHA256 见 REGISTRATION.json。原始 YUV 使用本地已有的 classC 与 classE 目录。

## 在目标机器准备运行

从本包根目录执行，替换视频根目录。计划会先核对输入、程序和源码包身份。一个结果目录对应一次完整计划，重复调用会校验和复用已完成的步骤。

```bash
sha256sum -c SHA256SUMS
python3 scripts/ts_r69_full.py plan --root "$PWD/full-results" --videos /path/to/videos --reference "$PWD/bin/retrained_current" --candidate "$PWD/bin/r69_joint7" --archived-identity "$PWD/REGISTRATION.json"
```

## 运行一个真实操作点

以下两个命令分别完成 BQMall QP37 的 600 帧编码与解码。其它序列和 QP 按 full-results/plan.json 的已登记列表调度。正式计时使用相同机器的固定物理核，并保存作业回执。命令自身不提交集群任务。

```bash
python3 scripts/ts_r69_full.py point --root "$PWD/full-results" --name BQMall --qp 37 --role reference
python3 scripts/ts_r69_full.py point --root "$PWD/full-results" --name BQMall --qp 37 --role candidate
python3 scripts/ts_r69_full.py report --root "$PWD/full-results" --out "$PWD/report-01"
```

每个操作点的编码、解码、逐图质量和运行时间保存在独立目录。重新生成变化后的汇总时使用新的报告目录。仅当一个序列的四个 QP 双臂全部核验后才登记该序列 BD；七个序列齐备后登记总结果。

## 重建 R69

```bash
tar -xf codec-source-ce7ae78.tar.gz
cmake -S codec-source -B build-r69 -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_ENABLE_TRACING=FALSE '-DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R48=1 -DJVET_BJUT_TS_R56=1 -DJVET_BJUT_TS_R66=1 -DJVET_BJUT_TS_R69=1'
cmake --build build-r69 --target EncoderApp DecoderApp -j3
```

自建程序拥有自己的二进制身份，需单独记录并用已知流核验。随包的正式计划固定使用注册过的两套程序。
"""


def assemble(pkg, plan, plan_file):
    src = pkg/'codec-source-ce7ae78.tar.gz'
    source_archive(plan['candidate'],src)
    for path in local_imports():
        dest=pkg/'scripts'/path.name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,dest)
    for role,name in [('reference','retrained_current'),('candidate','r69_joint7')]:
        job=next(j for j in plan['planned_commands'] if j['role']==role)
        for stage,binary in [('encode','EncoderApp'),('decode','DecoderApp')]:
            path=Path(job[stage][0]);dest=pkg/'bin'/name/binary
            if sha(path)!=plan['programs'][role][binary]:raise ValueError('release executable differs from the signed plan')
            dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
    common=Path(plan['common_cfg'])
    for path,checksum in [(common,plan['common_sha']),*((Path(s['sequence_cfg']),s['cfg_sha']) for s in plan['sequences'].values())]:
        if sha(path)!=checksum:raise ValueError('changed CTC configuration')
        dest=pkg/path.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
    source_doc=ROOT/'docs/experiments/results/retrained_cabac_anchor_20261211.json'
    dest=pkg/source_doc.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(dict(build=dict(binaries=dict(reference=plan['programs']['reference'])),original_audit_sha256=sha(source_doc)),indent=2)+'\n')
    shutil.copy2(ROOT/'COPYING',pkg/'COPYING');(pkg/'README.md').write_text(README)
    reg=dict(candidate=plan['candidate'],candidate_source=plan['candidate_source'],anchor=plan['anchor'],anchor_source=plan['anchor_source'],
        programs=plan['programs'],source_archive=src.name,archive_sha=sha(src),original_plan_sha=sha(plan_file),
        video_shas={n:s['source_sha'] for n,s in plan['sequences'].items()},
        frames={n:s['frames'] for n,s in plan['sequences'].items()},qps=plan['qp'],common_cfg_sha=plan['common_sha'])
    (pkg/'REGISTRATION.json').write_text(json.dumps(reg,indent=2,ensure_ascii=False)+'\n')
    files={p.relative_to(pkg).as_posix():sha(p) for p in sorted(pkg.rglob('*')) if p.is_file()}
    (pkg/'SHA256SUMS').write_text(''.join(f'{digest}  {name}\n' for name,digest in files.items()))
    return reg,files


def verify_directory(pkg,scratch,plan,video_root):
    subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=pkg,check=True)
    clean={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','PYTHONPATH'))}
    clean['PYTHONDONTWRITEBYTECODE']='1'
    new=scratch/'relocated-plan';script=pkg/'scripts/ts_r69_full.py'
    subprocess.run([sys.executable,'-E',str(script),'plan','--root',str(new),'--videos',str(video_root),
        '--reference',str(pkg/'bin/retrained_current'),'--candidate',str(pkg/'bin/r69_joint7'),'--archived-identity',str(pkg/'REGISTRATION.json')],cwd=pkg,env=clean,check=True)
    relocated=json.loads((new/'plan.json').read_text())
    if (len(relocated['planned_commands'])!=56 or relocated['programs']!=plan['programs'] or
        any(relocated['sequences'][n]['source_sha']!=s['source_sha'] for n,s in plan['sequences'].items())):raise ValueError('portable plan differs')
    report=scratch/'report'
    subprocess.run([sys.executable,'-E',str(script),'report','--root',str(new),'--out',str(report)],cwd=pkg,env=clean,check=True)
    if json.loads((report/'status.json').read_text())['full_normal_points']!=0:raise ValueError('preflight counted full points')
    # -E can disregard PYTHONDONTWRITEBYTECODE; the archive is built exclusively from the explicit checksum list.
    unpack=scratch/'configure-source';unpack.mkdir()
    subprocess.run(['tar','-xf',str(pkg/'codec-source-ce7ae78.tar.gz'),'-C',str(unpack)],check=True)
    cfg=['cmake','-S',str(unpack/'codec-source'),'-B',str(unpack/'build'),'-DCMAKE_BUILD_TYPE=Release',
         '-DNX2_TOPLEVEL_OUTPUT_DIRS=OFF','-DNX2_ENABLE_LINK_TIME_OPT=OFF','-DNX2_ENABLE_TRACING=FALSE',
         '-DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R48=1 -DJVET_BJUT_TS_R56=1 -DJVET_BJUT_TS_R66=1 -DJVET_BJUT_TS_R69=1']
    with (scratch/'offline-configure.log').open('w') as log:
        subprocess.run(cfg,cwd=unpack,env=clean,stdout=log,stderr=subprocess.STDOUT,check=True)
    _,native=read_arm(folder('BQMall_s256_q32'),'reference');stream=ROOT/'runs/ts_r69/wire/BQMall_s256_q32/wire_m28.bin';log=scratch/'receive.log'
    with log.open('w') as fp:
        subprocess.run([str(pkg/'bin/r69_joint7/DecoderApp'),'-b',str(stream)],env=clean,cwd=pkg,stdout=fp,stderr=subprocess.STDOUT,check=True)
    if check_log(log,32,True,True)[0]!=check_log(native/'encode.log',32,False,False)[0]:raise ValueError('relocated decoder differs')
    return dict(planned_normal_jobs=56,formal_points_in_packaging_test=0,offline_cmake_configured=True,verified_decode_frames=32,
                probe_stream=sha(stream),reference_stream=sha(native/'stream.bin'))


def pack(path,pkg,files,stamp):
    with path.open('xb') as raw, gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=4) as compressed:
        with tarfile.open(mode='w|',fileobj=compressed) as archive:
            for name in sorted([*files,'SHA256SUMS']):
                f=pkg/name;info=archive.gettarinfo(str(f),arcname=pkg.name+'/'+name)
                info.uid=0;info.gid=0;info.uname='';info.gname='';info.mtime=stamp
                with f.open('rb') as data:archive.addfile(info,data)
    expected={**files,'SHA256SUMS':sha(pkg/'SHA256SUMS')};seen=set()
    with tarfile.open(mode='r:gz',name=path) as archive:
        for member in archive:
            name=Path(member.name).relative_to(pkg.name).as_posix()
            with archive.extractfile(member) as fp:
                h=hashlib.sha256()
                for chunk in iter(lambda:fp.read(1<<20),b''):h.update(chunk)
            if name in seen or h.hexdigest()!=expected.get(name):raise ValueError('release archive member digest mismatch')
            seen.add(name)
    if seen!=expected.keys():raise ValueError('incomplete portable archive')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path,default=ROOT/'runs/ts_r69_full_validation/plan.json')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--videos',type=Path,default=Path('/home/zhy/videos'))
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    name='r69-full-ce-linux-x86_64';final=w/(name+'.tar.gz');receipt=out/'identity.json';plan=json.loads(a.plan.read_text())
    if git('rev-parse',plan['candidate']+':source')!=plan['candidate_source'] or git('rev-parse',plan['anchor']+':source')!=plan['anchor_source']:raise ValueError('incorrect registered source')
    with (w/'.pack.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if receipt.exists():
            old=json.loads(receipt.read_text())
            if old['plan_sha']!=sha(a.plan) or sha(final)!=old['archive_sha']:raise ValueError('portable release already has a different identity')
            return
        with tempfile.TemporaryDirectory(prefix='assemble_',dir=w) as tmp:
            scratch=Path(tmp);pkg=scratch/name;pkg.mkdir()
            reg,files=assemble(pkg,plan,a.plan);checks=verify_directory(pkg,scratch,plan,a.videos.resolve())
            candidate=scratch/(name+'.tar.gz');pack(candidate,pkg,files,int(git('show','-s','--format=%ct',plan['candidate'])))
            sync_files([candidate]);digest=sha(candidate)
            if final.exists():
                if sha(final)!=digest:raise ValueError('unregistered existing release archive; preserve it and use a new folder')
            else:os.link(candidate,final)
            sync_directory(w)
            publish_text(receipt,json.dumps(dict(archive=str(final),size=final.stat().st_size,archive_sha=digest,plan_sha=sha(a.plan),
                candidate=reg['candidate'],anchor=reg['anchor'],source_archive=reg['archive_sha'],payload_files=len(files)+1,**checks),indent=2)+'\n')


if __name__=='__main__':main()
