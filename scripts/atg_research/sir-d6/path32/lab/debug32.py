import native32
from native32 import *
def debug():
 code=inspect.getsource(build)
 code=code.replace(" w=work32"," w=work32")
 code=code.replace('base,cells,extra=prepare(h,name,scheme,code);',"""base=work32/'debug';base.mkdir(exist_ok=True)
 old=work32/name
 (base/'Ctx32.o').write_bytes((old/'Ctx32.o').read_bytes())
 (base/'RouteVLC.o').write_bytes((old/'RouteVLC.o').read_bytes())
 put(base/'Ratio28.h',(old/'Ratio28.h').read_text())
 data=(old/'RouteBin.cpp').read_text()
 put(base/'RouteBin.cpp',data.replace('  online32::state.commit(row,bin);','  {auto&o=online32::state;std::fprintf(stderr,"%u %u %d %d %u %u %d %d\\\\n",ctxId,raw,left,right,row,bin,o.total,o.num); } online32::state.commit(row,bin);'))
 cells=extra=0
 """)
 code=code.replace("  obj=base/(key+'.o');subprocess.run","  obj=base/(key+'.o')\n  if key!='RouteBin':objs.append(obj);continue\n  subprocess.run")
 ctx=vars(native32).copy();exec(code,ctx)
 ctx['build'](p/'e10-q2/HHI',*options[0])
def ref():
 a=(lab32/'write32.cpp').read_text().replace('  int q=step(s,c,opt.model,e,key);','''  int q=step(s,c,opt.model,e,key);
  if(opt.id=="S22")fprintf(stderr,"%d %d %d %d %d %d %d %d\\n",e.c,e.u,clamp(s,-192,192),clamp(c,-192,192),q,e.y,a.n,n);''')
 put(lab32/'ref32.cpp',a);build32('ref32',['-w'])
if __name__=='__main__':debug();ref()
