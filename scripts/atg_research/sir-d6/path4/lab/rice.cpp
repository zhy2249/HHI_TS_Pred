#include "escape.hpp"
int main(int argc,char**argv){
 setup();assert(argc==3);string part=argv[1];auto rec=files(part);vector<string>out(rec.size());int mode=stoi(argv[2]);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t n=0;n<rec.size();n++){
  auto&m=rec[n];Data4 d(m);rz::Path path;path.mode=mode;
  vector<rz::Input4>seq;int mismatch=0,sites=0,high=0,words=0,coeffs=0;
  for(int i=0;i<int(d.raw.n);i++){
   auto&e=d.raw[i];auto&s=d.side[i];path.enter(s);
   if(which(e)>=0){mismatch+=path.state!=s.val[7];high=max(high,int(s.val[7]));sites++;}
   if(rz::Path::rice(e,s)){
    seq.push_back(rz::sample(path,e,s,d.pr[i]));
    words+=s.val[2]==1&&!s.val[4];
   }
   int dep=path.depth;path.post(e,s);coeffs+=path.depth>dep;
  }
  if(!mismatch){ofstream f(rz::file(m),ios::binary);f.write((char*)seq.data(),sizeof(rz::Input4)*seq.size());f.close();assert(f);}
  ostringstream w;w<<m.id<<','<<seq.size()<<','<<words<<','<<mode<<','<<sites<<','<<high<<','<<mismatch<<','<<coeffs<<'\n';out[n]=w.str();
 }
 writeLines("rice"+to_string(mode)+"_"+part,"i,n,words,mode,audit,maxstate,mismatch,coeffs",out);
}
