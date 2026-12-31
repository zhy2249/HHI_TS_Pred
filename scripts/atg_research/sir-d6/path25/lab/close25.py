from twentyfive import *
def produce():
 s=(lab25/'test25.cpp').read_text()
 s=s.replace('struct Test:Full{',r'''struct Feedback{
 int16_t cfg[16][2];
};
struct Test:Full{
 int16_t structure[16]{},value[16]{};int err=0,correction=0,amplify=16;
 const Feedback*fb=nullptr;
 void reset(){Full::reset();fill_n(structure,16,0);}
 void beginEvidence(){
  int delta=0;err=0;
  if(fb)for(int j=0;j<16;j++){
   auto a=fb->cfg[j];int w=(int(a[1])*c.z[a[0]%56]+8)>>4;
   value[j]=w;delta+=w*structure[j];
  }
  correction=clamp((delta+128)>>8,-4096,4096);
 }
 void updateEvidence(int y){
  if(!fb)return;
  err+=1024*y-2*record-1;
  if(y&&hist.part<7)return;
  for(int j=0;j<16;j++){
   auto a=fb->cfg[j];
   int h=structure[j],r=a[0]<56?31744:32752;
   int change=value[j]*err;
   int gain=clamp((change*amplify+2048)>>12,-32768,32767);
   structure[j]=clamp(((r*h+16384)>>15)+gain,-32768,32767);
  }
 }''')
 s=s.replace('if(k==2){level=', 'if(k==2){beginEvidence();level=').replace('clamp(level+fix3','clamp(level+correction+fix3').replace('  if(!y||hist.part==7){','  updateEvidence(y);\n  if(!y||hist.part==7){')
 i=s.index(' vector<pair<int,int>> plan=')
 s=s[:i]+r''' Feedback cells[32];ifstream data("path25/work/motion.i16",ios::binary);data.read((char*)cells,sizeof cells);assert(data);
 vector<pair<int,int>>plan={{-1,-1}};
 for(int i:{6,14,17,21}){
  int t=(i==6?0:i==14?8:i==17?12:16);
  for(int k:{-1,0,1,2,3})plan.push_back({i,k<0?-1:t+k});
 }
''' +s[s.index(' auto list=files'): ]
 s=s.replace('for(auto [model,mode]:plan){','for(auto [model,idx]:plan){int mode=16;')
 s=s.replace('Test v;v.init(d);','Test v;v.init(d);v.fb=idx<0?nullptr:&cells[idx];')
 s=s.replace("<<model<<','<<mode", "<<model<<','<<idx")
 put(lab25/'close25.cpp',s)
if __name__=='__main__':produce()
