"""Joint replacement for CP3 cell updates and the S13 correction. Train only on fit + transfer."""
from scale3 import *
def generate():
    s=(t/'fit13b.cpp').read_text()
    i=s.index('struct Data');j=s.index('struct Feature',i)
    s=s[:i]+r'''
struct Gate14{
 int k=0;int f[6]{},t[6]{},v[64]{};
 int output(const Aligned13 &x)const{
   int slot=0;for(int j=0;j<k;j++)slot|=int(x.u[f[j]]>t[j])<<j;
   return v[slot];
 }
};
struct Teacher14{
 vector<Gate14> f[3];
 Teacher14(const string&root,int g,int inter){
    for(int i=0;i<3;i++){
       int id=i==2?i+inter:i;
       ifstream file(root+"/halo13"+char('A'+id)+"/"+to_string(g)+".fit");
       int a,n;Gate14 z;
       while(file>>a>>n>>z.k){
           verify(a==g&&n==f[i].size()&&z.k<=6,"bad teacher");
           for(int j=0;j<z.k;j++)file>>z.f[j]>>z.t[j];
           for(int j=0;j<(1<<z.k);j++)file>>z.v[j];
           verify(bool(file),"bad teacher values");f[i].push_back(z);
       }
       verify(f[i].size()==6,"teacher incomplete");
    }
 }
 int apply(unsigned q,const Aligned13 &x)const{
    int sum=0;
    for(int j=0;j<3;j++)for(auto &b:f[j])sum+=(j==2?2:1)*b.output(x);
    sum/=4;
    return row(q,(23*sum+(sum<0?-32:32))/64);
 }
};
static inline int hist14(const uint16_t*x){
 uint64_t h=0;
 for(int j=155;j>=152;j--)h=(h<<16)|x[j];
 return AtgE4::delta(x[0],h,4);
}
struct Data{int m;float target;int s;};
struct Aggregate14 {double total=0,one=0;};
struct Prices14{
 double a[512],b[512];
 Prices14(){
    for(int j=0;j<512;j++){
        a[j]=-log1p(-base(j));
        b[j]=-log(base(j))-a[j];
        verify(int(row(j,0))==j,"bad zero row");
    }
 }
};
''' +s[j:]
    s=s.replace(' const auto tag=dst+"/"+to_string(group)+".fit";',' const auto tag=dst+"/"+to_string(group)+".fit";')
    i=s.index(' const int level=');j=s.index(' vector<Data> data;',i)
    s=s[:i]+''' const int level=dst.back()-'A',inter=level%2;
 const bool anchored=level<2;
 Teacher14 teacher(root,group,inter);
 Prices14 price;
 // Cheap sufficient inputs for a single odds row: no per-event division and no old model output.
 for(int id:{1,2,4,5,6,7,8,9,10,11,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,40,42,43,44,45,46,47,48,49,54,55,56,57,62,63,64,65,66,69,70,71,72,73,74,75,133,140,141,142,143,144,145,146,147,148,149,154,156,157,158,159,164,165,170,171,175,176,181}){
     features.push_back(Feature{unsigned(id)});
 }
''' +s[j:]
    s=s.replace('if(level>=2&&unsigned(level-2)!=x[14])continue;', 'if(unsigned(inter)!=x[14])continue;')
    s=s.replace('data.push_back({int(q),float(x[236])});','''int taught=teacher.apply(q,z);
       double soft=(base(taught)+x[236])*.5;
       int seed=anchored?hist14(x.data()):0;
       data.push_back({int(x[1]),float(soft),seed});''')
    s=s.replace('double p=shift(base(x.m),x.s/64.);','double p=base(row(x.m,x.s));')
    s=s.replace('double best=3.6','double best=1.0')
    i=s.index('    Node nodes[W]');j=s.index('    report<<group',i)
    s=s[:i]+r'''    // Exact minimization for a prespecified address and all allowed integer corrections.
    // Identical (base row, preexisting correction, address) triples have a common price.
    int values[W]{};unsigned length=1u<<selected.size();int nz=0;
    constexpr int R=48+6*16, NS=2*R+1;
    vector<int> map(length*512*NS,-1);
    struct Summary{int bin,raw,shift;Aggregate14 v;};
    vector<Summary> dict;dict.reserve(min(n,500000u));
    for(unsigned j=0;j<n;j++){
       auto &x=data[j];verify(abs(x.s)<=R,"correction bounds");
       int &p=map[(cell[j]*512+x.m)*NS+x.s+R];
       if(p<0){p=int(dict.size());dict.push_back({cell[j],x.m,x.s,{}});}
       auto &slot=dict[p].v;slot.total++;slot.one+=x.target;
    }
    double loss[W][33]{};
    for(auto &v:dict){
        for(int off=-16;off<=16;off++){
           auto q=row(v.raw,v.shift+off);
           loss[v.bin][off+16]+=v.v.total*price.a[q]+v.v.one*price.b[q];
        }
    }
    double improvement=0;
    for(unsigned k=0;k<length;k++){
       int best=0;double minimum=loss[k][16];
       for(int off=-16;off<=16;off++){
          double penalty=8.*sq((log(2.)/16)*off);
          double value=loss[k][16+off]+penalty;
          if(value<minimum){best=off;minimum=value;}
       }
       values[k]=best;nz+=best!=0;
       improvement+=loss[k][16]-minimum;
    }
    verify(improvement>=0,"loss increased");
    #pragma omp critical
    cout<<dst.back()<<" group "<<group<<" step "<<it<<" reduction_nats "<<setprecision(11)<<improvement<<" effective "<<nz<<endl;
    if(!nz)break;
''' +s[j:]
    s=s.replace('root+"/halo13"','root+"/compact14"').replace('file(root+"/compact14"','file(root+"/halo13"')
    assert 'compact14' in s and 'fit,transfer' in s
    (t/'learn14.cpp').write_text(s)
    compile_it('learn14')
def train():
    generate()
    subprocess.run([r/'learn14',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    for letter in 'ABCD':
        for g in (12,13):
            p=r/('compact14'+letter)/f'{g}.fit'
            print(p.parent.name,g,len(p.read_text().splitlines()),sha(p))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':train()
