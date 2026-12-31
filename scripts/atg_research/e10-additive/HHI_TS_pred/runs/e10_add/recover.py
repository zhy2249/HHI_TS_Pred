from pathlib import Path as P
import sys,subprocess,time
for v in sys.argv[1:]:
 bad=[]
 for f in P(v,'build').rglob('*.o'):
  b=f.read_bytes()
  if len(b)<64 or not b.startswith(b'\x7fELF') or b[-64:]==b'\0'*64 or int.from_bytes(b[40:48],'little')+int.from_bytes(b[60:62],'little')*64!=len(b):bad.append(f)
 for p in [P(v,'lib/release'),P(v,'bin/release')]:
  bad.extend(f for f in p.iterdir() if f.is_file() and (f.stat().st_size==0 or open(f,'rb').read(1)==b'\0'))
 for f in bad:
  dst=P('incomplete',str(int(time.time())),f)
  dst.parent.mkdir(parents=True,exist_ok=True);f.rename(dst)
 print(v,len(bad))
