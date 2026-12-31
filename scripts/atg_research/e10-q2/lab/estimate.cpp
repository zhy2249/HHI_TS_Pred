#include "core3.hpp"
int main(int argc,char**argv){
 req(argc==6,"g folder manifest models output");
 int g=stoi(argv[1]);ifstream f(argv[3]),inputs(argv[4]);
 vector<Bank>m;vector<string>names;
 for(string k;inputs>>k;){m.emplace_back();m.back().read("models/"+k);names.push_back(k);}
 ofstream out(argv[5]);out<<setprecision(15)<<"case,f,part,dev,cfg,n,kept,variant,bits,reads,peak\n";
 double fee[1024];for(int i=0;i<1024;i++)fee[i]=-log2(double(i&512?2*(i&511)+1:1023-2*(i&511))/1024);
 for(string k;f>>k;){
  unsigned dev,ra,a,b;f>>dev>>ra;ifstream x(string(argv[2])+"/"+k+"/g"+to_string(g)+".dat",ios::binary);req(bool(x),"training wire");
  for(int h=0;h<4;h++){
   f>>a>>b;if(!b)continue;
   int len=W[g]+8;vector<uint8_t>data(b*len);req(bool(x.read((char*)data.data(),data.size())),"wire");
   for(int j=-2;j<int(m.size());j++){
    double score=0;int loads=0,peak=0;
    for(int i=0;i<int(b);i++){
     auto v=data.data()+i*len;int cnt=0;
     if(v[6]!=h)abort();
     int row=j<0?fetch(v+(j==-2?2:4)):m[j].run(v,cnt);
     if(row<0||row>511)abort();
     score+=fee[(fetch(v)>>11)*512+row];loads+=cnt;peak=max(peak,cnt);
    }
    out<<k<<','<<g<<','<<h<<','<<dev<<','<<(ra?"RA":"LB")<<','<<a<<','<<b<<','<<(j==-2?"Base":j==-1?"Ref":names[j])<<','<<score*a/b<<','<<loads<<','<<peak<<"\n";
   }
  }
  req(x.peek()==EOF,"wire tail");
 }
}
