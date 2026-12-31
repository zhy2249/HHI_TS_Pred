from pathlib import Path as P
import os,sys,shutil,hashlib,subprocess,concurrent.futures as cf,time,json
R=P(__file__).resolve().parent;W=R.parents[1];B=W.parents[1];H=R/'HHI'
X=B/'e10-mixed/HHI_TS_pred/runs/e10_mixed'
A=B/'e10-additive/HHI_TS_pred/runs/e10_add'
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def synced(p,b):
 if isinstance(b,str):b=b.encode()
 p.parent.mkdir(exist_ok=True,parents=True)
 if not p.exists()or p.read_bytes()!=b:
    f=p.with_suffix(p.suffix+'.tmp')
    with f.open('wb')as x:x.write(b);x.flush();os.fsync(x.fileno())
    f.replace(p)
def save(p,x):synced(p,json.dumps(x,indent=1))
def tree(i):return H if i==3 else R/('G'+str(i))
def setup(i):
 d=tree(i)
 if d!=H:
    for f in ['source','tests','thirdparty','scripts','cfg','cmake','models']:
        for p in (H/f).rglob('*'):
            if p.is_file():
                b=p.read_bytes()
                if p.name=='TypeDef.h':
                    assert b.count(b'#define JVET_BJUT_ATG_E10 3')==1
                    b=b.replace(b'#define JVET_BJUT_ATG_E10 3',b'#define JVET_BJUT_ATG_E10 %d'%i)
                synced(d/p.relative_to(H),b)
    for f in ['CMakeLists.txt','CMakePresets.json','COPYING','Makefile']:synced(d/f,(H/f).read_bytes())
 return d
def run(d,args,log):
 with (R/log).open('ab')as f:subprocess.run(args,cwd=d,stdout=f,stderr=f,check=True)
def build(i,j=5,targets=None):
 d=setup(i);fn=f'build{i}.log'
 print(time.ctime(),'starting',i,flush=True)
 run(d,['cmake','-S','.','-B','build/dev','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],fn)
 if targets is None:targets=(['CabacModelCollect']if i else[])+['EncoderApp','DecoderApp']
 run(d,['cmake','--build','build/dev','--target',*targets,'-j',str(j)],fn)
 print(time.ctime(),'built',i,flush=True)
if __name__=='__main__':
 for m in sys.argv[1:]:build(int(m))
