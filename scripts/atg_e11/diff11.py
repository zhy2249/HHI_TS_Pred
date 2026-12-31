from common11 import *
import shlex,numpy as np
root=R/'diff';root.mkdir(exist_ok=True)
bd=W/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text())
d,=[z for z in db if z['file'].endswith('/BinDecoder.cpp')and '/DecoderLib.dir/'in z['command']]
f=P(d['file']);s=f.read_text()
key='  if(path.mode)path.advance(ctxId,raw,row,bin);'
assert s.count(key)==1
s=s.replace(key,'''  if(path.mode){
    static FILE*f=fopen("live.u16","wb");
    const auto x=path.ledger.read(ctxId,e11::families[ctxId],path.memory.tick);
    uint16_t r[]={uint16_t(ctxId),uint16_t(raw),uint16_t(bin),uint16_t(row)};
    fwrite(r,8,1,f);fwrite(x.data(),96,1,f);
  }
'''+key)
dst=root/f.name;write(dst,s)
cmd=shlex.split(d['command']);obj=dst.with_suffix('.o')
cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(T),'-c',str(dst),'-o',str(obj)]
subprocess.run(cmd,check=True,cwd=bd)
cwd=bd/'source/App/DecoderApp'
cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
cmd[cmd.index('-o')+1]=str(root/'test');cmd.insert(cmd.index('-o'),str(obj))
subprocess.run(cmd,check=True,cwd=cwd)
k='lowdelay_RaceHorsesC_s224_f3_q37'
with (root/'error.txt').open('wb')as fp:subprocess.run([root/'test','-b',R/'Orbit/streams/all'/k/'stream.bin'],stdout=fp,stderr=fp,cwd=root)
src=r'''
#include "domain11.h"
int main(int argc,char**argv){
  auto out=fopen("expected.u16","wb");
  for(int i=0;i<3;i++){
   auto stem=string(argv[1])+"/trace/"+argv[2]+"/"+to_string(i);
   Trace tr(stem);posterior11::Source s;
   unsigned t=0;
   for(unsigned j=0;j<tr.events.size();j++){
    auto&a=tr.events[j];
    if(a.c==65534){ep(a,[&](unsigned x){s.bypass(x,1);});continue;}
    auto old=tr.at;tr.metadata(j);
    if(old!=tr.at)s.enter();
    auto g=e101::families[a.c];auto d=s.read(a.c,g,t);
    uint16_t v[]={a.c,a.r,a.truth,uint16_t(tr.at)};
    fwrite(v,8,1,out);fwrite(d.data(),96,1,out);
    s.commit(a.c,g,a.truth,a.r,t++);
   }
  }
  fclose(out);return 0;
}
'''
write(root/'trace.cpp',src)
subprocess.run(['g++','-std=c++17',root/'trace.cpp','-I'+str(T),'-I'+str(T4),'-I'+str(T3),'-I'+str(T2),'-I'+str(T1),'-I'+str(R1/'versions/E2/HHI/source/Lib/CommonLib'),'-o',root/'price'],check=True)
subprocess.run([root/'price',R4/'quad',k],cwd=root,check=True)
u,v=[np.fromfile(root/(p+'.u16'),'<u2').reshape(-1,52) for p in ['live','expected']]
n=min(len(u),len(v));print(len(u),len(v))
for cols in [slice(4,None),slice(None,3)]:
    m=np.flatnonzero(np.any(u[:n,cols]!=v[:n,cols],axis=1))
    if not len(m):print("same");continue
    j=m[0];print("different",j)
    c=np.flatnonzero(u[j]!=v[j]);print(c-4)
    for i in range(max(j-2,0),min(j+3,n)):
        print(i,"live",u[i,:4],u[i,c],"expected",v[i,:4],v[i,c])

