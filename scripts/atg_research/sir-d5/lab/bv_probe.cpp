// Fixed A4. Suppress a read at the last operation only. Keep the full causal write intact for all four paths.
#define main original_eval
#include "bv_score.cpp"
#undef main
struct Experiment{int64_t n=0;double base=0,loss[4]{},old=0;};
int main(){
 setup5();ifstream f("meta/bv_dev.list"),choice("meta/bv_choice.txt");int epoch,reg,ep;
 choice>>epoch>>reg>>ep;assert(choice&&epoch==4&&reg==3&&ep==3);
 string path;int id,frames;vector<pair<int,string>> files;while(f>>id>>path>>frames)files.emplace_back(id,path);
 assert(files.size()==35);vector<array<Experiment,2>> results(files.size());
 #pragma omp parallel num_threads(3)
 {
  Engine a(false);a.load("BV_A4");
  #pragma omp for schedule(dynamic,1)
  for(int k=0;k<int(files.size());k++){
   string name=files[k].second;
   {
    Buffer b(name);a.data=&b;
    for(auto[pos,n]:b.spans){
     a.clear();Cell c;
     for(int j=pos;j<pos+n;j++){
      auto&e=b.p[j];bool bp=e.role==37;auto&st=results[k][bp];
      auto drive=a.predict(e,c);auto u=a.sum(c.obs);
      st.old+=bp?1.:paid(e.y,e.r);st.base+=bp?1.:paid(e.y,e.u);st.n++;
      for(int mask=0;mask<4;mask++){
       float d=0;
       if(mask==3)d=drive;
       else for(int i=0;i<H;i++){
        float z=(mask&1?c.h[i]:0.f)+u[i]+(mask&2?c.context[i]*.45f:0.f);
        d+=c.read[i]*(z/sqrtf(1+z*z));
       }
       int r=predict_row(e,e.r,clamp(d,-2.f,2.f),amp[bp?ep:reg]);st.loss[mask]+=r==512?1.:paid(e.y,r);
      }
      a.commit(e,c);
     }
    }
   }
   freeFile(name);freeFile(name.substr(0,name.size()-5)+".extra");
  }
 }
 ofstream o("tables/bv_probe.csv");o<<setprecision(16)<<"id,ep,n,raw,old,small,h,addr,full\n";
 for(unsigned i=0;i<files.size();i++)for(int j=0;j<2;j++){
  auto&r=results[i][j];o<<files[i].first<<','<<j<<','<<r.n<<','<<r.base<<','<<r.old;
  for(auto v:r.loss)o<<','<<v;o<<'\n';
 }
}
