from twentytwo import *
from make13 import stamp
import shlex
def generate():
 code=(lab21/'model21.hpp').read_text()
 def edit(s,t):
  nonlocal code
  assert code.count(s)==1,s
  code=code.replace(s,t)
 edit('  if(!hist.ongoing){','  if(LEVEL22<3&&!hist.ongoing){')
 edit('int act=filter.read(word,e,s,tag,repeat,tick,advance);','int act=LEVEL22<2?filter.read(word,e,s,tag,repeat,tick,advance):0;')
 edit('  int inc=(t==37','  int inc=(LEVEL22>=4||t==37')
 edit('  if(!writing)return adapt.pending=project','  if(!writing)return LEVEL22>=1?r:adapt.pending=project')
 edit('if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(t,y);}', 'if(!writing){if constexpr(LEVEL22<2)filter.write(row,record,y,hist.ongoing);if constexpr(LEVEL22<1)adapt.observe(t,y);}')
 edit('  edge.push<0>(t,record,y);','  if constexpr(LEVEL22<4)edge.push<0>(t,record,y);')
 edit('  if(Mean&&e.role!=37){','  if(LEVEL22<4&&Mean&&e.role!=37){')
 put(lab22/'trace22.hpp',code)
 source=(lab21/'readout21.cpp').read_text()
 code=source
 edit('model21.hpp','trace22.hpp')
 edit('static bool started=false;',r'''static bool started=false;
static unique_ptr<uint16_t[]> guide;
static size_t cursor=0,quota=0;
static uint64_t misses=0;
static void close22(){
 if(cursor!=quota || (LEVEL22==0&&misses))std::abort();
 std::fprintf(stderr,"D6-DIAGNOSTIC-ONLY L=%d n=%zu mismatches=%llu\n",LEVEL22,cursor,(unsigned long long)misses);
}
static void fetch22(){
 if(fseek(stdin,0,SEEK_END))throw runtime_error("missing diagnostic tape");
 long n=ftell(stdin);
 if(n<2 || n%2 || n>50000000)throw runtime_error("bad diagnostic tape size");
 quota=size_t(n/2);rewind(stdin);guide.reset(new uint16_t[quota]);
 if(fread(guide.get(),2,quota,stdin)!=quota)throw runtime_error("truncated diagnostic tape");
 atexit(close22);
}
static inline int same22(int r,bool ep){
 if(cursor>=quota)throw runtime_error("unexpected extra event");
 int t=guide[cursor++];
 if((t>>10)!=int(ep)||(t&1023)>512)throw runtime_error("event mismatch");
 misses+=(t&1023)!=r;
 return t&1023;
}''')
 edit(' current=id;started=true;',' fetch22();current=id;started=true;')
 edit(' fresh=true;if(model)model->enter(q);',' fresh=true;if(LEVEL22<4&&model)model->enter(q);')
 edit(' if(fresh){model->edge.begin<0>(pending,model->map);fresh=false;}',' if(LEVEL22<4&&fresh){model->edge.begin<0>(pending,model->map);fresh=false;}')
 edit(' return model->query(curr,s);',' return same22(model->query(curr,s),curr.role==37);')
 edit(' auto&t=curr;auto&x=t.extra;', ' if constexpr(LEVEL22>=5){curr.role=role;return same22(int(r&65535u),false);}\n auto&t=curr;auto&x=t.extra;')
 edit(' curr=previous;curr.c=1362;', ' if constexpr(LEVEL22>=5){curr.role=37;model->ready=false;return same22(512,true);}\n curr=previous;curr.c=1362;')
 edit(' model->commit(y);',' if constexpr(LEVEL22<5)model->commit(y);')
 put(lab22/'metrics22.cpp',code)
 v=(root/'path2/work/StageBin.cpp').read_text()
 assert v.count('const unsigned orig=path.run(ctxId,raw,probModel);')==1
 put(work22/'TraceBin.cpp',v.replace('const unsigned orig=path.run(ctxId,raw,probModel);','const unsigned orig=raw;'))
def build(host,levels):
 host=Path(host).resolve();cfg=host/'build/vscode-r/source';dec=host/'source/Lib/DecoderLib'
 dr=cfg/'App/DecoderApp'
 args=sum([shlex.split(v.split(' = ')[1])for v in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 inc=['g++','-I'+str(lab22),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(21,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 params=['-DFORM21=2','-DCODE21=0xd699','-DBASE21='+stamp(work21/'ctrl9.data'),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DGATE18='+stamp(work18/'Gate18.bin'),'-DVALUE21="ctrl9.data"']
 for k in levels:
  assert 0<=k<=6
  obj=work22/('metrics'+str(k)+'.o')
  subprocess.run(inc+['-O3','-std=c++17','-march=native','-DLEVEL22='+str(k),*params,'-c',lab22/'metrics22.cpp','-o',obj],check=True)
  b=work15/'obj/StageBin.o'
  if k==6:
   b=work22/'TraceBin.o'
   subprocess.run(inc+['-I'+str(dec),*args,'-c',work22/'TraceBin.cpp','-o',b],check=True)
  ctx=work21/'Split21';objs=[ctx/'Ctx.o',obj,ctx/'Stage21VLC.o',work15/'obj/TagNode.o',b]
  cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
  exe=work22/('Probe'+str(k));cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
  with exe.open('rb')as h:os.fsync(h.fileno())
  print(k,sha(exe),flush=True)
if __name__=='__main__':
 generate();build(p/'e10-q2/HHI',list(map(int,sys.argv[1:]))or list(range(7)))
