#!/usr/bin/env python3
"""ATG 20261231. List by default, or verify/extract selected files. No codec is started."""
import argparse,os,sys,hashlib,stat,json,csv,tempfile,zipfile,shutil,time
from pathlib import Path
from contextlib import contextmanager
here=Path(__file__).resolve().parent
default=Path('/mnt/e/HHI_TS_pred_archive/ATG-20261231')
def checks(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as inp:
  for b in iter(lambda:inp.read(2**20),b''):
   h.update(b)
   try:os.posix_fadvise(inp.fileno(),inp.tell()-len(b),len(b),os.POSIX_FADV_DONTNEED)
   except (AttributeError,OSError):pass
 return h.hexdigest()
def safe(s):
 q=Path(s)
 if q.is_absolute() or set(q.parts).intersection({'.git','..','.ssh','.aws','.codex-private','.env'}) or not q.parts:raise ValueError(s)
 return q
def getroot():
 return here if (here/'packages').is_dir() and (here/'records').is_dir()else default
def checkdir(t):
 if t.resolve()!=t:raise ValueError('Directory must not traverse symlinks '+str(t))
def stream(arc,rec,out=None):
 h=hashlib.sha256();n=0
 def transfer(data):
  nonlocal n
  for b in iter(lambda:data.read(2**20),b''):
   n+=len(b);h.update(b)
   if out:
    out.write(b)
    if n%(16*2**20)==0:
     out.flush();os.fsync(out.fileno())
     try:os.posix_fadvise(out.fileno(),0,n,os.POSIX_FADV_DONTNEED)
     except (AttributeError,OSError):pass
   if not rec['entry']:
    try:os.posix_fadvise(data.fileno(),n-len(b),len(b),os.POSIX_FADV_DONTNEED)
    except (AttributeError,OSError):pass
 file=arc/safe(rec['storage'])
 if rec['entry']:
  with zipfile.ZipFile(file)as f,f.open(rec['entry'])as data:transfer(data)
 else:
  with file.open('rb')as data:transfer(data)
 if h.hexdigest()!=rec['sha256']or n!=int(rec['bytes']):raise ValueError('Invalid data: '+rec['path'])
def put(arc,f,r,original,first):
 checkdir(f.parent);f.parent.mkdir(parents=True,exist_ok=True)
 def state():
  if os.path.lexists(f):
   if original and not r['entry'] and f.is_symlink()and f.readlink()==arc/safe(r['storage']):return 'replace'
   if f.is_file()and not f.is_symlink()and f.stat().st_size==int(r['bytes'])and digest(f)==r['sha256']:return 'equal'
   raise FileExistsError('Not overwriting '+str(f))
  return 'new'
 st=state()
 if st=='equal':return f
 if first is not None:
  if st!='new' or digest(first)!=r['sha256']:raise RuntimeError('Link conflict')
  os.link(first,f);return f
 fd,name=tempfile.mkstemp(dir=f.parent,prefix='.atg31-')
 try:
  with os.fdopen(fd,'wb')as dst:
   stream(arc,r,dst);dst.flush();os.fsync(dst.fileno())
  os.chmod(name,int(r['mode'],8)&0o777);ts=int(r['mtime_ns']);os.utime(name,ns=(ts,ts))
  if state()!=st:raise RuntimeError('Target changed')
  if st=='new':os.link(name,f)
  else:os.replace(name,f)
 finally:
  if os.path.lexists(name):os.unlink(name)
 return f
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--match',default='');a.add_argument('--archive',type=Path,default=getroot())
 group=a.add_mutually_exclusive_group()
 group.add_argument('--verify',action='store_true');group.add_argument('--out',type=Path);group.add_argument('--original',action='store_true')
 opt=a.parse_args();arc=opt.archive.resolve()
 if opt.original and not opt.match:a.error('Provide --match for in-place restoration')
 fn=arc/'INDEX.csv'
 roots=json.loads(fn.with_name('roots.json').read_text())
 items=[r for r in checks(fn)if opt.match in r['path']]
 if not items:raise SystemExit('No matches')
 visited=set();total=0;orig={}
 for r in items:
  rel=safe(r['path']);key=r['storage'],r['entry']
  if not(opt.verify or opt.out or opt.original):print(rel,r['kind'],r['bytes'])
  elif opt.verify:
   if key not in visited:stream(arc,r)
  else:
   if opt.original:
    p=Path(roots[rel.parts[0]]).joinpath(*rel.parts[1:])
    if not Path(roots[rel.parts[0]]).is_dir():raise FileNotFoundError('Missing project root')
   else:p=opt.out.absolute()/rel
   if arc in p.parents:raise RuntimeError('Output directory must be separate from archive')
   orig[key]=put(arc,p,r,opt.original,orig.get(key))
  if key not in visited:total+=int(r['bytes'])
  visited.add(key)
 print('Done',len(items),'paths',len(visited),'members',total,'bytes')
if __name__=='__main__':main()
