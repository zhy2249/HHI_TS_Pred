#!/usr/bin/env python3
"""Stage authenticated sources and two bounded native MSVC timing pairs on the local Windows host."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from check_bugfix_anchor import check_log
from ts_r20_results import publish,read_arm
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_r69_handoff import source_archive
from ts_wsl_job import ps_string,windows

REV='01d9c0303864c9f87b8e23b2bfdc2bacb6d7897e'
BASELINE=Path('/home/zhy/HHI/HHI_TS_pred')
WORK=ROOT/'runs/ts_r82/windows_utf8'


def wpath(p):
    return subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()


def lpath(p):
    return Path(subprocess.check_output(['wslpath','-u',p],text=True).strip())


def copy(src,dst,signature):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.is_file() and sha(dst)==signature:return
    if sha(src)!=signature:raise ValueError(f'changed source {src}')
    f,name=tempfile.mkstemp(prefix='.copy-',dir=dst.parent);os.close(f);tmp=Path(name)
    shutil.copyfile(src,tmp)
    if sha(tmp)!=signature:raise ValueError('private Windows staging copy differs')
    os.replace(tmp,dst)


def prepare(host):
    WORK.mkdir(parents=True,exist_ok=True);host.mkdir(parents=True,exist_ok=True)
    audit=json.loads((ROOT/'docs/experiments/results/retrained_cabac_anchor_20261211.json').read_text())
    archive=audit['reference_archive'];inventory=json.loads((BASELINE/'build/retrained-cabac-20261211-verified/input.json').read_text())
    if inventory['sha256']!=archive['sha256'] or len(inventory['files'])!=archive['source_files']:raise ValueError('different official package registration')
    base=BASELINE.parent/'HHI_baseline_fixed_2';version=audit['standalone_build_framework_commit'];assets={}
    def asset(src,dst,digest=None):
        sig=digest or sha(src)
        previous=host.parent/'hhi_ts_r82_msvc_01d9c030'/dst
        target=host/dst
        if not target.exists() and previous.is_file() and sha(previous)==sig:
            target.parent.mkdir(parents=True,exist_ok=True);os.link(previous,target)
        copy(src,target,sig);assets[dst]=sig
    tar=WORK/'framework.tar.gz';new=WORK/'new_framework.tar.gz'
    subprocess.run(['git','archive','--format=tar.gz','-o',str(new),version,'CMakeLists.txt','cmake','thirdparty'],cwd=base,check=True)
    sig=sha(new)
    if not tar.exists():os.replace(new,tar)
    elif sha(tar)==sig:new.unlink()
    else:raise ValueError('previous framework archive changed')
    candidate=WORK/'candidate.tar.gz';st=WORK/'new_candidate.tar.gz';source_archive(REV,st)
    if not candidate.exists():os.replace(st,candidate)
    elif sha(st)==sha(candidate):st.unlink()
    else:raise ValueError('previous codec archive changed')
    asset(tar,'framework.tar.gz');asset(candidate,'candidate.tar.gz');asset(BASELINE.parent/archive['archive'],'official.zip',archive['sha256'])
    sources=dict(assets);asset(ROOT/'scripts/ts_r82_win_worker.py','ts_r82_win_worker.py')
    asset(ROOT/'scripts/check_bugfix_anchor.py','check_bugfix_anchor.py')
    seal=json.loads((ROOT/'runs/ts_r82/sealed_native/ok.json').read_text());features=[s.removeprefix('-D') for s in seal['inputs']['compiler_features']]
    if seal['inputs']['revision']!=REV:raise ValueError('wrong R82 build revision')
    jobs=[]
    for name,order in [('BQSquare_s96_q27',['candidate','reference']),('BQMall_s256_q37',['reference','candidate'])]:
        m,d=read_arm(folder(name),'reference');s=m['signature'];n=s['frames'];cmd=m['encode']
        cfgs=[Path(cmd[i+1]) for i,v in enumerate(cmd) if v=='-c'];video=Path(cmd[cmd.index('-i')+1])
        for cfg in cfgs:asset(cfg,'cfg/'+cfg.name,s['identity'][str(cfg)])
        asset(video,'videos/'+video.name,s['identity'][str(video)])
        alt=ROOT/'runs/ts_r82/wire'/name;wire=json.loads((alt/'wire.json').read_text());received=json.loads((alt/'received.json').read_text())
        if received['signature']['wire']!=sha(alt/'wire.json'):raise ValueError('missing independently paid comparator')
        import csv
        pics=list(csv.DictReader((alt/Path(wire['active_stream']).parent/'pictures.csv').open()))
        md,rd=check_log(d/'encode.log',n,False,False);expected={}
        for role,stream in [('reference',d/'stream.bin'),('candidate',alt/wire['active_stream'])]:
            label=f'{name}_{role}.json';path=WORK/label
            data={str(i):dict(md5=md[i],hex=list(rd[i][1:]),bits=int(rd[i][0]) if role=='reference' else int(pics[i]['r82_bits'])) for i in range(n)}
            publish(path,json.dumps(data,sort_keys=True)+'\n');asset(path,label)
            expected[role]=dict(sha=sha(stream),rd_file=label)
        jobs.append(dict(name=name,sequence_cfg=cfgs[1].name,video=video.name,frames=n,start=s['start'],qp=s['qp'],order=order,expected=expected))
    plan=dict(framework=version,candidate=REV,reference_archive=archive['sha256'],source_signatures=sources,archive_files=inventory['files'],defines=features,
        windows_logical_cpu=6,common_cfg=cfgs[0].name,common_cxx_flags=['/utf-8'],cmake=windows('(Get-Command cmake.exe).Source'),files=assets,jobs=jobs)
    publish(WORK/'windows_plan.json',json.dumps(plan,indent=2,sort_keys=True)+'\n');copy(WORK/'windows_plan.json',host/'plan.json',sha(WORK/'windows_plan.json'))
    return plan


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('start','retry','status'));a=p.parse_args()
    host=lpath(windows("[Environment]::GetEnvironmentVariable('TEMP')"))/'hhi_ts_r82_msvc_01d9c030_utf8'
    previous=sorted(WORK.glob('launch*.json'),key=lambda f:f.stat().st_mtime) if WORK.exists() else []
    receipt=previous[-1] if previous else WORK/'launch.json'
    scriptpath=ps_string(wpath(host/'ts_r82_win_worker.py'))
    def process(pid):
        return windows(f'$p=Get-CimInstance Win32_Process -Filter "ProcessId={pid}" -ErrorAction SilentlyContinue; if($p -and $p.CommandLine -and $p.CommandLine.Contains({scriptpath})){{"registered worker"}}else{{"exited"}}')
    if a.action=='retry':
        if not previous:raise ValueError('missing initial native host run')
        prior=json.loads(receipt.read_text())
        if process(prior['windows_pid'])!='exited' or (host/'complete.json').exists():raise ValueError('previous Windows worker is active or complete')
        receipt=WORK/f'launch_retry_{time.time_ns()}.json'
    if a.action in ('start','retry') and not receipt.exists():
        prepare(host);python=windows('(Get-Command python.exe).Source')
        args=subprocess.list2cmdline([wpath(host/'ts_r82_win_worker.py')]);pid=int(windows('$p=Start-Process -FilePath '+ps_string(python)+' -ArgumentList '+ps_string(args)+
            ' -WorkingDirectory '+ps_string(wpath(host))+' -WindowStyle Hidden -PassThru; Write-Output $p.Id'))
        publish(receipt,json.dumps(dict(windows_pid=pid,host_dir=str(host),plan=sha(WORK/'windows_plan.json'),start=time.time(),native_pairs=2),indent=2)+'\n')
    if not receipt.exists():raise ValueError('no registered host run')
    item=json.loads(receipt.read_text());pid=item['windows_pid']
    status=process(pid)
    print(json.dumps(dict(pid=pid,process=status,complete=(host/'complete.json').is_file(),built=[s for s in ('reference','candidate') if (host/s/'built.json').is_file()],
        signed_points=[str(f.relative_to(host)) for f in (host/'jobs').glob('*/*/ok.json')],error_file=(host/'worker_errors.log').is_file()),indent=2))


if __name__=='__main__':
    main()
