from twentythree import *
def generate():
 c=tab23('cards')
 s=(lab21/'replay21.cpp').read_text()
 top=s[:s.index('struct Machine{')]+r'''
#include "link23.hpp"
namespace replay23{
using namespace std;
struct Tape:route21::Tape{
 int8_t compact[354][64];
 void load(const string&root,const Meta&m,const Input&x,const string&path){
  route21::Tape::load(root,m,x,path);
  ifstream f(root+"/path23/work/Prior168.data",ios::binary);f.read((char*)compact,sizeof compact);assert(f&&f.peek()==EOF);
 }
 template<int Variant,typename Engine>inline int score23(Engine&p,Event e,const Side&s,int n)const{
  if(e.role!=37){
   int g=st2::family[e.c],sub=prior16::task(g,e.role),left=0,right=0;
   auto*q=(prior16::obtain[g]?data->extra:data->kept).v.data()+offset[n];
   for(int i=0;i<prior16::width[g];i++){
    if(q[i]==255)continue;
    int j=t.start[g]+i;
    int a=Variant==2?compact[j][q[i]]:model[Variant][j][q[i]];
    int v=t.rows[j].bias+t.rows[j].m[sub]*a;
    if(signs.mask[g][i]<0)right+=v;else left+=v;
   }
   p.amount=clamp(left+right,-192,192);
   p.secondary=clamp(left-right,-192,192);
   e.r=prior16::predict(e.u,p.amount);
  }
  return p.query(e,s);
 }
};
}
struct Machine{
 route21::Split baseline;
 replay23::Tape tape;int scan=0;
'''
 top+=''.join(' link23::Engine<'+','.join(r[q]for q in ('width','period','variable','pack'))+'> '+r['name']+';\n'for r in c)
 top+=s[s.index(' vector<node5::Position>'):s.index('  anchor.prepare')]
 top+=' baseline.prepare(path);\n'
 for r in c:top+=f''' {r['name']}.load18(path+"/path23/work/{r['params']}",path);
'''
 top+=s[s.index(' }\n void reset'):s.index('  combo.reset();')]
 top+='  baseline.reset();'+''.join(r['name']+'.reset();'for r in c)+'\n'
 top+=s[s.index('  now=lower_bound'):s.index('   if(code==0xd694)')]
 top+='   if(code==0xd699)baseline.begin(pos[now]);\n'
 for r in c:top+=f"   if(code=={r['code']}){r['name']}.begin(pos[now]);\n"
 top+=s[s.index('   now++;'):s.index('   if(method==0xd694)')]
 top+='   if(method==0xd699)r.feed(baseline);\n'
 for r in c:top+=f"   else if(method=={r['code']})r.feed({r['name']});\n"
 top+='  }\n  if(method==0xd699)return tape.predict(baseline,e,z,scan);\n'
 for r in c:top+=f"  if(method=={r['code']})return tape.score23<{[0,10,18].index(int(r['base']))}>({r['name']},e,z,scan);\n"
 top+='  throw runtime_error("unknown identity");\n }\n void update(int method,int y){\n  if(method==0xd699)baseline.commit(y);\n'
 for r in c:top+=f"  else if(method=={r['code']}){r['name']}.commit(y);\n"
 tail=s[s.index(' }\n};\nint main'):]
 tail=tail.replace('0xd694,0xd698,0xd699,0xd69a,0xd69b','0xd699,'+','.join(r['code']for r in c)).replace('id==0xd694||id==0xd699||id==0xd698||id==0xd69a||id==0xd69b','id!=65535&&id!=567')
 put(lab23/'replay23.cpp',top+tail)
if __name__=='__main__':generate()
