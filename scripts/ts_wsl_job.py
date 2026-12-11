#!/usr/bin/env python3
"""Run one explicitly named local experiment under a foreground Windows WSL client."""
import argparse
import base64
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from ts_durable_result import publish_text, sync_directory, sync_files


ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = '/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'


def record(path, value):
    publish_text(path, json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def ps_string(value):
    return "'" + value.replace("'", "''") + "'"


def windows(script):
    encoded = base64.b64encode(script.encode('utf-16-le')).decode('ascii')
    proc = subprocess.run([POWERSHELL, '-NoLogo', '-NoProfile', '-NonInteractive',
                           '-EncodedCommand', encoded], capture_output=True, check=True, timeout=30)
    return proc.stdout.decode('ascii').strip()


def worker(directory):
    plan = json.loads((directory / 'plan.json').read_text())
    os.chdir(plan['cwd'])
    if plan['cpu'] is not None:
        os.sched_setaffinity(0, {plan['cpu']})
    record(directory / 'started.json', dict(pid=os.getpid(), boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
           affinity=sorted(os.sched_getaffinity(0)), time=time.time(), start_ticks=Path('/proc/self/stat').read_text().rsplit(')', 1)[1].split()[19]))
    out, err = directory / 'stdout', directory / 'stderr'
    with out.open('xb') as so, err.open('xb') as se:
        process = subprocess.run(plan['command'], stdin=subprocess.DEVNULL, stdout=so, stderr=se)
    sync_files([out, err])
    record(directory / 'finished.json', dict(returncode=process.returncode, time=time.time()))
    return process.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', type=Path)
    parser.add_argument('--job', type=Path)
    parser.add_argument('--cpu', type=int)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.worker:
        return worker(args.worker)
    cmd = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not args.job or not cmd or not os.environ.get('WSL_DISTRO_NAME'):
        parser.error('supply a new --job directory and a command in WSL')
    directory = args.job.resolve()
    if not directory.is_relative_to(ROOT / 'runs'):
        parser.error('job directories belong under the experiment worktree runs directory')
    directory.mkdir(parents=True, exist_ok=False)
    sync_directory(directory.parent)
    record(directory / 'plan.json', dict(cwd=str(ROOT), command=cmd, cpu=args.cpu))
    argv = ['-d', os.environ['WSL_DISTRO_NAME'], '-u', getpass.getuser(), '--cd', str(ROOT),
            '--exec', '/usr/bin/python3', str(Path(__file__).resolve()), '--worker', str(directory)]
    script = "$ErrorActionPreference='Stop'; $p=Start-Process -FilePath (Join-Path $env:SystemRoot 'System32/wsl.exe') " + \
             '-ArgumentList ' + ps_string(subprocess.list2cmdline(argv)) + " -WindowStyle Hidden -PassThru; Write-Output $p.Id"
    pid = int(windows(script))
    record(directory / 'windows.json', dict(wsl_client_pid=pid, argv=argv, time=time.time()))
    print(json.dumps(dict(job=str(directory), windows_pid=pid)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
