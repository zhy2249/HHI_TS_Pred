#!/usr/bin/env python3
"""Resume only the five registered BQMall full arms, after checking live executables and native stage locks."""
import fcntl
import argparse
import base64
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from ts_full_live import actual_processes
from ts_r20_window import ROOT,sha
from ts_durable_result import publish_text
from ts_wsl_job import ps_string,windows


PHASE=((37,'reference',4,49),(32,'reference',10,53),(27,'reference',2,47),
       (22,'reference',8,59),(37,'candidate',0,51))
PLAN='696ddaa47b2a8f4e1b2e228a42f60435727cfd2f5d5fe7adb0b934274b33af64'


def resume(only=None):
    root=ROOT/'runs/ts_r69_full_validation';source=root/'plan.json';recovery=ROOT/'runs/ts_recovery_20261212_boot'
    if sha(source)!=PLAN:raise ValueError('different full experiment plan')
    plan=json.loads(source.read_text());boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    # At most one local coordinator creates new foreground clients in a session.
    with (recovery/'.phase.lock').open('a') as phase:
        fcntl.flock(phase,fcntl.LOCK_EX)
        live=actual_processes(root,plan);started=[]
        from ts_resource_watch import checkpoint_spacing
        spacing=checkpoint_spacing()
        for ordinal,(qp,role,cpu,interval) in enumerate(PHASE):
            arm=root/'BQMall'/f'qp{qp}'/role
            if only is not None and (qp,role) not in only:continue
            if (arm/'ok.json').exists() or ('BQMall',qp,role) in live:continue
            with (arm/'.lock').open('a') as lock:
                try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError:continue
            task=recovery/f'phase_{boot[:8]}_q{qp}_{role}_{time.time_ns()}'
            cmd=[sys.executable,str(ROOT/'scripts/ts_wsl_job.py'),'--job',str(task),'--cpu',str(cpu),'--','/usr/bin/python3',
                 'scripts/ts_r69_full.py','point','--name','BQMall','--qp',str(qp),'--role',role,
                 '--checkpoint-bin',str(recovery/'dmtcp-local/bin'),'--checkpoint-seconds',str(interval),
                 '--checkpoint-initial-offset',str(ordinal*spacing)]
            subprocess.run(cmd,cwd=ROOT,check=True)
            started.append(str(task))
        print(json.dumps(dict(boot=boot,already_active=len(live),bounded_new_clients=started)),flush=True)


def watch(directory,deadline,pilot):
    if (directory/'stop').is_file():return 0
    if not pilot:
        subprocess.Popen([sys.executable,str(ROOT/'scripts/ts_resource_watch.py'),'--deadline',str(deadline),'--seconds','21600'],
                         cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    marker=directory/(boot+'.json')
    if marker.exists():return 12
    publish_text(marker,json.dumps(dict(boot=boot,time=time.time(),pid=os.getpid()))+'\n')
    if pilot:
        name='BQSquare_s96_q27'
        out=ROOT/'docs/experiments/results/r82_target/normal_encoder'/f'{name}.json'
        cmd=['taskset','-c','6',sys.executable,str(ROOT/'scripts/ts_r82_normal.py'),name,'--out',str(out)]
        with (directory/(boot+'.log')).open('xb') as f:
            result=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=max(1,deadline-time.time()))
        return 0 if result.returncode==0 else 12
    resume()
    root=ROOT/'runs/ts_r69_full_validation';plan=json.loads((root/'plan.json').read_text())
    retried=set();unavailable=set()
    while time.time()<deadline and not (directory/'stop').is_file():
        pending={( 'BQMall',qp,role) for qp,role,_,_ in PHASE if not (root/'BQMall'/f'qp{qp}'/role/'ok.json').is_file()}
        if not pending:return 0
        if time.time()-marker.stat().st_mtime>90:
            running=set(actual_processes(root,plan))
            for n,qp,role in pending-running-unavailable:
                with (root/n/f'qp{qp}'/role/'.lock').open('a') as lock:
                    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    except BlockingIOError:continue
                arm=root/n/f'qp{qp}'/role
                failures=[json.loads(f.read_text()) for f in arm.glob('attempt_*/encode_*/checkpoints/session_*/failed.json')]
                if (n,qp,role) not in retried and any(x['boot']==boot and x['returncode']==-11 and x['loader'] for x in failures):
                    retried.add((n,qp,role));resume({(qp,role)})
                else:
                    unavailable.add((n,qp,role))
                    publish_text(directory/f'{boot}_{qp}_{role}_stopped.json',json.dumps(dict(boot=boot,qp=qp,role=role,failures=failures),indent=2)+'\n')
            if pending<=unavailable:return 12
        time.sleep(min(40,max(0,deadline-time.time())))
    return 0


