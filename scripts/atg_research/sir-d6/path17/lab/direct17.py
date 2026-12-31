from seventeen import *
from port12 import sub
def generate():
 s=(lab17/'feed17.cpp').read_text()
 s=s.replace('struct Policy{','struct Policy{\n int16_t rho[49][2][16]{};')
 s=s[:s.index(' void load(')]+''' void load(ifstream&v){
  v.read((char*)p,sizeof p);v.read((char*)rho,sizeof rho);
  assert(v);
 }
'''+s[s.index('};\nstruct Sim'):]
 s=s.replace('  int l=1<<w.speed,l2=(l+32)>>6;','  auto l=_mm256_loadu_si256((const __m256i*)w.rho[t][0]),l2=_mm256_loadu_si256((const __m256i*)w.rho[t][1]);')
 s=s.replace('_mm256_set1_epi16(l2)','l2').replace('_mm256_set1_epi16(l)','l')
 s=s[:s.index('  int a=r==512')] + '''  int d=r==512?512:2*r+1;
'''+s[s.index('  auto c=_mm256_mulhrs'):]
 s=s[:s.index('int main(){')]+'''template<int F>void probe(string tag){
 auto a=files("select");vector<string>txt(a.size());
 ifstream f("path17/work/"+tag+".params",ios::binary|ios::ate);auto size=f.tellg();f.seekg(0);
 assert(f&&size>0&&int64_t(size)%7840==0);
 vector<Policy>w(size/7840);
 for(auto&v:w)v.load(f);
 assert(f&&f.peek()==EOF);
'''+s[s.index(' #pragma omp parallel'):].replace('Arc<true,17>','Arc<true,F>')
 s=s.replace("<<b.k<<','<<b.closure<<','<<b.speed<<','<<b.gain<<','","").replace('i,arm,num,feedback,speed,gain,','i,arm,').replace('save17("feedback",raw);','save17("active_"+tag,raw);')
 s+='''
int main(int argc,char**argv){
 setup();for(int i=1;i<argc;i++){
  string name=argv[i];if(name.substr(0,2)=="17")probe<17>(name);
  else if(name.substr(0,2)=="19")probe<19>(name);else abort();
 }
}
'''
 put(lab17/'active17.cpp',s)
if __name__=='__main__':generate()
