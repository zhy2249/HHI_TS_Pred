# Cost ablations on event data only. These variants never decode a stream.
from pathlib import Path
import sys,re,subprocess,concurrent.futures,statistics
from entropy import gen
here=Path(__file__).resolve().parent
r=Path(sys.argv[1]);r3=Path(sys.argv[2])
def build(tag):
    out=gen(r/tag,'')
    b=out/'Atg82.h';h=out/'Atg83Direct.h'
    x=b.read_text();y=h.read_text()
    if 's' in tag:y=re.sub(r'static inline int delta83_(\d+)\((.*?)\)\n\{.*?\n\}',r'static inline int delta83_\1(\2)\n{ return 0;\n}',y,flags=re.S)
    if 'a' in tag:y=re.sub(r'  pending.selected=.*? : row;','  return row;',y,flags=re.S)
    def delete(ss):
        return re.sub(r'const int extra = .*?;\n',r'const int extra = 0;\n',ss,flags=re.S)
    if 'b' in tag:x=delete(x);y=delete(y)
    if 'e' in tag:
        x=re.sub(r'const int e0 = AtgE4::adjustment.*?;\n  const int e2 = .*?;\n','const int e0=0, e1=0, e2=0, e3=0;\n',x,flags=re.S)
        y=re.sub(r'const int e0 = AtgE4::adjustment.*?;\n  const int e2 = .*?;\n','const int e0=0, e1=0, e2=0, e3=0;\n',y,flags=re.S)
    if 'z' in tag:y=re.sub(r'  if\\(c == 1223.*?\\n\\}',r'  return q;\n}',y,flags=re.S)
    b.write_text(x);h.write_text(y)
    subprocess.run(['g++','-O3','-fPIC','-msse4.1','-std=gnu++17','-I'+str(out),'-Isource/Lib/CommonLib',str(here/'trace.cpp'),'-o',str(out/'trace')],check=True)
tags=['orig','s','sa','b','be','e','sabe']
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(build,tags))
for tag in tags:
    v=['BQMall_s256_q22','PartyScene_s16_q37','Johnny_s64_q27','KristenAndSara_s64_q37']
    x=subprocess.check_output(['taskset','-c','10',str(r/tag/'trace'),'5','2',*[str(r3/'data'/p) for p in v]],text=True)
    print(tag,statistics.median(float(z.split(',')[-1]) for z in x.splitlines()),flush=True)
