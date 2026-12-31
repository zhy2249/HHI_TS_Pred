#include "bv_engine.hpp"
struct Rule{int bias,m[4],w[64];} map0[20][31];
void check_value(Engine&m,const Token2&t,const U*ad,bool direct){
 Token2 w=t;w.y^=1;w.w=(t.w+271)%512;w.seq^=31;
 if(direct)w.r=(t.r+217)%512;
 Cell c{},d{};m.streamAd=ad;
 float s=m.predict(t,c);float t0=m.predict(w,d);
 assert(s==t0);
 auto prev=m.h;m.commit(t,c);auto now=m.h;m.h=prev;w.y=t.y;m.commit(w,d);
 assert(memcmp(&now,&m.h,sizeof(Vec))==0);m.streamAd=nullptr;
}
int main(){
 setup5();
 for(int i=0;i<512;i++)assert(odds(i,0)==i);
 int k0=0,g0,j0;ifstream tp("meta/teacher.txt");
 while(tp>>g0>>j0){auto&r=map0[g0][j0];tp>>r.bias;for(auto&z:r.m)tp>>z;for(auto&z:r.w)tp>>z;assert(tp);k0++;}assert(k0==354);
 ifstream set("meta/bv_choice.txt");Engine a(false),d(true);int i,reg,ep;set>>i>>reg>>ep;a.load("BV_A"+to_string(i));set>>i>>reg>>ep;d.load("BV_D"+to_string(i));assert(set);
 ofstream out("tables/bv_guard.csv");out<<"id,frames,n,masked_trials,matched,reads,b8_changed,first_old\n";
 ifstream f("meta/bv_eval.list");string path;int id,n0=0,frames;
 while(f>>id>>path>>frames){
  double charge=0;int checks=0,aligned=0,hits=0,old=0;
  Buffer b(path);a.data=d.data=&b;
  assert(int(b.spans.size())==frames);
  for(int fr=0;fr<frames;fr++){
   a.clear();d.clear();int task=37,prev=37,run=0,ones=0,last=0,word=0,tail=0,pre=0,num=0,history=0,grp=0;
   auto [pos,len]=b.spans[fr];
   for(int j=pos;j<pos+len;j++){
    const auto&e=b.p[j];const U*ad=b.addr.start+b.off[j];
    if(fr==0)charge+=e.role==37?1.:paid(e.y,e.r);
    assert(e.seq==fr&&e.prior==prev&&e.earlier==task&&e.last==last&&e.word==word&&e.tail==min(255,tail)&&e.prefix==(pre&255));
    assert(e.run==min(255,run)&&e.ones==min(255,ones)&&e.already==min(255,num)&&e.history==history&&e.index1==min(255,grp));
    assert(e.y<=1&&e.role<=37&&e.r<512&&e.w<512&&e.u<512);
    if((j-pos)%53==0){
     check_value(a,e,ad,false);check_value(d,e,ad,true);checks++;
    }
    if(e.role==37){
     assert(e.c==1362&&e.u==256&&e.r==256);pre=((pre<<1)|e.y)&65535;history=((history<<1)|e.y)&255;num++;continue;
    }
    int g=typ(e),role=e.role;old+=(e.w!=e.r);
    if(widths[g]){
     int t=g==1?role-1:g==10?role-10:g==13?role-13:g==6?role-20:g==14?role-24:0;
     assert(t>=0&&t<4);int delta=0;
     for(int j=0;j<widths[g];j++)if(ad[j]!=255){
      assert(ad[j]<64);auto&r=map0[g][j];delta+=r.bias+r.m[t]*r.w[ad[j]];hits++;
     }
     assert(odds(e.u,(clamp(delta+194,0,384)>>2)-48)==e.r);aligned++;
    }
    prev=task;task=e.role;if(task!=prev)ones=run=0;run++;ones+=e.y;last=e.y;
    if(num)tail=num;num=pre=0;word=((word<<1)|e.y)&255;
    if(task==31||(task>=13&&task<=16))grp++;else grp=0;
   }
  }
  out<<id<<','<<frames<<','<<b.n<<','<<checks<<','<<aligned<<','<<hits<<','<<old<<','<<setprecision(17)<<charge<<'\n';n0++;
 }
 assert(n0==64);cout<<n0<<" panels verified"<<endl;
}
