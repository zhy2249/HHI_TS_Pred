"""Optional local recovery. Keep at most one concurrent checkpoint on the workstation."""
import fcntl
from pathlib import Path
import os
import subprocess
import time

def guarded(command,env,dest,cwd,tools,log):
    coord=dest/'port'
    coord.unlink(missing_ok=True)
    step=int(os.environ['E4_INTERVAL'])
    command[command.index('--interval')+1]='0'
    command[1:1]=['--port-file',coord]
    lockfile=Path(os.environ['E4_QUEUE_LOCK'])
    with subprocess.Popen(command,env=env,cwd=cwd,stdout=log,stderr=subprocess.STDOUT) as job:
        while job.poll() is None:
            try:
                job.wait(timeout=step)
                break
            except subprocess.TimeoutExpired:
                pass
            with lockfile.open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                if job.poll() is not None:break
                images=lambda: [(x,x.stat().st_mtime_ns) for x in dest.glob('ckpt_EncoderApp_*.dmtcp')]
                before=images()
                port=coord.read_text().strip()
                if not port.isdecimal():raise ValueError('bad checkpoint port')
                res=subprocess.run([tools/'dmtcp_command','-p',port,'--bcheckpoint'],env=env,cwd=cwd,
                                   stdout=log,stderr=subprocess.STDOUT)
                if res.returncode and job.poll() is None:
                    print(time.ctime(),dest.parent.name,'checkpoint request failed',res.returncode,flush=True)
                    continue
                for _ in range(240):
                    if job.poll() is not None or images()!=before:break
                    time.sleep(.25)
                now=images()
                if now and now!=before:
                    for path in (dest/'stream.bin',dest/'audit.log',dest/'encode.log',now[0][0],dest):
                        fd=os.open(path,os.O_RDONLY)
                        try:os.fsync(fd)
                        finally:os.close(fd)
                    print(time.ctime(),dest.parent.name,dest.name,'checkpoint',
                          (dest/'encode.log').read_bytes().count(b'POC '),flush=True)
                time.sleep(1)
        if job.wait()!=0:raise subprocess.CalledProcessError(job.returncode,command)
