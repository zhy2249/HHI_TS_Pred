from base import *
def extend():
 s=(lab/'rich.hpp').read_text()
 s=s.replace('N=13800','N=28648')
 s=s.replace('struct Cell{','''constexpr int widths[21]={30,26,30,26,22,22,10,0,0,22,18,0,0,8,18,0,0,0,0,0,0};
constexpr int jumps[21]={0,30,56,86,112,134,156,0,0,166,188,0,0,206,214,0,0,0,0,0,0};
inline int typ(const Token2&v){return v.role==37?20:st2::family[v.c];}
struct Cell{
 int extra[30],used=0;Vec context;''')
 s=s.replace(' File file;',' File file;File addr;vector<uint32_t>off;')
 s=s.replace('explicit Buffer(string path):file(path){','explicit Buffer(string path):file(path),addr(path.substr(0,path.size()-5)+".extra"){')
 s=s.replace('   for(int i=0;i<n;i++){','''   uint32_t offset=0;off.reserve(n);
   for(int i=0;i<n;i++){
    off.push_back(offset);offset+=widths[typ(p[i])];''',1)
 s=s.replace('    spans.back().second++;\n   }','    spans.back().second++;\n   }\n   assert(offset==addr.size);')
 s=s.replace(' vector<Parameter>x;',' const Buffer*data=nullptr;vector<Parameter>x;')
 s=s.replace('   for(int j=0;j<H;j++)x[i].value[j]=n(rg)*scale;','   for(int j=0;j<H;j++)x[i].value[j]=i>=13800?0.f:n(rg)*scale;')
 s=s.replace('  auto code=sum(k);','''  const U*ad=data->addr.start+data->off[&v-data->p];
  int group=typ(v);cell.used=0;cell.context=Vec{};
  for(int b0=0;b0<widths[group];b0++)if(ad[b0]!=255){
   assert(ad[b0]<64);
   int key=13800+64*(jumps[group]+b0)+ad[b0];
   cell.extra[cell.used++]=key;cell.context.add(x[key].value);
  }
  auto code=sum(k);''')
 s=s.replace('float v0=h[i]+code[i];','float v0=h[i]+code[i]+cell.context[i]*.45f;')
 s=s.replace('float z=h[i];auto &R=', 'in[i]+=.45f*cell.context[i];float z=h[i];auto &R=')
 s=s.replace('  accum(c.obs,obs);','''  Vec shifted;
  for(int i=0;i<H;i++)shifted[i]=.45f*(unit[i]+obs[i]);
  for(int j=0;j<c.used;j++){int v=c.extra[j];auto&r=x[v];r.g.add(shifted);if(r.stamp!=stamp){r.stamp=stamp;touched.push_back(v);}}
  accum(c.obs,obs);''')
 s=s.replace('for(int j:touched)x[j].change(scale*','for(int j:touched)x[j].change(scale*(j>=13800?.45f:1.f)*')
 write(lab/'context.hpp',s)
 for src,dst in [('cal.hpp','collective.hpp'),('fit.cpp','extend.cpp'),('observe.cpp','read.cpp')]:
  v=(lab/src).read_text().replace('"cal.hpp"','"collective.hpp"').replace('"rich.hpp"','"context.hpp"')
  v=v.replace('   engine.train(', '   engine.data=buf[s.i].get();engine.train(').replace('  for(auto[i,n]:b.spans){','  m.data=&b;for(auto[i,n]:b.spans){')
  write(lab/dst,v)
if __name__=='__main__':extend()
