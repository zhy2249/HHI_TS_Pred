from scale3 import *
def check():
    src=(t/'price13b.cpp').read_text()
    s=src[:src.index('static vector<Term> policy')]
    s+='struct TestFrame:AtgPath::State {uint16_t spectra[4]{};};\n'
    s+=(r/'spectrum13.h').read_text().replace('AtgPath::State','TestFrame').replace('#pragma once','')+'\n'
    s+=r'''static vector<Term> restrict13[5][2];
int main(int argc,char**argv){
 string root=argv[1];
'''
    s+=src[src.index(' for(int k=0;k<5;k++)for(int g=0;g<2;g++)'):src.index(' #pragma omp parallel for')]
    s+=r'''
 auto list=split(root,"main,classB,history,dev32");
 vector<array<unsigned long long,4>> counts(list.size());
 #pragma omp parallel for schedule(dynamic)
 for(unsigned z=0;z<list.size();z++){
   const auto&v=list[z];
   for(int i=0;i<v.count;i++){
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      unsigned j=0; Trace tr{};TestFrame p{};p.mode=33;
      for(auto ev:f.events){
        if(ev.ctx>=65534)continue;
        const auto&a=f.view.at(j);tr.begin(a);
        unsigned c=ev.ctx,g=Atg82::families[c],r=ev.st>>6,y=ev.x,m=ms.at(j);
        if(g==12||g==13){
          Pre st;static_cast<States&>(st)=f.sts[j];
          Record rec;rec.make(c,g,r,m,st,a,f.ev[j],tr);
          unsigned base=g==12&&a.inter?r:m;
          Aligned13 input;input.measure(rec.u,g,base);
          int value[4]{};
          for(int k=1;k<4;++k)for(auto &test:restrict13[k<3?k:k+int(a.inter)][g-12]){
              int index=0;
              for(int b=0;b<test.depth;b++)index|=int(input.u[test.f[b]]>test.t[b])<<b;
              value[k]+=test.val[index];
          }
          int net=(value[1]+value[2]+2*value[3])/4;
          int step=(23*net+(net<0?-32:32))/64;
          unsigned expected=step?row(base,step):base;
          p.a=a;p.evidence=f.ev[j];
          p.spectra[0]=rec.u[124];p.spectra[1]=rec.u[125];p.spectra[2]=rec.u[121];p.spectra[3]=rec.u[122];
          if(p.a.edge==2)verify(!p.spectra[2]&&!p.spectra[3],"last exterior");
          if(p.a.ptr<1||p.a.ptr>rec.u[65]||!p.spectra[0]||!p.spectra[1])throw runtime_error("bad scan support");
          unsigned actual=Atg9::spectrum(p,c,g,r,base,p.lastRow,st);
          if(actual!=expected){
            cerr<<v.key<<" at "<<i<<" "<<j<<" "<<c<<" g "<<g<<" "<<base<<" -> "<<expected<<" got "<<actual<<endl;
            throw runtime_error("mismatch");
          }
          counts[z][2*unsigned(a.inter)+g-12]++;
        }
        tr.update(c,g,r,y,a);p.history=AtgE4::advance(p.history,c,y);p.lastRow=r;++j;
      }
   }
 }
 ofstream out(root+"/check13.csv");
 out<<"case,I_sig,I_level,B_sig,B_level\n";
 for(unsigned k=0;k<list.size();k++){
    out<<list[k].key;
    for(auto count:counts[k])out<<','<<count;
    out<<'\n';
 }
 cout<<"verified "<<counts.size()<<" cases"<<endl;
}
'''
    (t/'check13.cpp').write_text(s)
    compile_it('check13')
    subprocess.run([r/'check13',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    a=rows(r/'check13.csv')
    print([sum(int(x[k])for x in a)for k in list(a[0])[1:]])
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':check()
