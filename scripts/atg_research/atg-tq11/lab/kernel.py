"""Isolated offline feature-row arithmetic on materialised numbers, no entropy, HHI, bitstream, or pictures."""
import os,time,ctypes as ct,statistics,subprocess
import verify_model as audit
from policy import *
cp=ct.c_void_p;L=ct.c_int
def source_code():
 lines=['#include <cstdint>','#include <algorithm>','using namespace std;']
 meta=[]
 for b,n in zip(TYPES,models['R6']):
  d=js(data/f'pnarrow{b}.json')[:n];fields=sorted(set(k for a in d for k,t in a['tests']))
  meta.append(fields)
  lines+=['static constexpr int8_t W'+b+'[][128]={']
  for a in d:lines.append('{'+','.join(str(v)for v in a['d'])+'},')
  lines+=['};']
  for m,N in [('R6',n),('R4',models['R4'][TYPES.index(b)]),('R2',models['R2'][TYPES.index(b)])]:
   lines+=['extern "C" void '+m+b+'(int n,const uint8_t*x,const uint16_t*r,uint16_t*out){',f'for(int i=0;i<n;i++,x+={len(fields)}){{','int sum=0;']
   for j,a in enumerate(d[:N]):
    z='|'.join(f'((x[{fields.index(k)}]>{t})<<{6-l})'for l,(k,t)in enumerate(a['tests']))
    lines+=[f'sum+=W{b}[{j}][{z}];']
   lines+=['int u=2*r[i]+1;int scale=(181*u*(1024-u)+4096)>>13;sum=clamp(sum,-32,32);out[i]=clamp(r[i]+((sum*scale+1024)>>11),0,511);','}}']
 path=cache/'numeric.cpp';path.write_text('\n'.join(lines)+'\n')
 subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared','-Wall','-Wextra','-Werror',str(path),'-o',str(cache/'numeric.so')],check=True)
 return meta
def one(i,core):
 parts=[];saved=audit.fixed
 def observe(f,r,b,n):
  idx=TYPES.index(b);keys=features[idx]
  X=np.stack([np.clip(f[k],0,63)for k in keys],1).astype('u1',order='C')
  R=np.ascontiguousarray(r,'u2');out0=np.zeros(len(r),'u2')
  fn={}
  for name in ('R4','R2','R6'):
   func=getattr(lib,name+b);func.argtypes=[L,cp,cp,cp];func.restype=None
   args=(len(r),X.ctypes.data,R.ctypes.data,out0.ctypes.data)
   func(*args)
   ref=saved(f,r,b,models[name][idx])
   assert np.array_equal(out0,ref)
   fn[name]=(func,args)
  parts.append((fn,X,R,out0))
  return saved(f,r,b,n)
 audit.fixed=observe
 try:audit.audit(i,'R6')
 finally:audit.fixed=saved
 t=[]
 for rep in range(7):
  for k in (['R6','R4','R2']if rep%2 else ['R2','R4','R6']):
   start=time.process_time_ns()
   for seq,*buf in parts:
    f,args=seq[k];f(*args)
   dur=time.process_time_ns()-start
   if rep:t.append(dict(i=i,method=k,repeat=rep,core=core,events=sum(len(obj[1])for obj in parts),ns=dur))
 return t
def summarize(rows):
 d=read(data/'history.csv');z=[]
 for i in range(28):
  for name in ['R2','R4','R6']:
   x=[a for a in rows if int(a['i'])==i and a['method']==name]
   t=statistics.median([float(a['ns'])for a in x])
   ref=.5*(float(d[i]['cpu0'])+float(d[i]['cpu1']))
   z.append(dict(i=i,method=name,events=int(x[0]['events']),base=ref,median=t,ns=t/int(x[0]['events']),min=min(float(a['ns'])for a in x),max=max(float(a['ns'])for a in x),equiv=t*1e-7/ref))
 write('kernel',z)
 t=[]
 for g,ii in groups().items():
  if g=='other':continue
  for name in ['R2','R4','R6']:
   x=[q for q in z if q['i']in ii and q['method']==name]
   ns=sum(a['median']for a in x);r=sum(a['base']for a in x)
   t.append(dict(scope=g,method=name,points=len(x),per=ns/sum(a['events']for a in x),cpu=ns/1e9,ref=r,equiv=100*ns/1e9/r,peak=max(a['equiv']for a in x),worst=max(x,key=lambda a:a['equiv'])['i']))
 write('kernels',t)
if __name__=='__main__':
 features=source_code();lib=ct.CDLL(str(cache/'numeric.so'));core=4 if 4 in os.sched_getaffinity(0)else min(os.sched_getaffinity(0))
 os.sched_setaffinity(0,{core});rows=[]
 for i in range(28):
  rows+=one(i,core);print(i,flush=True)
 write('kernel_runs',rows);summarize(rows)
