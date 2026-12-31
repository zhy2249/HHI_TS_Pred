from pathlib import Path
import re,hashlib,os,json,sys,time,shlex,csv,struct,subprocess,shutil,statistics as stats,itertools,zipfile,concurrent.futures as cf,collections as cc,resource
root=Path(__file__).resolve().parents[1]
lab=root/'lab'; proj=root/'HHI'; stock=root.parent/'e10-st1/HHI'; tables=root/'tables'; meta=root/'metadata'
meta.mkdir(exist_ok=True)
p=root.parent
m=p/'e10-mixed/HHI_TS_pred'
old=m/'runs/e10_mixed';d=m/'docs/experiments';boundary=d/'atg_e10_mixed/standalone'
codes=['Current']+[''.join(s for j,s in enumerate('HSPF') if i&1<<j)for i in range(1,16)]
names=['split','partition','skip','merge','merge_idx','advanced_merge','pred_mode','motion_info','root_cbf','cbf','last','sig_group','sig_coeff','level','lfnst','tools','sign','ts','filter','other']
def sha(f):
 h=hashlib.sha256()
 with Path(f).open('rb')as fp:
  for b in iter(lambda:fp.read(2<<20),b''):h.update(b)
 return h.hexdigest()
def rd(p):return json.loads(Path(p).read_text())
def put(f,a):
 p=Path(f);p.parent.mkdir(exist_ok=True,parents=True);t=p.with_name(p.name+'.tmp')
 t.write_text(a if isinstance(a,str)else json.dumps(a,ensure_ascii=False,indent=1)+'\n');t.replace(p)
def rows(p):return list(csv.DictReader(Path(p).open(encoding='utf-8-sig')))
def write(p,arr):
 if not arr:return
 t=Path(p).with_suffix('.tmp')
 with t.open('w')as f:
  w=csv.DictWriter(f,list(arr[0]),lineterminator='\n');w.writeheader();w.writerows(arr)
 t.replace(p)
def log(*a):print(time.strftime('%F %T'),*a,flush=True)
def build_obj(base,f,lib,op,add=[]):
 c=base/'build/source/Lib'/lib/'CMakeFiles'/(lib+'.dir')/'flags.make'
 args=sum([shlex.split(t.split(' = ')[1])for t in c.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
 subprocess.run(['g++','-I'+str(f.parent),'-I'+str(base/'source/Lib'/lib),*args,*add,'-c',str(f),'-o',str(op)],check=True)
def link(base,app,objects,dest):
 w=base/'build/source/App'/app;args=shlex.split((w/('CMakeFiles/'+app+'.dir/link.txt')).read_text())
 args[args.index('-o')+1]=str(dest)
 args[args.index('-o'):args.index('-o')]=[str(x)for x in objects]
 subprocess.run(args,cwd=w,check=True)
def replace(s,x,y):
 assert s.count(x)==1,(x,s.count(x))
 return s.replace(x,y)
def run(cmd,path,stem='exec',cpu=None,env=None):
 path.mkdir(exist_ok=True,parents=True)
 cmd=list(map(str,cmd));cmd=(['taskset','-c',str(cpu)]+cmd)if cpu is not None else cmd
 put(path/(stem+'.cmd'),cmd)
 with (path/(stem+'.log')).open('wb')as f,(path/(stem+'.err')).open('wb')as e:
  t=time.time();pr=subprocess.Popen(cmd,cwd=path,stdout=f,stderr=e,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1',**(env or {})})
  _,code,r=os.wait4(pr.pid,0);pr.returncode=os.waitstatus_to_exitcode(code)
  res=dict(status=pr.returncode,cpu=r.ru_utime+r.ru_stime,wall=time.time()-t,kib=r.ru_maxrss)
 put(path/(stem+'.time'),res)
 if pr.returncode:raise RuntimeError((cmd,path,res,(path/(stem+'.err')).read_text(errors='replace')[-530:]))
 return res

# Drop sequential input cache in this experiment only.
def cold(f):
 if Path(f).is_file():
  with open(f,'rb')as fh:os.posix_fadvise(fh.fileno(),0,0,os.POSIX_FADV_DONTNEED)
