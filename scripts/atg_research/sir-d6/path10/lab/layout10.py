from robust10 import *
def gen_layout():
 s=(lab10/'compare10.cpp').read_text().replace('#include "integer10.hpp"','#include "flat9.hpp"')
 i=s.index('assert(argc');j=s.index('vector<string>out',i)
 s=s[:i]+'''assert(argc>1);auto list=files("select");vector<string>names(argv+1,argv+argc);
 '''+s[j:]
 s=patch(s,'   auto t=profiles[a];','''   auto run=[&](auto&t){
   t.boot(".");t.net.read9("path10/work/"+names[a]+".dat",0);''')
 s=patch(s,'  if(b%6', '  if(b%6')
 s=patch(s,'  }\\n  if(b%6'.replace('\\n','\n'),'''   };
   if(names[a]=="V8"){edge7::Flat9<false,false> p;run(p);}else{edge7::Flat9<true,false> p;run(p);}
  }
  if(b%6''')
 i=s.index(' string file=');j=s.index(' string text=',i)
 s=s[:i]+''' string file="path10/tables/packed.csv";
'''+s[j:]
 put(lab10/'layout10.cpp',s)
if __name__=='__main__':gen_layout()

