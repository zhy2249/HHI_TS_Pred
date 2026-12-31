#include "sets.hpp"
int pow1(int v){
 if(!v)return 0;
 int m=1;while(2*m<=abs(v)&&m<512)m*=2;
 if(2*abs(v)>=3*m&&m<512)m*=2;
 return v<0?-m:m;
}
int power(int v,int n){if(!n)return v;int p=pow1(v);return n==1?p:p+pow1(v-p);}
struct Rule{
 string k;int filters,gain,ratio,quant,dynamic;bool linked;
};
vector<Rule> readrules(string name){
 vector<Rule> conf;ifstream f("meta/"+name+".list");Rule x;
 while(f>>x.k>>x.filters>>x.gain>>x.ratio>>x.quant>>x.dynamic>>x.linked)conf.push_back(x);assert(conf.size());return conf;
}
inline string id0(Rule x){
 return x.k+"_"+to_string(x.filters)+"_"+to_string(x.gain)+"_"+to_string(x.ratio)+"_"+to_string(x.quant)+"_"+to_string(x.dynamic)+"_"+to_string(x.linked);
}
int main(int argc,char**argv){
 setup();define();
 string name=argv[1];auto in=loadmap("plus");auto conf=readrules(name);
 ofstream f("tables/"+name+".csv");header(f);
 auto state=make_unique<System0>();
 for(auto&s:segments)if(s.title<4){
  vector<string>tags;vector<KMap>M;
  for(auto&x:conf){
   tags.push_back(id0(x));KMap z=in[s.title].at(x.k);
   for(auto&v:z.k)for(auto&[i,w]:v)w=power(w,x.quant);
   M.push_back(z);
  }
  Table0 acc(tags);File mem("work/"+s.id+".cache"),mix("work/"+s.id+".linked");int fr=-1;
  stream(s,[&](const Record&e,const Bus&b){
   if(e.fr!=fr){state->reset();fr=e.fr;}
   View0 vi=state->key(e,b);int v[dimensions];for(int i=0;i<dimensions;i++)v[i]=state->value(vi,i,e);
   auto*sc=(const signed char*)mem.next(16)+8;auto*pc=(const signed char*)mix.next(8);
   int q=e.b,y=e.t>>11,t=e.task;auto*row0=acc.ref0(e);
   int ix=0;
   for(auto&m:M){
    auto&x=conf[ix++];
    int dot=m.dot(v,t),n=x.filters;auto*ptr=x.linked?pc:sc;
    int d=accumulate(ptr,ptr+n,0);
    int final=sr(int((int64_t(dot)*x.ratio+128)>>8)+d*x.gain*1024,14);
    (row0++)->push(y,q,final,n+m.k[t].size());
   }
   state->update(e,vi);
  });assert(mem.end()&&mix.end());acc.write(f,s.i);
 }
}
