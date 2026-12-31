from seventeen import *
def gen():
 z=(lab17/'signals17.hpp').read_text()
 z=z.replace('struct Stack17{','''struct Stack17{
 int mode=0;
 int mass[W]{};''').replace('inline void advance(const int16_t*f,int err){','''inline void advance(const int16_t*f,int err){
  int v=std::abs(err);int w=(v*(1024-v)+512)>>10;
  for(int i=0;i<W;i++){
   int t=f[i]*f[i];
   if(mode==1)mass[i]+=w;
   if(mode==2)mass[i]+=(w*t+2048)>>12;
   if(mode==3)mass[i]+=(w*t+512)>>10;
   if(mode==4)mass[i]+=w;
   if(mode==5)mass[i]+=(t+8)>>4;
  }''')
 z=z.replace('int z=h[a][i];h[a][i]=std::clamp(z-((z+(1<<(r-1)))>>r)+sum[i],-32768,32767);','''int z=h[a][i];
     int gain=mode==1?512+2*mass[i]:mode==2||mode==3?256+mass[i]:mode==4?64+mass[i]:mode==5?512+mass[i]:2048;
     int rho=a?(gain+32)>>6:gain;
     h[a][i]=std::clamp(z-((z*rho+16384)>>15)+sum[i],-32768,32767);''')
 z=z.replace('std::fill_n(sum,W,0);','std::fill_n(sum,W,0);std::fill_n(mass,W,0);')
 put(lab17/'clock17.hpp',z)
 s=(lab17/'mom17.cpp').read_text().replace('signals17.hpp','clock17.hpp')
 s=s[:s.index('int main(int argc')]
 s=s.replace('void fit(string part)','void fit(string part,int mode)').replace('first=frame;','for(auto&item:history)item.mode=mode;first=frame;')
 s=s.replace('string key=part+to_string(F)+(Adjust?"a":"r");','string key=part+to_string(F)+char(97+mode);')
 s=s.replace("cerr<<part<<' '<<F<<' '<<Adjust","cerr<<part<<' '<<F<<' '<<mode")
 s+='''int main(int argc,char**argv){
 setup();assert(argc>=3);string part=argv[1];assert(part=="train"||part=="select");
 for(int j=2;j<argc;j++)fit<17,true>(part,stoi(argv[j]));
}
'''
 put(lab17/'timed17.cpp',s)
 t=(lab17/'check17.cpp').read_text().replace('signals17.hpp','clock17.hpp')
 t=t[:t.index('int main(int argc')]
 t=t.replace('void run(string code)','void run(string code,int mode)').replace('frame=n;', 'for(auto&item:hist)item.mode=mode;frame=n;')
 t+='''int main(int argc,char**argv){
 setup();for(int i=1;i<argc;i++){string code=argv[i];int k=code[2]-97;assert(k>=0&&k<=5);run<17,true>(code,k);}
}
'''
 put(lab17/'screen17.cpp',t)
if __name__=='__main__':gen()
