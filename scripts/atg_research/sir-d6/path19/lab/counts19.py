from nineteen import *
def gen():
 s=(lab18/'match18.cpp').read_text().replace('driver18.hpp','driver19.hpp')
 pre=s[:s.index('template<class Arc>')]
 post=s[s.index('int main('):]
 post=post[:post.index('point<direct18')]+'''point(m,x,s,z,nodes,w);
'''+post[post.index('  txt[j]'):]
 post=post.replace('i,label,n,frames,active,paths,published,digest,cost,ep,first,object','i,n,frames,active,paths,short,continued,published,full_published,changed,hash,anchor,cost_gate,cost_wave,loss,immediate,carried,first,ep,object').replace('path18/tables/verified_','path19/tables/detailed_')
 main=r'''void point(const Meta&m,const Input&x,const Extra&s,const Prepared&z,const vector<Spot>&nodes,ostream&out){
 direct18::Wave ref;path19::Light p;p.prepare(dir);ref.prepare(dir);control19::Tape data;
 string id=to_string(m.id);id=string(3-id.size(),'0')+id;data.load(dir,m,x,dir+"/path16/work/"+dataDir+id);
 int frames=0,count=0,heads=0,hit=0,more=0,publish=0,full=0,changed=0;size_t k=0,a=0;
 double that=0,base=0;long double total=0,now=0,later=0,ep=0,first=0;
 vector<double>channel(49);uint64_t dig=0,h=0;
 for(size_t j=0;j<x.n;j++){
  auto e=x[j];auto&u=s[j];int y=e.y;e.y^=1;
  if(u.flag&32){assert(a==z.count.at(frames));frames++;p.reset();ref.reset();}
  if(k<nodes.size()&&nodes[k].at==j){p.begin(nodes[k]);ref.begin(nodes[k++]);}
  if(e.role==37&&(u.line==4160||u.line==4648)){z.v.at(a).feed(p);z.v.at(a++).feed(ref);}
  int q=data.predict(p,e,u,j),r=data.predict(ref,e,u,j);
  assert(!p.ready&&!ref.ready&&q>=0&&q<=512&&p.hist.ongoing==ref.hist.ongoing&&p.t==ref.t);
  if(!p.writing){
   count++;heads+=!p.hist.ongoing;
   full+=ref.adapt.count[ref.adapt.group(p.t)]==3;
   publish+=!p.thin&&p.adapt.count[p.adapt.group(p.t)]==3;
  }
  dig=dig*11400714819323198485ULL+q;h=h*11400714819323198485ULL+r;
  that+=price[q][y];base+=price[r][y];double price0=price[q][y]-price[r][y];total+=price0;channel.at(p.t)+=price0;ep+=e.role==37?price0:0;first+=frames==1?price0:0;
  if(p.thin){assert(!p.hist.ongoing&&e.role!=37&&q==p.word.r);hit++;now+=price0;}
  else{later+=price0;changed+=q!=r;}
  ref.commit(y);p.commit(y);more+=p.thin&&p.hist.ongoing;
 }
 assert(a==z.v.size()&&k==nodes.size()&&frames==m.frames&&a+count==x.n&&abs(total-now-later)<1e-5);
 out<<m.id<<','<<x.n<<','<<frames<<','<<count<<','<<heads<<','<<hit<<','<<more<<','<<publish<<','<<full<<','<<changed<<','<<dig<<','<<h<<','<<that<<','<<base<<','<<total<<','<<now<<','<<later<<','<<first<<','<<ep<<','<<sizeof(p);
 for(auto v:channel)out<<','<<v;out<<'\n';
}
'''
 put(lab19/'paired19.cpp',pre+main+post)
if __name__=='__main__':gen()
