from eighteen import *
def gen():
 z=(lab18/'probe18.hpp').read_text().replace('namespace test18','namespace learn18')
 z=z.replace(' inline int project(int q',' __m256i xx0{},cx{},xh{};\n inline int project(int q')
 z=z.replace('  auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);','''  xx0=X;cx=_mm256_insert_epi16(v,clamp(score+4*k,-96,96),5);xh=h;
  if(this->join==1)X=cx;
  auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);''')
 z=z.replace(' void action(string key){',' int join=0;\n void action(string key){')
 z=z.replace('    if(s[0]==\'W\'','''    if(s[0]=='A'||s[0]=='H'){
     for(int i=0;i<384;i++)memcpy(this->net.records+i,dat.records+i,24);
     memcpy(this->net.alias,dat.alias,sizeof dat.alias);
     join=(s[0]=='A');
    }else if(s[0]=='W' ''')
 z=z.replace('   if(s=="ref")continue;','''   if(s=="ref")continue;
   if(s=="null"){for(auto&u:this->net.records)memset(u.prior,119,16);continue;}''')
 put(lab18/'joint18.hpp',z)
 put(lab18/'joint18.cpp',(lab18/'probe18.cpp').read_text().replace('probe18.hpp','joint18.hpp').replace('test18::Pair','learn18::Pair'))
if __name__=='__main__':gen()
def add():
 s=(lab18/'joint18.hpp').read_text()
 s=s.replace(' __m256i xx{},ss{};',' __m256i xx{},ss{},tangent{};').replace('xx=x;ss=p;','xx=x;ss=p;tangent=d;')
 put(lab18/'joint18.hpp',s)
if __name__=='__main__':add()
