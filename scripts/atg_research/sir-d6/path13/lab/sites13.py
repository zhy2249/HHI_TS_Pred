from port13 import *
def gen():
 z=(lab13/'match13.cpp').read_text()
 z=sub(z,('struct Summary13{', '''static string basedir;
struct Summary13{
 double early=0,init=0,groups[37]{};
 int cold=0,first=0;
 void record(int y,int u,int q,int role,bool initial,int n){
  if(role==37)return;
  double v=price[u][y]-price[q][y];
  if(initial){early+=v;first++;}
  if(n<16){init+=v;cold++;}
  groups[role]+=v;
 }'''),
 ('a.prepare(".");h.prepare(".");l.prepare(".");','a.prepare(basedir);h.prepare(basedir);l.prepare(basedir);int occ[1362]={};'),
 ('a.reset();h.reset();l.reset();','a.reset();h.reset();l.reset();std::fill_n(occ,1362,0);'),
 ('  a.commit(y);', '''  if(e.role!=37){
   int k=occ[e.c]++;
   score[0].record(y,u,u,e.role,frames==1,k);
   score[1].record(y,u,w,e.role,frames==1,k);
   score[2].record(y,u,q,e.role,frames==1,k);
  }
  a.commit(y);'''),("sizeof(h))<<'\\n';","sizeof(h))<<','<<t.early<<','<<t.init<<','<<t.cold<<','<<t.first;for(auto g:t.groups)out<<','<<g;out<<'\\n';"),
 ('assert(argc==2);string part=argv[1];auto a=files(part);','''assert(argc==3);string part=argv[1];basedir=argv[2];assert(part=="check"||part=="ctc");
 ifstream inv("work/check.txt");vector<Meta>a;Meta tmp;while(tmp.next(inv))a.push_back(tmp);assert(a.size()==(part=="check"?35:44));'''),
 ('auto nodes=node5::readnode(node5::nnfile(m.id));ostringstream path;', '''string id=to_string(m.id);id=string(3-id.size(),'0')+id;
  auto nodes=node5::readnode(basedir+"/path5/work/"+(part=="ctc"?"ctc/"+id+"/node":"nodes/"+id)+"/node.data");ostringstream path;'''),
 ('path<<(part=="check"?"path12/work/signs/":"path4/work/signs/")','path<<basedir<<(part=="check"?"/path12/work/signs/":"/path12/work/ctcsigns/")'),
 ('gain,object\\n','gain,object,early,init,cold,first,'+','.join('t'+str(i)for i in range(37))+'\\n'),('p5::save5("path13/tables/verified_"','p5::save5(basedir+"/path13/tables/sites_"'))
 put(lab13/'sites13.cpp',z)
if __name__=='__main__':gen()
