#define NOEXTRACT
#include "extract.cpp"
int main(int argc,char**argv) {
 if(argc<5)return 2;
 ifstream f("live.dat",ios::binary);unsigned step=0,diff=0;
 string key=argv[3];
 for(int j=0;j<atoi(argv[4]);++j){
 frame(string(argv[1])+"/"+key,string(argv[2])+"/spectrum/trace/"+key,j,[&](const Point&a,const Region&b,const Shelf&sp,const Past&p,int g){
   if(g<0)return;
   int h[2];Feature v;if(!f.read((char*)h,8)||!f.read((char*)v.data(),sizeof(v))){cout<<"ended "<<step<<" diff "<<diff<<endl;exit(0);}
   if(h[0]!=a.c||h[1]!=a.r){cout<<"mismatch "<<step<<" live "<<h[0]<<" "<<h[1]<<" vs "<<a.c<<" "<<a.r<<endl;exit(2);}
   auto z=describe(a,b,sp,p,g);
   if(z!=v&&++diff<12){
     cerr<<"row "<<step<<" frame "<<j<<" c "<<a.c<<" live:archive ";
     for(int i=0;i<NF;i++)if(z[i]!=v[i])cerr<<i<<"="<<v[i]<<":"<<z[i]<<" ";
     cerr<<endl;
   }
   ++step;
 });
 }
 cout<<"compared "<<step<<" diff "<<diff<<endl;
}
