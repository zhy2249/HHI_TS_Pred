from runner import *
from concurrent.futures import ThreadPoolExecutor
import shlex,difflib
def trial(v):
 app=t0=root/'compile'/'B0'
 s=root/'compile'/'D0'
 paths=[t0,s]
 a=[]
 for p in paths:
  rel='CommonLib' if v in ('TrQuant','DepQuant')else 'EncoderLib'
  f=p/'build/source/Lib'/rel/'CMakeFiles'/(rel+'.dir')/'flags.make'
  src=p/'source/Lib'/rel/(v+'.cpp')
  flags=sum([shlex.split(re.search(r'^'+k+' = (.*)',f.read_text(),re.M)[1])for k in ['CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS']],[])
  cmd=['c++',*flags,'-E','-P','-DJVET_BJUT_TQ18=1',str(src)]
  y=subprocess.run(cmd,capture_output=True,check=True).stdout
  a.append(re.sub(rb'\s+',b'',y.replace(str(p).encode(),b'ROOT')))
 a=[re.sub(rb'<<":"<<[0-9]+<<":"',b"LINE",s) for s in a]
 print(v,len(a[0]),len(a[1]),a[0]==a[1],flush=True)
 if a[0]!=a[1]:
  j=next(i for i in range(min(map(len,a))) if a[0][i]!=a[1][i])
  print(j,a[0][j-50:j+73],a[1][j-50:j+73],flush=True)
if __name__=='__main__':
 for u in ['TrQuant','DepQuant','IntraSearch','InterSearch']:trial(u)
