#!/usr/bin/env python3
"""Rebuild the NJ2 integer dictionaries from the original, hash-checked BVI-DVC inputs."""
from __future__ import annotations
from pathlib import Path
import argparse,csv,hashlib,shutil,subprocess,os,tempfile
here=Path(__file__).resolve().parent
def digest(f):
 h=hashlib.sha256()
 with Path(f).open('rb') as fi:
  for b in iter(lambda:fi.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def rows(fn):return list(csv.DictReader((here/'metadata'/fn).open(encoding='utf-8-sig')))
def call(args,where=here):
 print(' '.join(map(str,args)),flush=True)
 subprocess.run([str(s)for s in args],cwd=where,check=True)
def collect(args,folder):
 assert args.hhi and args.streams
 if not (args.hhi/'source/Lib/CommonLib/TypeDef.h').exists():raise SystemExit('Specify the root of the delivered NJ2 HHI project')
 with tempfile.TemporaryDirectory(dir=folder)as td:
  root=Path(td)/'HHI'
  shutil.copytree(args.hhi,root,ignore=shutil.ignore_patterns('.git','build','lib','bin'))
  shutil.copytree(here/'collector',root,dirs_exist_ok=True)
  call(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],root)
  call(['cmake','--build','build/vscode-r','--target','DecoderApp','--parallel',str(args.jobs)],root)
  decoder=root/'bin/release/DecoderApp'
  needed=rows('bvi.csv')
  paths={p.stem:p for p in args.streams.rglob('*.bin') if p.is_file()}
  for row in needed[:1]if args.capture_check else needed:
   key=row['case'];d=folder/'traces'/key;d.mkdir(exist_ok=True,parents=True)
   inp=paths.get(key)
   if not inp or digest(inp)!=row['source']:raise SystemExit(f'Missing or different Current input {key}.bin')
   if not (d/'n1.dat').is_file():
    call([decoder,'-b',inp,'--SEIDecodedPictureHash=1'],d)
   if digest(d/'n1.dat')!=row['data']:raise SystemExit(f'Unexpected trace {key}')
   print(key,'confirmed')
 return folder/'traces'
def train(args):
 out=args.out.resolve()
 if out==here or out.is_relative_to(here/'collector')or out.is_relative_to(here/'metadata'):raise SystemExit('Use a separate output directory')
 out.mkdir(parents=True,exist_ok=True)
 if args.streams:
  if not args.hhi:raise SystemExit('Missing --hhi')
  src=collect(args,out)
  if args.capture_check:return
 else:src=args.traces
 if not src:raise SystemExit('Specify --traces, or --streams and --hhi')
 for x in rows('bvi.csv'):
  if digest(src/x['case']/'n1.dat')!=x['data']:raise SystemExit('BVI trace mismatch '+x['case'])
 app=out/'fit'
 call(['g++','-std=c++17','-O3','-march=native','-ffp-contract=off','-DCM_TRAINER=1','lab/fit.cpp','-o',app])
 frozen={r['name']:r for r in rows('final_training.csv')}
 # Select the address dictionaries on the original 23-source partition.
 for g,label,n,k in [(0,'preS',36,0),(1,'preJ',34,2)]:
  call([app,src,g,0,6,n,k,'fast',140,'greedy',out/label])
  expected=frozen['S05' if g==0 else 'K06']['seed_hash']
  if digest(out/label)!=expected:raise SystemExit('Seed dictionary mismatch '+label)
 for tag in ['S05','K06','S09','K10']:
  spec=frozen[tag];seed=out/spec['seed']
  call([app,src,*[spec[q]for q in ['bank','all','stride','n','policy','pool','smooth']],seed,out/tag])
  if digest(out/tag)!=spec['sha']:raise SystemExit('Integer dictionary mismatch '+tag)
  print('verified',tag,digest(out/tag),flush=True)
 for name,f,r in [('M30','S05','K06'),('M34','S09','K10')]:
  cells=sum([(out/k).read_text().splitlines()[1:] for k in [f,r]],[])
  assert len(cells)==56
  with (out/(name+'.inl')).open('w')as fp:
   fp.write('static constexpr unsigned char nj2'+name+'[56][32]={\n')
   for line in cells:
    data=list(map(int,line.split()));xs=data[6:]
    assert len(xs)==64 and min(xs)>=0 and max(xs)<16
    fp.write('  {'+','.join(str(xs[j]+16*xs[j+32])for j in range(32))+'},\n')
   fp.write('};\n')
  (out/(name+'.txt')).write_text('56\n'+'\n'.join(cells)+'\n')
  print(name,'56 rows exported',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 q=p.add_mutually_exclusive_group(required=True);q.add_argument('--traces',type=lambda s:Path(s).resolve());q.add_argument('--streams',type=lambda s:Path(s).resolve())
 p.add_argument('--hhi',type=lambda s:Path(s).resolve());p.add_argument('--out',type=Path,required=True)
 p.add_argument('--capture-check',action='store_true');p.add_argument('--jobs',type=int,default=3)
 a=p.parse_args()
 if a.capture_check and not a.streams:p.error('--capture-check needs --streams')
 if not 1<=a.jobs<=6:p.error('use 1 to 6 compiler jobs')
 train(a)
