from twelve import *
def gen():
 s=(lab12/'match12.cpp').read_text()
 s=s.replace('template<bool Lite>', 'static string basedir;\ntemplate<bool Lite>').replace('p.prepare(".");','p.prepare(basedir);').replace('double bits=0,old=0,gain[2]{};', 'double bits=0,old=0,gain[2]{},early=0;int blocks=0,carried=0;')
 s=s.replace('cnt+=r!=512;', 'blocks+=z.v[a-1].start();early+=!e.seq?1.-price[r][y]:0;carried+=!z.v[a-1].start();cnt+=r!=512;')
 s=s.replace("<<old<<','<<bits<<","<<old<<','<<bits<<','<<early<<','<<blocks<<','<<carried<<")
 s=s.replace('assert(argc==2);string part=argv[1];auto a=files(part);','''assert(argc==3);string part=argv[1];basedir=argv[2];assert(part=="check"||part=="ctc");
 ifstream inv("work/check.txt");vector<Meta>a;Meta tmp;while(tmp.next(inv))a.push_back(tmp);assert(a.size()==(part=="check"?35:44));''')
 s=s.replace('auto nodes=node5::readnode(node5::nnfile(m.id));ostringstream path;', '''string id=to_string(m.id);id=string(3-id.size(),'0')+id;
  auto nodes=node5::readnode(basedir+"/path5/work/"+(part=="ctc"?"ctc/"+id+"/node":"nodes/"+id)+"/node.data");ostringstream path;''')
 s=s.replace('path<<(part=="check"?"path12/work/signs/":"path4/work/signs/")','path<<basedir<<(part=="check"?"/path12/work/signs/":"/path12/work/ctcsigns/")')
 s=s.replace('digest,base,cost','digest,base,cost,early,planes,carried').replace('p5::save5("path12/tables/verified_"','p5::save5(basedir+"/path12/tables/sites_"')
 put(lab12/'sites12.cpp',s)
if __name__=='__main__':gen()

