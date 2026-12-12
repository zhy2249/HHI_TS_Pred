#!/usr/bin/env python3
"""Build and check a local DMTCP restarter that advances the kernel program break in bounded reservations."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from ts_durable_result import sync_files
from ts_native_checkpoint import libraries,save_json
from ts_r20_window import ROOT,sha

REV='e015fca84038a87a21da4b03750ac1e7ade5a1fe'
RECOVERY=ROOT/'runs/ts_recovery_20261212_boot'
WORK=RECOVERY/'bounded_heap'
ORIGINAL=RECOVERY/'dmtcp-local/bin'


def build():
    original=RECOVERY/'dmtcp-4.1.1';relative=Path('src/mtcp/mtcp_restart.c')
    expected=subprocess.check_output(['git','show',f'{REV}:{relative}'],cwd=original,text=True)
    if (original/relative).read_text()!=expected:raise ValueError('original DMTCP source changed')
    site='    new_brk = (uint64_t) mtcp_sys_brk(rinfo->ckptHdr.savedBrk);'
    change=site+'''
    if (new_brk == current_brk && current_brk < rinfo->ckptHdr.savedBrk) {
      /* Linux can reject the virtual gap between the static restore loader
       * and a PIE application's original heap. Release each temporary
       * reservation as soon as the kernel has advanced mm->brk. */
      unsigned steps = 0;
      const uint64_t chunk = 256ULL * 1024 * 1024;
      while (current_brk < rinfo->ckptHdr.savedBrk) {
        const uint64_t goal = rinfo->ckptHdr.savedBrk - current_brk > chunk
                            ? current_brk + chunk : rinfo->ckptHdr.savedBrk;
        new_brk = (uint64_t) mtcp_sys_brk(goal);
        if (new_brk != goal) {
          mtcp_printf("Bounded heap reservation failed; refusing an inconsistent process image.\\n");
          mtcp_abort();
        }
        const uint64_t first = (current_brk + 4095) & ~4095ULL;
        const uint64_t end = (new_brk + 4095) & ~4095ULL;
        if (end > first && mtcp_sys_munmap((void*) first, end - first) == -1) {
          mtcp_abort();
        }
        current_brk = new_brk;
        ++steps;
      }
      mtcp_printf("Restored kernel heap in %d bounded reservations.\\n", steps);
    }'''
    if expected.count(site)!=1 or os.sysconf('SC_PAGE_SIZE')!=4096:raise ValueError('wrong DMTCP site or page geometry')
    src=WORK/'source';installed=WORK/'tools';WORK.mkdir(exist_ok=True)
    if not src.exists():shutil.copytree(original,src,ignore=shutil.ignore_patterns('.git'))
    file=src/relative;target=expected.replace(site,change)
    if file.read_text()!=target:file.write_text(target)
    with (WORK/'build.log').open('a') as f:subprocess.run(['make','-C',str(src/'src/mtcp'),'build'],stdout=f,stderr=subprocess.STDOUT,check=True)
    if not installed.exists():shutil.copytree(ORIGINAL.parent,installed,symlinks=True)
    loader=installed/'bin/mtcp_restart'
    if sha(loader)!=sha(src/'bin/mtcp_restart'):shutil.copy2(src/'bin/mtcp_restart',loader)
    a=libraries(ORIGINAL);b=libraries(installed/'bin')
    if {k for k in a if a[k]!=b.get(k)}!={'bin/mtcp_restart'} or set(a)!=set(b):raise ValueError('more than the recovery loader changed')
    sync_files([file,loader])
    save_json(WORK/'build.json',dict(revision=REV,source=sha(original/relative),patched_source=sha(file),
        original=a['bin/mtcp_restart'],loader=b['bin/mtcp_restart'],chunk_bytes=256<<20,page_bytes=4096,other_binaries_and_libraries_identical=True))
    return installed/'bin'


TEST='''#include <fcntl.h>
#include <malloc.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <unistd.h>
int main(int argc,char **argv) {
  if(argc!=3 || !mallopt(M_MMAP_MAX,0))return 2;
  size_t n=65536; unsigned char *a=malloc(n);
  if(!a)return 3;
  for(size_t i=0;i<n;i++)a[i]=(unsigned char)(19*i+7);
  uintptr_t expected=(uintptr_t)syscall(SYS_brk,0);
  int fd=open(argv[1],O_CREAT|O_WRONLY,0600);if(fd<0)return 4;close(fd);
  while(access(argv[2],F_OK)!=0)usleep(10000);
  if((uintptr_t)syscall(SYS_brk,0)!=expected || (uintptr_t)sbrk(0)!=expected)return 5;
  unsigned char *b=malloc(32UL<<20);if(!b)return 6;
  for(size_t i=0;i<(32UL<<20);i+=4096)b[i]=a[i%n];
  volatile unsigned long sum=0;
  for(size_t i=0;i<(32UL<<20);i+=4096)sum+=b[i];
  uintptr_t after=(uintptr_t)syscall(SYS_brk,0);
  fprintf(stderr,"HEAP_TARGET checksum=%lu kernel_libc_agree=%d kernel_brk_grew=%d\\n",
          sum,(int)(after==(uintptr_t)sbrk(0)),(int)(after>expected));
  return sum==8192UL*7 && after==(uintptr_t)sbrk(0) ? 0 : 7;
}
'''


def probe(patched):
    done=WORK/'verified.json'
    if done.exists():
        m=json.loads(done.read_text())
        if m['loader']!=sha(patched/'mtcp_restart') or any(sha(WORK/k)!=v for k,v in m['files'].items()):raise ValueError('bounded heap diagnostic changed')
        return
    import tempfile
    d=Path(tempfile.mkdtemp(prefix='probe_',dir=WORK));src=d/'heap.c';src.write_text(TEST);exe=d/'heap'
    subprocess.run(['cc','-O2','-fPIE','-pie',str(src),'-o',str(exe)],check=True)
    (d/'control_continue').touch()
    with (d/'plain.log').open('xb') as f:
        subprocess.run([str(exe),str(d/'control_ready'),str(d/'control_continue')],stdout=f,stderr=subprocess.STDOUT,check=True)
    options=['--new-coordinator','--coord-port','0','--ckptdir',str(d),'-i','0']
    env={k:v for k,v in os.environ.items() if not k.startswith('DMTCP_')};env.update(DMTCP_GZIP='0',DMTCP_CHECKPOINT_DIR=str(d))
    with (d/'start.log').open('xb') as f:
        proc=subprocess.Popen([str(ORIGINAL/'dmtcp_launch'),*options,'--port-file',str(d/'port'),str(exe),str(d/'ready'),str(d/'continue')],
                              env=env,cwd=d,stdout=f,stderr=subprocess.STDOUT)
        for _ in range(300):
            if (d/'ready').exists():break
            if proc.poll() is not None:raise ValueError('heap fixture ended before checkpoint')
            time.sleep(.05)
        control=[str(ORIGINAL/'dmtcp_command'),'-p',(d/'port').read_text().strip(),'-kc']
        stopped=subprocess.run(control,env=env,capture_output=True,timeout=30)
        f.write(stopped.stdout+stopped.stderr)
        if stopped.returncode and b'Computation was checkpointed and killed.' not in stopped.stdout+stopped.stderr:
            stopped.check_returncode()
        proc.wait(timeout=35)
    imgs=list(d.glob('ckpt_heap_*.dmtcp'))
    if len(imgs)!=1:raise ValueError('missing completed original PIE image')
    (d/'continue').touch()
    cmd=[str(patched/'dmtcp_restart'),*options,'--port-file',str(d/'restored.port'),str(imgs[0])]
    with (d/'restored.log').open('xb') as f:subprocess.run(cmd,env=env,cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=120)
    if 'bounded reservations' not in (d/'restored.log').read_text(errors='replace'):raise ValueError('bounded path was not exercised')
    target='HEAP_TARGET checksum=57344 kernel_libc_agree=1 kernel_brk_grew='
    plain=(d/'plain.log').read_text();actual=(d/'restored.log').read_text()+(d/'start.log').read_text()
    if target not in plain or target not in actual:raise ValueError('malloc payload or post-allocation kernel/library agreement unverified')
    files=[src,exe,imgs[0],d/'plain.log',d/'start.log',d/'restored.log',WORK/'build.json'];sync_files(files)
    save_json(done,dict(loader=sha(patched/'mtcp_restart'),fixture='original PIE memory and exact kernel brk before a successful 32 MiB post-restart malloc',
                       ordinary_kernel_break_grew=target+'1' in plain,restored_kernel_break_grew=target+'1' in actual,
                       files={str(p.relative_to(WORK)):sha(p) for p in files}))


if __name__=='__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    probe(build())
