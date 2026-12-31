from five import *
priorlab=root/'path3/lab'
def generate():
 s=(priorlab/'adapt.hpp').read_text()
 s=s.replace('path3/work','path5/work').replace('#include "atom.hpp"','#include "atom.hpp"\n#include "observation.hpp"\n#include "coarse.hpp"')
 s=s.replace('constexpr int Extended=D6N+96;', '''constexpr int Start=D6N+96,Extended=Start+node5::inputs*node5::nbin;
struct NodeEvent:Atom{uint32_t where=0;};
inline vector<node5::Hint>observed(1);
struct Switch{float read,store,move;int shrink;};
constexpr Switch control[]={{0,0,0,0},{1,1,0,0},{1,0,0,0},{0,0,.125f,0},{1,1,.125f,0},{1,1,0,1}};
inline float polarity(int j){return (j&1)?-1.f:1.f;}''')
 s=s.replace(' int variant;', ''' int variant;
 Vec shift,residue;
 int site=-1;
 inline void fetch(uint32_t k){
  if(int(k)==site)return;
  site=k;shift={};
  if(variant&&k){
   auto&v=observed[k];
   for(int j=0;j<node5::inputs;j++)shift.add(x[Start+v.row(j)]);
  }
 }''')
 s=s.replace('void clear(){st={};}','void clear(){st={};site=-1;shift={};}')
 s=s.replace('query(const Atom&v,Cell&c){','query(const NodeEvent&v,Cell&c){\n  fetch(v.where);auto&p=control[variant];')
 s=s.replace('for(int i=1;i<F;i++)c.ctx.add(x[v.in(i)]);','for(int i=1;i<F;i++)if(!(p.shrink&&v.kind==0&&i>=6&&i<=8))c.ctx.add(x[v.in(i)]);')
 s=s.replace('   c.feed.z[j]=c.ctx.z[j];','   c.feed.z[j]=c.ctx.z[j]+p.store*shift.z[j];\n   c.ctx.z[j]+=p.read*shift.z[j];\n   c.dir.z[j]+=polarity(j)*p.move*shift.z[j];')
 s=s.replace('(variant==0||variant==2||variant==3)?0:c.first.z[j]','c.first.z[j]').replace('variant>=2?c.second.z[j]*c.coef:0','c.second.z[j]*c.coef').replace('(variant==2||variant==5)?c.dir.z[j]:c.feed.z[j]','c.feed.z[j]')
 s=s.replace('void back(const Atom&e','void back(const NodeEvent&e').replace('const bool bias=variant==1||variant==4||variant==5;','const bool bias=true;').replace('const bool read=variant==2||variant==5;','const bool read=false;')
 s=s.replace('   d1.z[j]=to*c.feed.z[j];','''   auto&p=control[variant];
   residue.z[j]+=p.read*back+p.store*to*(f+g)+p.move*polarity(j)*dir.z[j];
   d1.z[j]=to*c.feed.z[j];''')
 s=s.replace('if(variant==1||variant==4||variant==5)push','push').replace('if(variant>=2)push','push')
 s=s.replace('i++)push(e.in(i),key);','i++)if(!(control[variant].shrink&&e.kind==0&&i>=6&&i<=8))push(e.in(i),key);')
 s=s.replace('if(v>=baseGate)r*=1.8f;', 'if(v>=baseGate&&v<Start)r*=1.8f;else if(v>=Start)r*=.55f;').replace('if(v>=D6N)t.z','if(v>=D6N&&v<Start)t.z')
 s=s.replace('train(const Atom*obs','train(const NodeEvent*obs').replace('  for(int i=n-1;i>=0;i--)if(!obs[i].pass())back(obs[i],cells[i],adj);','''  residue={};
  for(int i=n-1;i>=0;i--){
   if(!obs[i].pass())back(obs[i],cells[i],adj);
   if(!i||obs[i-1].where!=obs[i].where){
    if(variant&&obs[i].where){auto &v=observed[obs[i].where];for(int k=0;k<node5::inputs;k++)push(Start+v.row(k),residue);}
    residue={};
   }
  }''')
 put(srcdir/'nodelearn.hpp',s)
 for kind in ['score','train']:
  u=(priorlab/('j'+kind+'.cpp')).read_text().replace('adapt.hpp','nodelearn.hpp').replace('path3/','path5/').replace('tables/J','tables/N').replace('"J"+','"N"+')
  if kind=='train':
   u=u.replace('vector<Atom>v','vector<NodeEvent>v').replace('v.clear();all.clear();','v.clear();all.clear();observed.resize(1);').replace('Extra w(m);','Extra w(m);vector<uint32_t>pos;node5::hintList(m,observed,pos);')
   u=u.replace('Atom f{};f.set(z[i],w[i]);','NodeEvent f{};f.set(z[i],w[i]);f.where=pos[i];')
  else:
   u=u.replace(' vector<string>texts',' vector<vector<uint32_t>>indices(sets.size());for(size_t i=0;i<sets.size();i++)node5::hintList(sets[i],observed,indices[i]);\\n vector<string>texts'.replace('\\n','\n')).replace('vector<Atom>v','vector<NodeEvent>v').replace('v[i].set(a[i],x[i]);','{v[i].set(a[i],x[i]);v[i].where=indices[l][i];}')
  put(srcdir/('node'+kind+'.cpp'),u)
 put(srcdir/'nodeview.py',(priorlab/'adapt_view.py').read_text().replace('from proj','from five'))
if __name__=='__main__':generate();compile5('nodetrain');compile5('nodescore')

