from core import *
if __name__=='__main__':
 paths=rd(meta/'inputs.json')
 for k,t in paths.items():
  if t['role']=='fit':
   q=root/'traces'/k;ok=rd(q/'ok.json')
   assert sha(q/'events.dat')==ok['digest'] and t['sha256']==ok['trial']['src'] and t['role']==ok['trial']['role']
 build=run(['g++','-O3','-std=c++17','-pthread','fit.cpp','-o',root/'bin/fit'],lab,'fitbuild')
 log('build',build)
 st=run([root/'bin/fit'],lab,'fit')
 assert len(list((root/'models').glob('*.txt')))==300
 log('training',st)
