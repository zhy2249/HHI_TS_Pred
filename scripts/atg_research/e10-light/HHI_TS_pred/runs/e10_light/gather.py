import subprocess,sys,concurrent.futures,json,os,re,hashlib
from pathlib import Path as P
u=P(sys.argv[1]);app=u/'observe/Observer'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
hh=sha(app)
def run(t):
 sc,k,n,b=t.split();p=P(b);out=P('trace',k).resolve();out.mkdir(parents=True,exist_ok=True)
 ref=json.loads((u/'trace'/k/'receipt.json').read_text())
 assert ref['observer']==hh and sha(p/'input.bin')==ref['input']
 log=out/'decode.log'
 if not (out/'checked').exists():
  with log.open('w') as fp:subprocess.run([app,'-b',p/'input.bin'],env=dict(os.environ,E10_CAPTURE=str(out)),cwd=out,check=True,stdout=fp,stderr=subprocess.STDOUT)
 assert log.read_text(errors='replace').count('(OK)')==int(n)
 for f,d in ref['files'].items():assert sha(out/f)==d,(k,f)
 (out/'checked').write_text(hh)
 print(sc,k,n,flush=True)
cases=P('files.txt').read_text().strip().splitlines()
with concurrent.futures.ThreadPoolExecutor(5) as pool: list(pool.map(run,cases))
