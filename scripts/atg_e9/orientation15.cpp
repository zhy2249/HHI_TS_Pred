// All predictors see the declared absolute value set and only the already visited signs.
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>
#include <cstring>
#include <fstream>
#include <filesystem>
#include <limits>
using namespace std;
namespace fs=std::filesystem;
int polarity(int x){return int(x>0)-int(x<0);}
int bucket(int x){return x?32-__builtin_clz(unsigned(x)):0;}
struct Sample{
 uint8_t u[96]{};
 int n=0;
 void add(int x){if(n>=96)throw runtime_error("more fields");u[n++]=uint8_t(clamp(x,0,255));}
 void signedValue(int x){add(128+x);}
};
struct Plane{
 int w=0,h=0,prev=-1;vector<int> grid;
 void init(int W,int H){w=W;h=H;prev=-1;grid.assign(w*h,0);}
 int get(int x,int y)const{return x<0||y<0||x>=w||y>=h?0:grid[y*w+x];}
 int priority(int pos,int a,int choice)const{
   if(choice==1)return a;
   const int x=pos%w,y=pos/w;
   int score=0;
   for(int u:{-1,1})for(int v:{-1,1}){
     if(get(x+u,y)&&get(x,y+v)&&get(x+u,y+v))score+=4;
   }
   for(int j:{-1,1})for(int d=0;d<2;d++){
      int dx=d?j:0,dy=d?0:j;
      int t=get(x+dx,y+dy),s=get(x+dx*2,y+dy*2);
      if(t)score++;
      if(s)score+=3;
      if(t&&s&&get(x+dx*3,y+dy*3))score+=3;
   }
   return 64*score+min(63,a);
 }
 int extract(Sample &v,const uint32_t *s,int j,int k,int order)const{
   int n=s[10],pos=s[12+j],x=pos%w,y=pos/w,a=s[28+j];
   int best=1000,nx=0,ny=0,anchor=0,num=0,power=0;
   for(int dy=-3;dy<=3;dy++)for(int dx=-3;dx<=3;dx++){
      int t=get(x+dx,y+dy);if(!t)continue;
      num++;power+=abs(t);
      int cost=32*(dx*dx+dy*dy)-min(31,abs(t));
      if(cost<best){best=cost;nx=dx;ny=dy;anchor=t;}
   }
   if(!anchor&&prev>=0){anchor=grid[prev];nx=prev%w-x;ny=prev/w-y;}
   int basis=polarity(anchor);
   if(!basis)basis=1;
   v.add(s[2]);v.add(s[3]);v.add(s[4]);v.add(s[5]);v.add(s[6]);v.add(bucket(w));v.add(bucket(h));
   v.add(n);v.add(j);v.add(k);v.add(x);v.add(y);v.add(x+y);v.add(min(x,y));v.add(max(x,y));
   v.add((32*x)/w);v.add((32*y)/h);v.add(x&3);v.add(y&3);v.add(a);v.add(abs(anchor));v.add(num);v.add(power);
   v.signedValue(nx);v.signedValue(ny);v.add(abs(nx)+abs(ny));v.add(abs(nx)==abs(ny));v.add(a+abs(anchor));
   v.add(!anchor);v.add(int(prev>=0&&anchor==grid[prev]&&prev==x+nx+w*(y+ny))); // Same position, independent of outcome.
   if(v.n!=30)throw runtime_error("base width");
   int adjacent=0,far=0,weighted=0;
   for(auto d:array<array<int,2>,12>{{{1,0},{0,1},{1,1},{-1,1},{1,-1},{2,0},{0,2},{2,1},{1,2},{-2,2},{2,-2},{2,2}}}){
       int t=get(x+d[0],y+d[1])*basis;
       v.signedValue(t);
       adjacent+=polarity(t);
       weighted+=t;far+=abs(t);
   }
   v.signedValue(adjacent);v.signedValue(weighted);v.add(far);
   if(v.n!=45)throw runtime_error("pair width");
   int vote=0,near=0,conf=0,mass=0,count=0,consistent=0;
   for(int dx=-3;dx<=3;dx++)for(int dy=-3;dy<=3;dy++){
      if(!dx||!dy)continue;
      int b=get(x+dx,y),c=get(x,y+dy),d=get(x+dx,y+dy);
      if(!b||!c||!d)continue;
      int sign=polarity(b)*polarity(c)*polarity(d)*basis;
      int p=abs(b)*abs(c),q=abs(d)*a;
      int agreement=16*min(p,q)/max(p,q);
      ++count;vote+=sign;conf+=agreement*sign;mass+=agreement;
      consistent+=sign*(agreement>=8);
      if(abs(dx)+abs(dy)==2)near+=sign;
   }
   v.add(count);v.signedValue(vote);v.signedValue(near);v.signedValue(conf);v.add(mass);v.signedValue(consistent);
   if(v.n!=51)throw runtime_error("rectangle width");
   int pred=0,all=0,strong=0,limit=0;
   for(auto d:array<array<int,2>,8>{{{1,0},{0,1},{1,1},{1,-1},{-1,1},{-1,0},{0,-1},{-1,-1}}}){
      int dx=d[0],dy=d[1];
      int b=get(x+dx,y+dy),c=get(x+2*dx,y+2*dy),e=get(x+3*dx,y+3*dy);
      int demand=c?polarity(c)*max(0,a+abs(c)-2*abs(b)):0;
      int vote2=c&&b&&e?polarity((b+e)*b-c*c)*polarity(c):0;
      int close=c&&b&&e&&abs(b+e)<=2*abs(c)?polarity(vote2)*max(0,8-abs(abs((b+e)*b-c*c)-a*abs(c))*8/(1+a*abs(c))):0;
      v.signedValue(b*basis);v.signedValue(c*basis);v.signedValue(e*basis);
      v.signedValue(demand*basis);v.signedValue(close*basis);
      pred+=vote2;all+=int(vote2!=0);strong+=close;limit+=demand;
   }
   v.signedValue(pred*basis);v.add(all);v.signedValue(strong*basis);v.signedValue(limit*basis);
   if(v.n!=95)throw runtime_error("phase width");
   return basis;
 }
};
int main(int argc,char**argv){
  string dir=argv[1];int order=stoi(argv[2]);string key;
  while(cin>>key){
     ifstream input(dir+"/"+key+"/words.u32",ios::binary);if(!input)throw runtime_error("missing source");
     ofstream out(dir+"/"+key+"/checked.u8",ios::binary);
     ofstream orientation(dir+"/"+key+"/axis.i8",ios::binary);
     unsigned serial=0,frame=0;uint32_t s[44];Plane p;size_t rows=0;
     while(input.read((char*)s,sizeof(s))){
        if(frame!=s[0]||serial!=s[1]){p.init(s[7],s[8]);serial=s[1];frame=s[0];}
        if(p.w!=int(s[7])||p.h!=int(s[8]))throw runtime_error("TU width");
        int n=s[10];bool chosen[16]{};
        for(int k=0;k<n;k++){
           int j=-1,top=-1;
           for(int u=0;u<n;u++)if(!chosen[u]){
              int score=order?p.priority(s[12+u],s[28+u],order):0;
              if(score>top){top=score;j=u;}
           }
           chosen[j]=true;int pos=s[12+j],a=s[28+j];
           if(a>4095||a<=0||p.grid.at(pos))throw runtime_error("support");
           Sample v;
           int basis=p.extract(v,s,j,k,order);
           orientation.put(char(basis<0));
           // Read the truth only after the address and the orientation have been fixed.
           int value=(s[11]&(1u<<(31-j)))?-a:a;
           v.add(value*basis<0);p.grid[pos]=value;p.prev=pos;
           out.write((const char*)v.u,96);++rows;
        }
     }
     if(!input.eof()||!out)throw runtime_error("trace error");
     cout<<key<<" "<<rows<<endl;
  }
}
