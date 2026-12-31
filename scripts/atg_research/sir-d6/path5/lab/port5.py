from five import *
old=root/'path4/lab'
def generate():
 t=(old/'build4.py').read_text().replace('from four','from five').replace("scheme.json","frozen.json").replace('Read04','Read05').replace('Stage4VLC','Stage5VLC').replace('D6-04','D6-05').replace('D684','D685').replace('D644','D645').replace('P128','C8').replace('L128','C4')
 t=t.replace("'-I'+str(root/'path3/lab')","'-I'+str(root/'path4/lab'),'-I'+str(root/'path3/lab')").replace("stamp(root/'path3/work'/('Profile'+k+'.param'))","stamp(wk/('H2_'+k+'.dat'))")
 t=t.replace("srcdir/'decoder4.cpp'","srcdir/'decoder5.cpp'").replace("for f in [prev/'work/TagReader.cpp'","for f in [wk/'TagNode.cpp'")
 t=t.replace("def build(host):",''' tag=(prev/'work/TagReader.cpp').read_text()
 needle='e10::enterNode(m_binDecoder.path, cs, partitioner, canSpl, cuRestrictedLeft[ch], cuRestrictedAbove[ch]);'
 assert tag.count(needle)==1
 tag=tag.replace(needle,needle+'\\\\n    node5::Position z;node5::read(z,0,m_binDecoder.path,partitioner);stage2::supply(z);')
 tag=tag.replace('origin6::fence|=1;', 'stage2::supply(node5::Position{});origin6::fence|=1;')
 put(wk/'TagNode.cpp','#include "site5.hpp"\\\\nnamespace stage2 {void supply(const node5::Position&); }\\\\n'+tag)
def build(host):'''.replace('\\\\n','\\n'))
 put(srcdir/'build5.py',t)
 s=(old/'decoder4.cpp').read_text().replace('shared.hpp','intgate.hpp').replace('a4x::Walker<true>','node5::Node<true,2>').replace('a4x::Walker<false>','node5::Node<false,2>')
 s=s.replace('d684','d685').replace('d644','d645').replace('D6-04','D6-05').replace('path3/work','path5/work')
 for v in ('m4','m8'):s=s.replace(v+'->load(',v+'->strength=3;'+v+'->load(')
 s=s.replace("void reset(){","void supply(const node5::Position&q){if(light)m4->begin(q);else m8->begin(q);}\nvoid reset(){")
 put(srcdir/'decoder5.cpp',s)
 s=(old/'replay4.cpp').read_text().replace('shared.hpp','intgate.hpp')
 s=s.replace('0xd684','0xd685').replace('0xd644','0xd645').replace('0xd683','0xd684')
 a=s.index(' Online<');b=s.index(' int next(',a)
 s=s[:a]+''' a4x::Walker<false> anchor;
 node5::Node<false,2> wide;
 node5::Node<true,2> light;
 vector<node5::Position> pos;
 int now=0;
 Machine(const string&path,const string&node):pos(node5::readnode(node)){
  anchor.load(path+"/path3/work");wide.strength=3;light.strength=3;
  wide.load(path+"/path5/work");light.load(path+"/path5/work");
 }
 void reset(unsigned begin){
  wide.reset();light.reset();anchor.reset();
  now=lower_bound(pos.begin(),pos.end(),begin,[](auto&a,unsigned b){return a.at<b;})-pos.begin();
  assert(now<int(pos.size())&&pos[now].at==begin);
 }
 void enter(unsigned index,int code){
  if(now<int(pos.size())&&pos[now].at==index){
   if(code==0xd685)wide.begin(pos[now]);
   if(code==0xd645)light.begin(pos[now]);
   now++;
  }
 }
'''+s[b:]
 s=s.replace('argc==4','argc==5').replace('m(argv[2]);','m(argv[2],argv[4]);').replace('m.reset();','m.reset(i);')
 s=s.replace('    int r=m.next(','    m.enter(t,id);int r=m.next(')
 put(srcdir/'replay5.cpp',s)
if __name__=='__main__':generate();compile5('replay5')

