from four import *
prior=root/'path3/lab'
def build():
 prev=root/'path2'
 # Keep 567 and the exact R38 bitstream in the independent packet writer as controls.
 v=(prior/'replay3.cpp').read_text().replace('#include "runtime.hpp"','#include "shared.hpp"')
 a=v.index(' Online<false>');b=v.index('};\nint main',a)
 v=v[:a]+''' Online<false> anchor;
 a4x::Walker<false> wide;
 a4x::Walker<true> light;
 Machine(const string&folder){anchor.load(folder);wide.load(folder);light.load(folder);}
 void reset(){wide.reset();light.reset();anchor.reset();}
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;
  if(method==0xd683)return anchor.query(e,z);
  if(method==0xd684)return wide.query(e,z);
  assert(method==0xd644);return light.query(e,z);
 }
 void update(int method,int y){
  if(method==0xd683)anchor.commit(y);
  else if(method==0xd684)wide.commit(y);
  else if(method==0xd644)light.commit(y);
 }
'''+v[b:]
 v=v.replace('0xd638,0xd683,0xd643','0xd683,0xd684,0xd644')
 put(srcdir/'replay4.cpp',v)
 s=(prior/'decoder3.cpp').read_text().replace('runtime.hpp','shared.hpp').replace('Online<','a4x::Walker<')
 s=s.replace('0xd683','0xd684').replace('0xd643','0xd644').replace('D6-03B','D6-04')
 put(srcdir/'decoder4.cpp',s)
 s=(prior/'build3.py').read_text().replace('from proj','from four')
 s=s[:s.index(' s=(prev/')]+''' v=(prev/'work/StageVLC.cpp').read_text()
 for a,b in [('D6-02','D6-04'),('0xD638','0xD684'),('0xD634','0xD644'),('"Flux8"','"P128"'),('"Mix4"','"L128"')]:
  assert a in v;v=v.replace(a,b)
 put(wk/'Stage4VLC.cpp',v)
'''+s[s.index('def build(host)'):]
 s=s.replace('pair.json','scheme.json').replace("'-I'+str(prev/'lab')","'-I'+str(root/'path3/lab'),'-I'+str(prev/'lab')").replace("stamp(wk/('Profile'","stamp(root/'path3/work'/('Profile'").replace('decoder3.cpp','decoder4.cpp').replace('Stage3VLC','Stage4VLC').replace('Read03','Read04')
 put(srcdir/'build4.py',s)
if __name__=='__main__':build();compile4('replay4')

