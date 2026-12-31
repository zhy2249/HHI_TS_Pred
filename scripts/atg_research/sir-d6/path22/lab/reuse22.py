from twentytwo import *
from make13 import stamp
import shlex
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
def changes():
 s=(lab21/'model21.hpp').read_text().replace('namespace joint21{','namespace life22{\nusing namespace joint21;')
 s=replace(s,' Data21<Form> net;',r''' Data21<Form> net;
 __m256i shared{};
 uint64_t tag5=~0ULL,tag10=~0ULL;
 static inline uint64_t key5(const U *p){
  uint32_t x;std::memcpy(&x,p,4);
  return x|(uint64_t(p[4])<<32);
 }
 inline void gather(){
  auto a=key5(word.key),b=key5(word.key+6)|(uint64_t(word.kind)<<40);
  if(a!=tag5){
   tag5=a;
   auto i=net.expand(word.in(0));
   auto j=_mm256_add_epi16(net.expand(word.in(1)),net.expand(word.in(2)));
   auto k=_mm256_add_epi16(net.expand(word.in(3)),net.expand(word.in(4)));
   shared=_mm256_add_epi16(i,_mm256_add_epi16(j,k));
  }else if(b==tag10)return;
  tag10=b;
  auto v=_mm256_add_epi16(net.expand(word.in(6)),net.expand(word.in(7)));
  auto w=_mm256_add_epi16(net.expand(word.in(8)),net.expand(word.in(9)));
  same=_mm256_add_epi16(_mm256_add_epi16(shared,net.expand(word.in(10))),_mm256_add_epi16(v,w));
 }''')
 s=replace(s,'  word={};hist.reset();','  shared=_mm256_setzero_si256();tag5=tag10=~0ULL;\n  word={};hist.reset();')
 s=s[:s.index('   same=net.expand')]+'   gather();\n'+s[s.index('  }\n  hist.part='):]
 s=replace(s,'  feed=_mm256_add_epi16(b,net.expand(word.in(11)));','  if(!word.kind)b=_mm256_add_epi16(b,z);\n  feed=_mm256_add_epi16(b,net.expand(word.in(11)));')
 put(lab22/'reuse22.hpp',s)
 t=(lab21/'readout21.cpp').read_text().replace('model21.hpp','reuse22.hpp').replace('joint21::Engine','life22::Engine')
 put(lab22/'Reuse22.cpp',t)
 return s,t
def speed():
 s,t=changes()
 a=(lab/'atom.hpp').read_text()
 a=a[a.index(' void set('):a.index('\n};\nconstexpr int Inputs')].replace(' void set(', ' inline void bind(')
 a=a.replace('quant(x,w),quant(yv,h)','slot22(x,w),slot22(yv,h)')
 a=a.replace('  for(auto i:key)assert(i<64);','')
 a=a.replace('key[11]=pack(t[7],t[12]);','key[11]=pack(e.role==31?t[7]:7,t[12]);')
 s=replace(s,' Atom word{};',r''' struct Field:Atom{
  static inline int slot22(unsigned x,unsigned den){
   if(!den||(den&(den-1)))return quant(x,den);
   return int(min((8*x+den/2)>>__builtin_ctz(den),7u));
  }
'''+a+'\n } word{};')
 s=replace(s,'word.set(e,s);','word.bind(e,s);')
 s=replace(s,'    if(role!=31)word.key[11]=pack(reg,s.val[12]);','')
 s=replace(s,'  int q=Base::query8(e,s,inc,t,filter);','  int q=Base::query8(e,s,inc,t,filter);')
 s=replace(s,'  auto v=net.move(96+word.group);','  auto v=net.move(96+word.group);')
 s=replace(s,'  auto a=_mm_setr_epi16(32,original*2,Base::correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,0,inc*8,clamp(8*(q-row),-96,96));','  const int score=(Base::role==37?0:Base::amount)+4*k;\n  auto a=_mm_setr_epi16(32,original*2,Base::correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,score,inc*8,8*(q-row));')
 s=replace(s,'  int score=Base::role==37?0:Base::amount;\n  auto sig=_mm256_insert_epi16(v,clamp(score+4*k,-96,96),5);','  auto sig=v;')
 s=replace(s,'namespace life22{','namespace fuse22{')
 put(lab22/'fuse22.hpp',s)
 t=t.replace('reuse22.hpp','fuse22.hpp').replace('life22::','fuse22::')
 t=t.replace('curr{},previous{}','curr{}').replace('curr={};previous={};','curr={};').replace('curr=previous;curr.c','curr.c').replace('previous=curr;last=task','last=task')
 u=t.index(' int n=a[4]+a[5]');v=t.index(' x.quality=')
 w=t.index(' x.sp=');end=t.index(' Side data{};')
 z=t.index(' }\n return next(data);')
 t=t[:u]+t[v:w]+t[end:z]+' }else{\n'+t[u:v]+t[w:end]+t[z:]
 t=t.replace(' curr.run=min(255,run);curr.earlier=task;curr.already=min(255,count);curr.prefix=pre&255;',' curr.earlier=task;')
 t=t.replace(' curr.c=1362;',' curr.run=min(255,run);curr.already=min(255,count);curr.prefix=pre&255;\n curr.c=1362;')
 put(lab22/'Fuse22.cpp',t)
 return s,t
def build(names,host=p/'e10-q2/HHI'):
 cfg=Path(host).resolve()/'build/vscode-r/source';dr=cfg/'App/DecoderApp'
 inc=['g++','-I'+str(lab22),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(21,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 params=['-DFORM21=2','-DCODE21=0xd699','-DBASE21='+stamp(work21/'ctrl9.data'),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DGATE18='+stamp(work18/'Gate18.bin'),'-DVALUE21="ctrl9.data"']
 for name in names:
  obj=work22/(name+'.o');src=lab22/(name+'.cpp')
  subprocess.run(inc+['-O3','-std=c++17','-march=native',*params,'-c',src,'-o',obj],check=True)
  ctx=work21/'Split21';objs=[ctx/'Ctx.o',obj,ctx/'Stage21VLC.o',work15/'obj/TagNode.o',work15/'obj/StageBin.o']
  cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
  exe=work22/name;cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
  with exe.open('rb')as h:os.fsync(h.fileno())
  print(name,sha(exe),flush=True)
if __name__=='__main__':
 speed();build(['Reuse22','Fuse22'])
