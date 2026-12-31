#include<bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 if(argc!=8)return 1;
 int offset=8+atoi(argv[4]),w=offset+2*atoi(argv[5]);
 ifstream trees(argv[6]),files(argv[7]);
 vector<array<int,12>>t;
 for(array<int,12>r;trees>>r[0];){for(int i=1;i<12;i++)if(!(trees>>r[i]))return 2;t.push_back(r);}
 if(t.empty()||offset+t.size()>168)return 3;
 int width=offset+int(t.size());
 for(string k;files>>k;){
  string rel="/"+k+"/g"+argv[3]+".dat";
  ifstream f(argv[1]+rel,ios::binary|ios::ate);
  if(!f||f.tellg()%w!=0)return 4;
  size_t n=f.tellg()/w;f.seekg(0);
  vector<uint8_t>x(n*w),y(n*width);
  if(!f.read((char*)x.data(),x.size()))return 5;
  for(size_t i=0;i<n;i++){
   auto*a=x.data()+i*w,*b=y.data()+i*width;
   memcpy(b,a,offset);
   for(size_t j=0;j<t.size();j++){
    const auto&r=t[j];int z=0;
    for(int h=0;h<6;h++){auto p=a+offset+r[2*h]*2;z|=(int(p[0])+256*int(p[1])<=r[2*h+1])<<h;}
    b[offset+j]=z;
   }
  }
  ofstream dst(argv[2]+rel,ios::binary);
  if(!dst.write((char*)y.data(),y.size()))return 6;
  cout<<k<<" "<<n<<'\n';
 }
}