def host(directory,hours,pilot):
    directory=directory.resolve()
    if not directory.is_relative_to(ROOT/'runs') or not 0<hours<=6:
        raise ValueError('use an isolated runs directory and a bounded horizon up to six hours')
    directory.mkdir(parents=True,exist_ok=False)
    deadline=int(time.time()+hours*3600);distro=os.environ['WSL_DISTRO_NAME']
    argv=['-d',distro,'-u',getpass.getuser(),'--cd',str(ROOT),'--exec','/usr/bin/python3',str(Path(__file__).resolve()),
          '--watch',str(directory),'--deadline',str(deadline)]
    if pilot:argv.append('--pilot')
    args=','.join(ps_string(x) for x in argv)
    # Querying --list --running does not start a stopped distro. The host
    # coordinator is a finite ordinary process with no service or startup entry.
    maximum_attempts=max(8,int(hours*15))
    script=f"""
$ErrorActionPreference='Stop'
$wsl=Join-Path $env:SystemRoot 'System32/wsl.exe'
$deadline={deadline}
$tries=0
while (([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() -lt $deadline) -and $tries -lt {maximum_attempts}) {{
  $running=@(& $wsl --list --running --quiet | ForEach-Object {{($_ -replace [char]0,'').Trim()}})
  if ($running -contains {ps_string(distro)}) {{
    $tries++
    $workerArgs=@({args})
    & $wsl @workerArgs
    if ($LASTEXITCODE -eq 23 -or $LASTEXITCODE -eq 24) {{break}}
  }}
  Start-Sleep -Seconds 30
}}
"""
    token=base64.b64encode(script.encode('utf-16-le')).decode('ascii')
    pid=int(windows("$p=Start-Process -FilePath (Join-Path $PSHome 'powershell.exe') -WindowStyle Hidden -PassThru "+
                    "-ArgumentList '-NoLogo -NoProfile -NonInteractive -EncodedCommand "+token+"'; Write-Output $p.Id"))
    publish_text(directory/'host.json',json.dumps(dict(windows_pid=pid,deadline=deadline,maximum_boot_attempts=maximum_attempts,
        script=script,stop_file=str(directory/'stop')),indent=2)+'\n')
    print(json.dumps(dict(pid=pid,directory=str(directory),deadline=deadline)))


def main():
    p=argparse.ArgumentParser(description=__doc__);action=p.add_mutually_exclusive_group()
    action.add_argument('--host',type=Path);action.add_argument('--watch',type=Path)
    p.add_argument('--hours',type=float,default=4);p.add_argument('--deadline',type=int)
    p.add_argument('--pilot',action='store_true',help='select only the single R82 normal encoder comparison on core 6')
    a=p.parse_args()
    if a.pilot and not (a.host or a.watch):p.error('the individual pilot requires a host or watch invocation')
    if a.host:host(a.host,a.hours,a.pilot)
    elif a.watch:
        if not a.deadline:p.error('the finite host watcher needs its original deadline')
        result=watch(a.watch,a.deadline,a.pilot)
        # A killed WSL client can return zero on the Windows side. Use deliberate
        # completion codes that the host can distinguish from that disconnect.
        return 23 if result==0 else 24
    else:resume()
    return 0


if __name__=='__main__':
    sys.exit(main())
