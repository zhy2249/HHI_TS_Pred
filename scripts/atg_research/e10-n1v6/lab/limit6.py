"""Restrict concurrent pressure on the host. Drop clean pages of this experiment only."""
from pathlib import Path
import os,time
home=Path(__file__).resolve().parents[1]
def discard(p):
 try:
  with Path(p).open('rb')as f:
   if os.fstat(f.fileno()).st_size>=512*1024:os.posix_fadvise(f.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 except (OSError,AttributeError):pass
def reduce():
 for part in ('models','traces','bin','products','replay','supplement','tests','objects','release','HHI/lib','plain/lib','off/lib','HHI/build','plain/build','off/build'):
  for d,ds,fs in os.walk(home/part):
   for n in fs:
    p=Path(d)/n
    try:
     if p.stat().st_size>=1048576:discard(p)
    except OSError:pass
def limited():
 f=home/'log/windows.csv'
 v={q.split(':')[0]:int(q.split()[1])for q in Path('/proc/meminfo').read_text().splitlines()if q.startswith(('MemFree:','MemTotal:'))}
 if f.exists()and time.time()-f.stat().st_mtime<45:
  try:
   _,vmem,phys,wsl=f.read_text().strip().splitlines()[-1].split(',')
   return int(vmem)<8*1048576 or int(phys)<2850000 or int(wsl)>13400000
  except (ValueError,IndexError):pass
 return v['MemTotal']-v['MemFree']>12288000
def guard():
 if not (home/'log/windows.csv').exists():return
 while limited():
  reduce();time.sleep(8)
if __name__=='__main__':
 reduce()
 if 'wait' in __import__('sys').argv:guard()

