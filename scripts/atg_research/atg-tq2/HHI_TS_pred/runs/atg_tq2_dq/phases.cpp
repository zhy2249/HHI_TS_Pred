#include "signal.h"
#include <filesystem>
struct Profile{long long n=0;double E=0,E2=0,shift=0,D=0,aux=0;};
int main(int argc,char**argv){
 if(argc<3)return 1;
 ifstream in(argv[1],ios::binary);ofstream out(argv[2]);
 if(!in||!out)return 2;
 out<<"block,frame,qp,intra,w,h,high,K,j,u,k,flip,left,right,loss0,lower,upper,kleft,kright,neigh,taps,ctx,meanT,diffT,opp,err,about,gap,step,pixel,old,bitscale\n"<<setprecision(12);
 Head u;Item q[1024];int st[1024],iv[1024],field[1024];Costs c[1024];int num=0;
 while(in.read((char*)&u,sizeof(u))){
    int n=u.w*u.h;if(n>1024||u.last>=n||u.last<0||!in.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
    Scale sc(u);
    int s=0;Costs l{0,INF,INF,INF};
    for(int j=n-1;j>=0;--j){
       c[j]=l;st[j]=s;int v=iv[j]=rec(s,q[j].q);
       s=tr(s,q[j].q);l=advance(l,v,false);
       if(sc(v)!=q[j].z)throw runtime_error("inverse");
       field[q[j].pos]=abs(v);
    }
    Costs r{};
    for(int j=0;j<n;j++){
      int v=iv[j];int a=abs(v),m=abs(q[j].q),sg=(v>0)-(v<0);
      if(a){
        auto z=cell(a,c[j],r);
        int mask=2*(st[j]&1)-1,alt=a+mask;
        double delta=(sc(alt)-sc(a))/sc.unit;
        int prev=c[j][st[j]^1],next=r[tr(st[j],m)^1],other=extra(alt,c[j],r);
        int prior=0,after=0,close=0,mass=0;
        int xx=q[j].pos%u.w,yy=q[j].pos/u.w;
        for(int dir:{-1,1}){
          int h=j+dir;
          while(h>=0&&h<n&&!iv[h])h+=dir;
          int value=h>=0&&h<n?min(abs(h-j),9):10;
          (dir==1?prior:after)=value;
          for(auto d: {pair<int,int>{1,0},{0,1},{1,1},{2,0},{0,2}}){
            int x=xx+dir*d.first,y=yy+dir*d.second;
            if(x<0||x>=u.w||y<0||y>=u.h)continue;
            int a=field[x+u.w*y];close+=a>0;mass+=min(a,6);
          }
        }
        int ctx=0,opp=0;
        for(int k=j+1;k<=u.last&&k<=j+5;k++)ctx+=bool(iv[k]);
        for(int k=j-1;k>=0&&k>=j-5;k--)opp+=bool(iv[k]);
        double err=(q[j].x-q[j].z)*sg/sc.unit;
        out<<num<<','<<u.p<<','<<u.q<<','<<u.intra<<','<<u.w<<','<<u.h<<','<<u.last<<','<<u.nz<<','<<j<<','<<m<<','<<a<<','<<mask<<','<<prev<<','<<next<<','<<extra(0,c[j],r)<<','<<z.lhs<<','<<z.rhs<<','<<prior<<','<<after<<','<<close<<','<<mass<<','<<ctx<<','<<xx+yy<<','<<xx-yy<<','<<other<<','<<err<<','<<delta<<','<<opp<<','<<sc.unit<<','<<sc.pixel<<','<<abs(q[j].z)<<','<<.57*exp2((u.q-12.)/3.)/(sc.unit*sc.unit*sc.pixel)<<'\n';
      }
      r=advance(r,v,true);
    }
    num++;
 }
}
