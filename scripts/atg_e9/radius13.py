"""Control the information source at a common table budget. All splits are learned from fit + transfer only."""
from scale3 import *
from tags6 import screen
def train_program():
    s=(t/'learn3.cpp').read_text()
    s=s.replace('#include "spatial.hpp"','#include "spatial.hpp"\n#include "radius13.hpp"')
    i=s.index(' const bool enhance=');j=s.index(' unsigned n=data.size();',i)
    s=s[:i]+''' const auto cap=unsigned(dst.back()=='A'?48:dst.back()=='B'?80:116);
 for(unsigned id=0;id<cap;id++)features.push_back(Feature{id});
 vector<Data> data;
 auto samples=split(root,"fit,transfer");
 size_t total=0;
 for(auto&v:samples)total+=fs::file_size(root+"/rich/"+v.key+"/"+to_string(group)+".u16")/sizeof(Vec);
 data.reserve(total);
 for(auto &f:features)f.entries.reserve(total);
 for(auto &v:samples){
    string pf=root+"/rich/"+v.key+"/"+to_string(group)+".u16";
    if(!fs::file_size(pf))continue;
    auto a=take<Vec>(pf);
    for(auto &x:a){
       if(!x[60]||x[60]>x[65]||!x[124]||!x[125]||x[121]<x[122]||x[236]>1)throw std::runtime_error("causality invariant");
       unsigned q=(group==12&&x[14])?x[1]:x[2];
       Detail13 z;z.make(x.data(),group,q);
       data.push_back({int(q),float(x[236])});
       for(auto&f:features)f.entries.push_back(z.u[f.id]);
    }
 }
 verify(data.size()==total,"feature alignment");
'''+s[j:]
    s=s.replace('it<12','it<6').replace('51.*z.g/(z.h+10.)','38.*z.g/(z.h+24.)')
    i=s.index('int main(')
    s=s[:i]+'''int main(int argc,char**argv){
 string root=argv[1];
 for(char key:std::string("ABC")){
   string dst=root+"/radial13"+key;fs::create_directories(dst);
   #pragma omp parallel for schedule(static)
   for(int g=12;g<=13;g++)study(root,dst,g);
   cout<<"regime "<<key<<" complete"<<endl;
 }
}
'''
    assert '38.*z.g'in s and 'it<6' in s
    (t/'fit13.cpp').write_text(s)
    compile_it('fit13')
def revenue():
    s=(t/'price10b.cpp').read_text().replace('#include "spatial.hpp"','#include "spatial.hpp"\n#include "radius13.hpp"')
    s=s.replace('static vector<Term> policy[8][20];','''static vector<Term> policy[8][20],restrict13[3][2];
static const char *comparison[]={"S10","scalar","radial","local","level","sig","first","prefix","few"};''')
    i=s.index(' #pragma omp parallel for schedule(dynamic)')
    s=s[:i]+''' for(int k=0;k<3;k++)for(int g=0;g<2;g++){
   ifstream in(root+"/radial13"+char('A'+k)+"/"+to_string(g+12)+".fit");
   verify(bool(in),"missing fit");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
      verify(g+12==group&&pos==int(restrict13[k][g].size())&&a.depth<=6,"shape");
      for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
      for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
      verify(!in.fail(),"partial");restrict13[k][g].push_back(a);
   }
 }
'''+s[i:]
    i=s.index('   string path[N]');j=s.index('   for(int i=0;i<v.count;i++){',i)
    s=s[:i]+'''   const int M=9;
   string path[M];for(int k=0;k<M;k++){
      path[k]=root+"/d13_"+comparison[k]+"/"+v.key;fs::create_directories(path[k]);
   }
   ofstream log(path[0]+"/detail.csv");log<<"case,frame,group,n";
   for(int k=0;k<M;k++)log<<','<<comparison[k];
   log<<std::endl<<setprecision(16);
'''+s[j:]
    s=s.replace('Out out[N],ref;', 'Out out[M],ref;')
    i=s.index('        for(int z=0;z<N;z++){\n          int step=')
    s=s[:i]+r'''        int level=(23*S[7]+(S[7]<0?-32:32))/64;
        unsigned base=level?row(m,level):m;
        if(g==12&&a.inter)base=r;
        unsigned choices[M];fill_n(choices,M,base);
        if(g==12||g==13){
          Detail13 f;f.make(rec.u,g,base);
          for(int k=0;k<3;k++){
            int score=0,shortscore=0,nb=0;
            for(auto &test:restrict13[k][g-12]){
              int key=0;
              for(int b=0;b<test.depth;b++)key|=int(f.u[test.f[b]]>test.t[b])<<b;
              score+=test.val[key];
              if(++nb<=2)shortscore=score;
            }
            auto adjust=[&](int v){return v?row(base,(23*v+(v<0?-32:32))/64):base;};
            unsigned q=adjust(score);
            choices[1+k]=q;
            if(k==2){
               if(g==13)choices[4]=q;else choices[5]=q;
               if(i==0)choices[6]=q;
               if(a.ptr<=16||a.edge)choices[7]=q;
               choices[8]=adjust(shortscore);
            }
          }
        }
        for(int z=0;z<M;z++)cost[g][z]+=baseline-out[z].regular(y,choices[z],nullptr);
        tr.update(c,g,r,y,a);++j;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==j,"tick");cur++;}
      finish(ref,f.events);verify(ref.buf==take<uint8_t>(keyfile(root,v,i)+".rbsp"),"M control");
      for(int z=0;z<M;z++){
        finish(out[z],f.events);
        if(!z)verify(out[z].buf==take<uint8_t>(root+"/s10_pair/"+v.key+"/"+to_string(i)+".rbsp"),"S10 control");
        store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);
      }
      for(int g:{12,13}){
        log<<v.key<<','<<i<<','<<names[g]<<','<<n[g];
        for(int z=0;z<M;z++)log<<','<<cost[g][z];
        log<<'\n';
      }
   }
   cout<<v.key<<endl;
 }
}
'''
    assert 'restrict13[3][2];'in s and 'S10 control'in s
    (t/'price13.cpp').write_text(s)
    compile_it('price13')
def execute(tags):
    load()
    subprocess.run([r/'price13',r,','.join(tags),'radial'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plans=[('s10_pair','d13_S10',0xe922)]+[('d13_'+k,'d13_'+k,0xea10+j)for j,k in enumerate(['scalar','radial','local','level','sig','first','prefix','few'])]
    price9.rates9(plans,r/('angles13_'+tags[0]),tags,False,'s10_pair')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    train_program()
    revenue()
    subprocess.run([r/'fit13',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    subprocess.run(['sync','-f',r],check=True)
    execute(screen)
