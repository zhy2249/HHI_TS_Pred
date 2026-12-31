from pathlib import Path as P
import shutil,re,sys,os
v=sys.argv[1]; variant=int(v[-1]); t=P(v)
t.mkdir(exist_ok=True)
for s in ('cmake','thirdparty','tests','scripts','models','cfg','CMakeLists.txt','CMakePresets.json','Makefile','COPYING'):
 if not (t/s).exists():
  if P(s).is_file():shutil.copyfile(s,t/s)
  else:shutil.copytree(s,t/s)
b=P('prev' if v.startswith('old') else 'proj')/'source'
def save(n,x):
 n.parent.mkdir(parents=True,exist_ok=True)
 if not n.is_file()or n.read_bytes()!=x:
  n.write_bytes(x)
for f in b.rglob('*'):
 if not f.is_file():continue
 x=f.read_bytes()
 if f.name=='TypeDef.h':
  x,n=re.subn(rb'^#define JVET_BJUT_ATG_E10 3$',b'#define JVET_BJUT_ATG_E10 %d'%variant,x,flags=re.M);assert n==1
 save(t/'source'/f.relative_to(b),x)
