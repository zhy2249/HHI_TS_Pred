from nineteen import *
def synth():
 s=(lab19/'skip19.cpp').read_text()
 p=(lab18/'run18.hpp').read_text();v=p[p.index('   word.set(e,s)'):p.index('  auto x=_mm256_add_epi16(feed,')]
 v=v.replace('if(word.pass())return row=512;', 'assert(!word.pass());').replace('  }\n  hist.part=s.val[12];','  hist.part=s.val[12];')
 a=''' void continue19(const Event&e,const Side&s,int y){
  role=e.role;t=role;assert(!hist.ongoing&&t!=37);writing=false;
'''+v+'''  row=record=e.r;correction=fix3::scaleof(word.r)-fix3::scaleof(e.u);
  token=net.alias[word.id];
  hist.finish(row,y);
  stage=0;
  if(!hist.ongoing)net.write<3>(state,word,feed,y,mode==2?0:value9(y),token&511);
  if(hist.ongoing||mode>=3){
   filter.read(word,e,s,t,false,0,0);filter.write(row,record,y,hist.ongoing);
  }
  if(mode>=4)edge.push<0>(t,record,y);
 }
 void commit(int y){
  if(!on){Wave::commit(y);ev=nullptr;return;}
  auto&e=*ev;auto&s=*node;
  bool cont=which(e)>=0&&y&&s.val[12]<7;
  if(mode==1){
   // The same emitted probability, with the unmodified transition computed in full.
   Wave::commit(y);ev=nullptr;return;
  }
  if(e.role==37||(mode==5&&!cont)||(mode==6&&!cont&&(e.r>>8)!=y)){
   Wave::query(e,s);Wave::commit(y);
  }else{
   inside+=cont;
   saved++;
   continue19(e,s,y);
  }
  ev=nullptr;
 }
'''
 s=s[:s.index(' void cheap_update')]+a+s[s.index('};\nint main'):]
 put(lab19/'light19.cpp',s)
if __name__=='__main__':synth()
