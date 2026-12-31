#!/usr/bin/env python3
"""Run from the unpacked NJ3-Q2 results directory, with the original BVI event files."""
import argparse,subprocess,hashlib,tempfile,csv,os
from pathlib import Path
def records(name):
 with Path(f'csv/{name}.csv').open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for block in iter(lambda:f.read(4<<20),b''):h.update(block)
 return h.hexdigest()
def call(args):
 subprocess.run(list(map(str,args)),check=True,stdout=subprocess.DEVNULL)
def main():
 if not __debug__:raise ValueError('Disable -O')
 ap=argparse.ArgumentParser()
 m=ap.add_mutually_exclusive_group(required=True)
 m.add_argument('--raw',type=Path,help='captured g2/g3 data before projection')
 m.add_argument('--wire',type=Path,help='projected g2/g3 data')
 ap.add_argument('--out',type=Path,required=True,help='unused directory to create')
 ap.add_argument('--models',default='SKV',help='any subset of SKV')
 a=ap.parse_args()
 if not a.models or set(a.models)-set('SKV'):ap.error('models must be drawn from SKV')
 out=a.out.resolve();raw=a.raw and a.raw.resolve();store=a.wire and a.wire.resolve()
 os.chdir(Path(__file__).resolve().parent);out.mkdir(parents=True)
 batch=records('inputs');assert len(batch)==137
 with tempfile.TemporaryDirectory(dir=out)as tmp:
  work=Path(tmp)
  def compile(app):
   call(['g++','-O3','-std=c++17','-march=native','-ffp-contract=off','-fno-fast-math','-DCM_TRAINER=1','lab/'+app+'.cpp','-o',work/app])
  compile('fit')
  if raw:
   store=work/'wire'
   for r in batch:
    (store/r['case']).mkdir(parents=True)
    for g in ['2','3']:
     assert digest(raw/r['case']/('g'+g+'.dat'))==r['h'+g],r['case']
   compile('grow');compile('project')
   for g,width,fields in [('2',33,154),('3',34,162)]:
    for r in records('growth'):
     if r['f']!=g:continue
     dst=work/('g'+g+'_'+r['method']+'.txt')
     call([work/'grow',raw,g,width,fields,r['subsample'],r['n'],r['method'],r['smooth'],dst])
     assert digest(dst)==r['sha'],r
    call([work/'project',raw,store,g,width,fields,f'metadata/trees{g}.list',f'metadata/files{g}_train.txt'])
    print('Rebuilt addresses',g,flush=True)
  for r in records('wire'):
   for g in ['2','3']:assert digest(store/r['case']/('g'+g+'.dat'))==r['h'+g],r['case']
  print('Verified BVI inputs',flush=True)
  sel={(r['f'],r['variant'])for r in records('choices')if r['tag']in a.models}
  for phase in ['design','final']:
   used=0
   for r in records(phase):
    if (r['f'],r['variant'])not in sel:continue
    init='greedy'if phase=='design'else out/r['seed']
    dst=out/r['name']
    call([work/'fit',store,r['f'],int(phase=='final'),*[r[k]for k in ('stride','n','cap','wb','policy','field','smooth','balance','passes')],init,dst])
    assert digest(dst)==r['model'],(r['name'],digest(dst),r['model'])
    print('Matched',r['name'],flush=True);used+=1
   assert used==len(sel)
if __name__=='__main__':main()
