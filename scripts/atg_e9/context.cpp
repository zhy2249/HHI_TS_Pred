// Causal training record. All columns are materialised BEFORE reading the current outcome.
#include "lab.hpp"
#include <array>
struct Trace{
 unsigned tick=0,entry=0,tustart=0,lastnode=0,lasttu=0,epword=0,epn=0;
 unsigned lastQ[8]{},token[8]{},visit[1362]{},when[1362]{},cx[1362]{},lastBase[1362]{};
 unsigned fam[NUM]{},since[NUM][2]{},last[NUM]{},size[NUM]{},ones[NUM]{},words[NUM]{};
 int err[NUM]{},localerr[NUM]{};
 unsigned active=0,done=0,scopeM=0,scopeR=0,tuN=0,tuOne=0,tuBig=0,priorN=0,priorOne=0,priorBig=0;
 unsigned priorMode=0,countCG=0,rank=0,top=0;
 void begin(const View&a){
   if(lastnode!=a.node){
     lastnode=a.node;entry=tick;done=active=0;priorMode=scopeM;scopeM=scopeR=0;
     fill_n(last,NUM,0);fill_n(size,NUM,0);fill_n(ones,NUM,0);fill_n(words,NUM,0);fill_n(localerr,NUM,0);
   }
   if(lasttu!=a.tu){
      lasttu=a.tu;tustart=tick;priorN=tuN;priorOne=tuOne;priorBig=tuBig;
      tuN=tuOne=tuBig=countCG=rank=top=0;
   }
 }
 void update(unsigned c,unsigned g,unsigned r,unsigned y,const View&a){
    ++tick;when[c]=tick;visit[c]++;cx[c]=2*cx[c]+y;lastBase[c]=r;
    if(g==12) {tuN++;tuOne+=y;}
    if(g==13){tuBig+=y;if(a.kind==1&&a.edge){++tuN;++tuOne;}}
    if(g==11){++countCG;rank+=y;}
    if(g==10){top=2*top+y;}
    active|=1u<<g;done|=y<<g;
    last[g]=tick;fam[g]=tick;since[g][y]=tick;size[g]++;ones[g]+=y;words[g]=words[g]*2+y;
    err[g]=(err[g]*63/64)+int(y*512)-int(r);
    localerr[g]+=int(y*512)-int(r);
    for(int i=7;i>0;--i){lastQ[i]=lastQ[i-1];token[i]=token[i-1];}
    lastQ[0]=r;token[0]=2*c+y+2;scopeM=2*scopeM+y;scopeR+=r;
    epword=epn=0;
 }
};
struct Record {
 uint16_t u[256]{};unsigned n=0;vector<string>*names=nullptr;
 void put(const char*k,unsigned v){if(names)names->push_back(k); u[n++]=uint16_t(min(65535u,v));}
 void make(unsigned c,unsigned g,unsigned r,unsigned m,const States&s,const View&a,const Evidence&e,const Trace&z){
#define V(v) put(#v,(v))
#define L(v) put(#v,bucket(v))
#define SM(v) put(#v,min(63u,unsigned(v)))
#define DIF(v) put(#v,clamp(int(v)+1024,0,2048))
    V(c);V(r);V(m);DIF(int(m)-int(r));V(s.rate);V(s.weight);V(s.used[0]>>6);V(s.used[1]>>6);
    V(s.slow[0]>>6);V(s.slow[1]>>6);DIF((int(s.used[0])-int(s.used[1]))>>4);
    DIF((int(s.slow[0])-int(s.slow[1]))>>4);
    V(a.site);V(a.phase);V(a.inter);V(a.qp);V(a.channel);V(a.lw);V(a.lh);V(a.depth);V(a.qt);V(a.bt);
    V(a.split);V(a.part);V(a.legal);V(a.col);V(a.lw0);V(a.lh0);V(a.aw0);V(a.ah0);V(a.left);V(a.above);V(a.sm);
    V(a.mode);V(a.skip);V(a.merge);V(a.affine);V(a.td);V(a.mask);
    V(a.lw+a.lh);V(10+a.lw-a.lh);V(a.lw0+a.lh0);V(a.aw0+a.ah0);
    V(10+a.lw-a.lw0);V(10+a.lh-a.ah0);V(20+a.lw+a.lh-a.lw0-a.lh0);V(20+a.lw+a.lh-a.aw0-a.ah0);
    V(a.plane);V(a.ypos);V(a.bpos);V(a.rpos);V(a.sub);V(a.x);V(a.y);V(a.step);V(a.nz);V(a.kind);V(a.state);
    V(a.ns);V(a.group);V(a.ptr);V(a.edge);V(a.x+a.y);V(min(a.x,a.y));V(max(a.x,a.y));
    unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
    unsigned extent=min(15u,unsigned(a.lw+a.lh));
    V(end);V(bucket(end));V(16+bucket(end)-extent);V((64*a.ptr)/(end+1));V((64*end)>>extent);V((64*a.nz)/(18-min(16,int(a.step))));
    V((a.x<<6)>>min(10,int(a.lw)));V((a.y<<6)>>min(10,int(a.lh)));
    V(e.prediction);V(e.tool);V(e.xclass);V(e.yclass);V(e.dep);V(e.type);
    V(e.left);V(e.above);V(e.lm);V(e.am);V(e.bandL);V(e.bandA);
    V(e.pieces[0]);V(e.pieces[1]);V(e.offset[0]);V(e.offset[1]);V(e.peaks[0]);V(e.peaks[1]);
    V(e.highest[0]);V(e.highest[1]);V(e.cover[0]);V(e.cover[1]);V(e.strong[0]);V(e.strong[1]);
    V(e.mean[0]);V(e.mean[1]);V(e.mean[0]+e.mean[1]);V(min(e.mean[0],e.mean[1]));V(max(e.mean[0],e.mean[1]));
    V(e.narrow[0]);V(e.narrow[1]);V(e.thin[0]);V(e.thin[1]);V(e.axis);V(e.hx);V(e.hy);V(e.mx);V(e.my);V(e.rev);
    V(e.nst);V(e.r);V(e.rr);V(e.b);V(e.bb);V(e.diag);V(e.r+e.b);V(e.rr+e.bb);V(max(e.r,e.b));V(e.r+e.b+e.rr+e.bb+e.diag);
    V(!!e.r+!!e.rr+!!e.b+!!e.bb+!!e.diag);V(!!e.r+!!e.b);V(e.lastX);V(e.lastY);V(e.dc);V(e.total);V(e.count);V(e.gt);V(e.tr);
    V(e.top[0]);V(e.top[1]);V(e.top[2]);V(e.px[0]);V(e.py[0]);V(e.px[1]);V(e.py[1]);
    L(z.tick);L(z.tick-z.entry);L(z.tick-z.tustart);L(z.visit[c]);L(z.when[c]?z.tick+1-z.when[c]:0);
    V(z.cx[c]&15);V(z.lastBase[c]);L(z.fam[g]?z.tick+1-z.fam[g]:0);
    L(z.since[g][0]?z.tick+1-z.since[g][0]:0);L(z.since[g][1]?z.tick+1-z.since[g][1]:0);
    V(z.lastQ[0]);V(z.lastQ[1]);V(z.lastQ[2]);V(z.lastQ[3]);
    V(z.token[0]);V(z.token[1]);V(z.token[2]);V(z.token[3]);V(z.token[4]);V(z.token[7]);
    V(z.scopeM&15);V(z.priorMode&15);SM(z.epn);V(z.epword&15);V(z.words[g]&31);
    V(z.size[g]);V(z.ones[g]);V(z.size[g]-z.ones[g]);DIF(z.err[g]/8);DIF(z.localerr[g]/4);
    V(z.tuN);V(z.tuOne);V(z.tuBig);V(64*z.tuOne/(z.tuN+1));V(64*z.tuBig/(z.tuOne+1));V(z.countCG);V(z.rank);V(z.top&15);
    V(z.priorN);V(z.priorOne);V(z.priorBig);V(64*z.priorOne/(z.priorN+1));V(64*z.priorBig/(z.priorOne+1));
    for(unsigned g0:{0u,1u,2u,4u,5u,6u,7u,8u,9u,10u,11u,12u,13u,14u,15u,16u,17u,19u}){
       auto field=[&](const string&f,unsigned x){put((f+to_string(g0)).c_str(),x);};
       field("seen",z.size[g0]);field("yes",z.ones[g0]);field("last",z.words[g0]&7u);
    }
#undef V
#undef SM
#undef DIF
#undef L
 }
};
int main(int argc,char**argv){
 string dir=argv[1];auto items=split(dir,argv[2]);vector<string> fields;
 Record demo;demo.names=&fields;demo.make(0,0,0,0,States{},View{},Evidence{},Trace{});verify(demo.n<255,"too many columns");
 ofstream manifest(dir+"/columns.txt");for(auto &s:fields)manifest<<s<<"\n";
 cout<<fields.size()<<" fields"<<endl;
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<int(items.size());k++){
    auto &v=items[k];
    const string d=dir+"/rich/"+v.key;
    fs::create_directories(d);
    ofstream out[NUM];for(int g=0;g<NUM;g++)out[g].open(d+"/"+to_string(g)+".u16",ios::binary);
    for(int i=0;i<v.count;i++){
      Picture pic(v.path,v.key,i);auto model=take<uint16_t>(keyfile(dir,v,i)+".m");Trace z{};size_t j=0;
      for(auto &x:pic.events){
        if(x.ctx==65535)break;
        if(x.ctx==65534){z.epword=2*z.epword+x.x;++z.epn;continue;}
        unsigned c=x.ctx,r=x.st>>6,g=Atg82::families[c];auto &a=pic.view[j];z.begin(a);
        Record f;f.make(c,g,r,model[j],pic.sts[j],a,pic.ev[j],z);
        f.u[f.n++]=i;f.u[f.n++]=x.x;
        out[g].write((const char*)f.u,f.n*sizeof(uint16_t));++j;z.update(c,g,r,x.x,a);
      }
      verify(j==model.size(),"rows");
    }
    #pragma omp critical
    cout<<k<<" "<<v.key<<endl;
 }
}

