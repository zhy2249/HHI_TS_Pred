// Compare the executable, compact suffix recursion against the generic table interpreter.
// The latter retains full age arrays and recomputes the geometry and probabilities.
#define main price_tool_only
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#endif
#include "price.cpp"
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif
#undef main
#include "Atg85.h"
struct Pre:States{
 pair<uint16_t,uint16_t> getState()const{return {slow[0],slow[1]};}
 pair<uint16_t,uint16_t> getStateUsed()const{return {used[0],used[1]};}
 uint8_t getWinSizes()const{return rate;}
 uint8_t getAdaptRateWeight()const{return weight;}
};
struct Meter {
 uint64_t count=0,changed=0,terms=0,cuts=0,feedback=0,four=0,one=0,noCorrection=0,updates=0;
};
int main(int argc,char**argv){
 if(argc<5)throw runtime_error("usage: parity model-folder data-folder meters.csv scope ...");
 string model=argv[1],root=argv[2];
 Witness dummy;Features initial;initial.init(dummy,States{},true);
 readTables(model+"/factors.txt");readBinary(model+"/binary.txt");readBinary(model+"/logits.txt");laws['G']=laws['B'];
 ifstream input(model+"/final.spec");
 Rule rules[2][2][20];string tag[2],key;
 for(int m=0;m<2;m++){
   input>>tag[m];verify(tag[m]==(m?"E85-H":"E85-B"),"model identity");
   for(int g=0;g<20;g++){
     input>>key;
     rules[m][0][g].parse(key.substr(0,3),g);
     rules[m][1][g].parse(key.substr(key.size()-3),g);
   }
 }
 cout<<"scope,case,pictures,regular,bypass,hash_f,hash_b,hash_h\n";
 ofstream traffic(argv[3]);
 traffic<<"scope,case,phase,profile,group,name,regular,changed,terms,cuts,calibrated,refresh,history4,history1,bypassModel\n";
 for(int h=4;h<argc;++h){
   for(auto&m:cases(root,argv[h])){
     uint64_t reg=0,ep=0,sig[3]{};Meter meter[2][2][20]{};
     for(int i=0;i<m.frames;++i){
       Picture f(root,m.key,i);Witness w;State v[2]{};Atg83::Cell ref[2][20][4]{};
       v[0].mode=7;v[1].mode=8;
       size_t index=0;
       for(auto x:f.events){
         if(x.ctx==65535)continue;
         if(x.ctx==65534){w.p.ep(x.x,1);++ep;continue;}
         unsigned c=x.ctx,q=x.st>>6,y=x.x,g=Atg82::families[c];
         Pre st;static_cast<States&>(st)=f.sts.at(index);
         w.before(f,index++,x);
         Features z;z.init(w,st,false);
         int phase=!!w.p.a.inter;
         sig[0]=sig[0]*1099511628211ULL+(c<<10)+w.f*2+y;
         for(unsigned n=0;n<2;n++){
           auto &p=v[n];p.a=w.p.a;p.evidence=w.p.evidence;
           verify(p.history==w.p.history&&p.lastRow==w.p.lastRow,"wrong carried history");
           Atg83Direct::Pending pending;
           const auto u=Atg85::request(p,c,q,g,st,pending);
           const auto &law=rules[n][phase][g];
           unsigned orig=law.apply(w,st,z,ref[n][g]);
           if(u!=orig||u>511)throw runtime_error(m.key+" row "+to_string(reg));
           auto &s=meter[n][phase][g];
           s.count++;s.changed+=u!=q;
           if(!(c==1223 && p.a.mask==8)){
              for(auto &a:law.table){
                 bool any=false;for(int x:a.t)any|=x!=0;
                 if(any){s.terms++;s.cuts+=a.cuts.size();}
              }
              if(law.type=='I'||law.type=='C')s.noCorrection++;
              else if(law.type=='D')s.one++;
              else s.four++;
           }
           if(pending.selected){s.feedback++;s.updates+=((pending.selected->count+1)%8==0);}
           Atg85::finish(p,c,q,y,g,pending);
           if(law.adapt){
             int slot=g==0?0:g==10?1:g==13?2:g==12?3:-1;
             verify(law.adapt==1&&slot>=0&&pending.selected==&p.control.channel[slot][0],"wrong active cell");
             verify(!memcmp(pending.selected,&ref[n][g][0],sizeof(Atg83::Cell)),"feedback state mismatch");
           }else verify(!pending.selected,"unexpected cell");
           sig[1+n]=sig[1+n]*1099511628211ULL+(c<<10)+u*2+y;
         }
         w.after();++reg;
       }
       verify(index==f.view.size(),"truncated view");
     }
     cout<<argv[h]<<','<<m.key<<','<<m.frames<<','<<reg<<','<<ep<<','<<sig[0]<<','<<sig[1]<<','<<sig[2]<<endl;
     for(unsigned n=0;n<2;++n)for(int ph=0;ph<2;++ph)for(int g=0;g<20;++g){
       auto &s=meter[n][ph][g];if(!s.count)continue;
       traffic<<argv[h]<<','<<m.key<<','<<(ph?"inter":"intra")<<','<<tag[n]<<','<<g<<','<<names[g]<<','<<s.count<<','<<s.changed<<','<<s.terms<<','<<s.cuts<<','<<s.feedback<<','<<s.updates<<','<<s.four<<','<<s.one<<','<<s.noCorrection<<'\n';
     }
   }
 }
}
