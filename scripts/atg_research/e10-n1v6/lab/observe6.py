from scope6 import *
import numpy as np
def buildobs():
 ref=er/'G3';c=[]
 f=lab/'capture6.h'
 put(f,'''#include <cstdio>
namespace e10 {
static void v5Record(const State &s,unsigned c,unsigned raw,unsigned y,const BinProbModel_Std&){
 if(c>=25)return;
 static FILE *fp=std::fopen("area.dat","wb");
 const uint16_t *t=s.texture9;
 uint16_t v[]={uint16_t(c),uint16_t(raw),uint16_t(y),uint16_t(s.a.lw+s.a.lh-1),t[89],t[90],t[91],t[92],t[93]};
 if(!fp||std::fwrite(v,sizeof v,1,fp)!=1)std::abort();
}
}
''')
 for nm,lib in [('BinDecoder','DecoderLib'),('ContextModelling','CommonLib')]:
  o=bin0/(nm+'.o')
  if lib=='DecoderLib':s=replace((v5/'lab/BinDecoder.cpp').read_text(),'#include "capture.h"','#include "capture6.h"')
  else:
   p0=ref/'source/Lib/CommonLib/ContextModelling.cpp';s=p0.read_text()
   assert sha(p0)==sha(oldcm/'ContextModelling.cpp')
   s=replace(s,'t[105]=peak+now;','t[105]=peak+now;\n  for(int i=0;i<4;++i)t[89+i]=ax[i];\n  t[93]=t[74];')
  f0=lab/(nm+'.cpp');put(f0,s)
  subprocess.run(['g++',*flags(lib,ref),'-I'+str(ref/'source/Lib'/lib),'-c',f0,'-o',o],check=True);c.append(o)
 bind('DecoderApp',c+[v5/'bin/CABACReader.o'],bin0/'Area',ref)
 log('area observer',sha(bin0/'Area'))
def site():
 hold=read('hold_catalog');w=Path.home()/'.codex/worktrees'
 for h in hold:
  k=h['case'];seq=h['seq']
  if h['cfg']=='RA':
   s=w/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
   s=s/rd(s/'ok.json')['attempt'];f=s/'stream.bin'
  else:
   s=w/('atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data'if seq=='BasketballDrill'else'atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data')/k
   f=s/'input.bin'
  log0=s/'encode.log'
  assert sha(f)==h['source']and sha(log0)==h['log']
  cases[k]=dict(seq=seq,config=h['cfg'],frames=int(h['frames']),start=int(h['start']),file=str(f),log=str(log0),sha256=h['source'],md5=re.findall(r'\[MD5:([\w,]+)\]',log0.read_text()))
 return [t['case']for t in hold]
def by(k,pin):
 a=traces/k;d=origin(k);f=a/'area.dat';stamp=a/'ok.json';exe=bin0/'Area'
 if stamp.exists():
  t=rd(stamp);assert t['sha']==sha(f)and t['exe']==sha(exe)and t['source']==d['sha256'];return t
 assert sha(d['file'])==d['sha256']
 v=run([exe,'-b',d['file'],'--SEIDecodedPictureHash=1'],a,'read',pin)
 assert re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',(a/'read.log').read_text())==d['md5']
 x=np.memmap(trace(k),mode='r',dtype='<u2').reshape(-1,D)
 y=np.memmap(f,mode='r',dtype='<u2').reshape(-1,9)
 assert len(y)==len(x)and np.array_equal(x[:,[1,2,0]],y[:,:3]),k
 m={int(t['field']):int(t['col'])+1 for t in fields}
 assert np.array_equal(y[:,3],x[:,m[40]]+x[:,m[41]]-1)
 assert np.max(y[:,4:])<=15 and np.array_equal(y[:,8],x[:,m[250]])
 assert np.array_equal(y[:,4:].sum(axis=1),x[:,m[255]])
 assert np.array_equal(np.count_nonzero(y[:,4:],axis=1),x[:,m[264]])
 pop=np.bincount(y[:,4:].ravel(),minlength=16)
 q=dict(case=k,role=role(k)if k in ids+ev else'hold',cfg=d['config'],frames=d['frames'],rows=len(x),exe=sha(exe),source=d['sha256'],sha=sha(f),archive=sha(trace(k)),peak=v['kib'],**{f'b{i}':int(n)for i,n in enumerate(pop)})
 put(stamp,q);return q
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 if not(bin0/'Area').exists():buildobs()
 a=ids+ev+site()
 def lane(j):
  ar=[]
  for no,k in enumerate(a[j::3]):
   ar.append(by(k,7+j))
   if no%10==0:log(j,no,k)
  return ar
 with cf.ThreadPoolExecutor(3)as ex:r=sum(ex.map(lane,range(3)),[])
 r.sort(key=lambda q:a.index(q['case']));write(tables/'areas.csv',r)
 log('verified',len(r))

