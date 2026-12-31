#!/usr/bin/env python3
"""NJ3. Reproduce the independent selection and refit of the five S banks from hash-checked BVI-DVC streams or observations."""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import argparse,csv,hashlib,shutil,subprocess,os,tempfile
here=Path(__file__).resolve().parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as fi:
  for data in iter(lambda:fi.read(1024*1024),b''):h.update(data)
 return h.hexdigest()
def rows(fn):
 with (here/'metadata'/fn).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def call(args,where=here):
 subprocess.run([str(s)for s in args],cwd=where,check=True)
def verify(row,d):
 for j in range(2,7):
  p=d/f'g{j}.dat'
  if not p.is_file()or digest(p)!=row[f'g{j}']:raise SystemExit(f'Unexpected trace {p}')
def collect(args,out):
 if not (args.hhi/'source/Lib/CommonLib/TypeDef.h').is_file():raise SystemExit('Use the original extracted NJ3-HHI directory')
 if out.is_relative_to(args.hhi):raise SystemExit('Output must be outside HHI')
 with tempfile.TemporaryDirectory(dir=out)as td:
  root=Path(td)/'HHI'
  shutil.copytree(args.hhi,root,ignore=shutil.ignore_patterns('.git','build','lib','bin'))
  shutil.copytree(here/'collector',root,dirs_exist_ok=True)
  call(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],root)
  call(['cmake','--build','build/vscode-r','--target','DecoderApp','--parallel',str(args.jobs)],root)
  decoder=root/'bin/release/DecoderApp'
  cases=rows('input.csv')
  for row in (cases[:1]if args.capture_check else cases):
   k=row['case'];d=out/'traces'/k;d.mkdir(exist_ok=True,parents=True);inp=args.streams/(k+'.bin')
   if not inp.is_file() or digest(inp)!=row['source']:raise SystemExit('Missing or unexpected Current stream '+str(inp))
   (d/'training.seed').write_text(row['seed']+'\n')
   if not all((d/f'g{j}.dat').exists()for j in range(2,7)):call([decoder,'-b',inp,'--SEIDecodedPictureHash=1'],d)
   verify(row,d)
   print(k,'verified',flush=True)
 return out/'traces'
def train(a):
 out=a.out.resolve()
 if out==here or out.is_relative_to(here/'collector')or out.is_relative_to(here/'metadata'):raise SystemExit('Use an independent output directory')
 out.mkdir(parents=True,exist_ok=True)
 src=collect(a,out)if a.streams else a.traces
 if a.capture_check:return
 for x in rows('input.csv'):verify(x,src/x['case'])
 app=out/'fit'
 call(['g++','-O3','-std=c++17','-fno-fast-math','-ffp-contract=off','-march=native','-DCM_TRAINER=1','lab/fit.cpp','-o',app])
 for x in rows('protocol.csv'):
  if a.family and str(a.family)!=x['f']:continue
  dest=out/x['name']
  seed='greedy'if x['seed']=='greedy'else out/x['seed']
  args=[app,src,x['f'],int(x['phase']=='final'),x['stride'],x['n'],x['cap'],x['bits'],x['policy'],x['field'],x['smooth'],x['balance'],x['rounds'],seed,dest]
  call(args)
  if digest(dest)!=x['model']:raise SystemExit('Non-matching model '+x['name'])
  print(dest.name,digest(dest),'verified',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 path=lambda v:Path(v).resolve()
 q=p.add_mutually_exclusive_group(required=True)
 q.add_argument('--traces',type=path);q.add_argument('--streams',type=path)
 p.add_argument('--hhi',type=path);p.add_argument('--out',type=path,required=True)
 p.add_argument('--jobs',type=int,default=3,choices=range(1,7));p.add_argument('--family',type=int,choices=range(2,7));p.add_argument('--capture-check',action='store_true')
 a=p.parse_args()
 if a.streams and not a.hhi or a.capture_check and not a.streams:p.error('--streams requires --hhi, --capture-check requires --streams')
 train(a)
