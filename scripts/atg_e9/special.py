"""Conditional projections for the explicitly observed second reference and motion/depth grids."""
from foundation import *
def design():
    s=(t/'project.cpp').read_text()
    s=s.replace('vector<int> order={0,2,1,3,4,6,9,10,7,12,13,14,15,16,18,19,17,11,8,5};','vector<int> order={0,2,1,3,4,6,9,10,7,14,15,16,18,19,8,5,11,17};').replace('i<NUM;i++','i<int(order.size());i++')
    s=s.replace('root+"/projection"','root+"/temporal"').replace('j>=478))','j>=478)||(j>=235+32&&j<235+74))')
    s=s.replace('for(size_t j=0;j<x.size();j++,serial++){','''struct Entry {unsigned seq,ctx;};
    auto records=take<Entry>(root+"/land2/"+v.key+"/index.u32");
    struct NodeData {uint32_t fields[8];uint16_t vec[112];};
    auto seq=take<NodeData>(root+"/land2/"+v.key+"/nodes.bin");
    unsigned cursor=0;
    for(size_t j=0;j<x.size();j++,serial++){
       while(cursor<records.size()&&Atg82::families[records[cursor].ctx]!=group)++cursor;
       verify(cursor<records.size()&&records[cursor].ctx==x[j][0],"alignment");
       unsigned z=records[cursor++].seq;
       if(!x[j][14]||!z)continue;
       verify(a[j][1]==seq[z-1].vec[1],"texture");''')
    s=s.replace('for(auto &f:features)f.entries.push_back(reader(f.id));',
        'for(auto &f:features)f.entries.push_back(f.id>=267&&f.id<309?seq[z-1].vec[f.id-235]:reader(f.id));')
    s=s.replace('unsigned n=data.size();','unsigned n=data.size();if(!n){ofstream a(tag);return;}')
    s=s.replace('.25*x[j][236]+.75*soft','.65*x[j][236]+.35*soft')
    s=s.replace('if(serial%period)continue;','').replace('unsigned period=max','[[maybe_unused]] unsigned period=max')
    s=s.replace('double best=1.6;','double best=3.6;')
    (t/'temp.cpp').write_text(s)
def write_engine():
    # Always test matching full/partial budgets; candidate choice uses dev only.
    s=(t/'reader9.cpp').read_text()
    s=s.replace('static vector<Term> policy[20];','static vector<Term> policy[2][20];')
    start=s.index('const char* variants');end=s.index(' #pragma omp parallel for')
    s=s[:start]+'''const char *variants[]={"high","med","lite","base","static"};
int main(int argc,char**argv){
 string root=argv[1],label=argv[3];auto list=split(root,argv[2]);
 for(int family=0;family<2;family++)for(int g=0;g<20;g++){
   if(family&&(g==12||g==13))continue;
   ifstream in(root+(family?"/temporal/":"/projection/")+to_string(g)+".fit");
   verify(bool(in),"missing model");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
     verify(g==group&&pos==int(policy[family][g].size())&&a.depth<=6,"policy");
     for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
     for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
     verify(!in.fail(),"partial");policy[family][g].push_back(a);
   }
 }
'''+s[end:]
    s=s.replace('root+"/land/"','root+"/land2/"').replace('q.f+25','q.f+74')
    i=s.index('        const auto&features=policy')
    j=s.index('          const unsigned v2=',i)
    s=s[:i]+'''        const auto&features=policy[a.inter&&g!=12&&g!=13][g];int score[13]={};
        for(int a0=0;a0<int(features.size());a0++){
          auto &u=features[a0];score[a0+1]=score[a0]+u.val[u.address(rec,land)];
        }
        const bool temporal=a.inter&&g!=12&&g!=13;
        int caps[]={12,limit(1,g,true),limit(2,g,true),limit(1,g,true),12};
        if(g==12)for(auto&h:caps)h=0;
        if(g==13){caps[0]=6;caps[1]=2;caps[2]=caps[3]=caps[4]=0;}
        if(!a.inter){caps[2]=caps[3]=0;caps[4]=caps[0];}
        for(int z=0;z<N;z++){
          const int h=min(int(features.size()),caps[z]);
          int s=score[h];
          if(z==4&&temporal){
            s=0;for(auto &u:policy[0][g])s+=u.val[u.address(rec,land)];
          }
          int step=(23*s+(s<0?-32:32))/64;
'''+s[j:]
    (t/'temporal9.cpp').write_text(s)
if __name__=='__main__':design();write_engine()

