from base import *
def compose():
 s=(lab/'samples.hpp').read_text()
 x=s[:s.index('namespace old_')]+s[s.index('struct File {'):s.index('struct Table{')]
 r=(lab/'rich_signals.hpp').read_text().split('\n',1)[1]
 x+='using U=uint8_t;\n'+r+'''
static double price[2][512];
static uint16_t probs[97][512];
inline int odds(int base,int delta){return probs[clamp(delta+48,0,96)][base];}
inline double paid(int y,int row){return price[y][row];}
void baseCost(){
 for(int r=0;r<512;r++){
  price[1][r]=-log2((2.*r+1)/1024);price[0][r]=-log2((1023.-2*r)/1024);
  for(int x=0;x<97;x++)probs[x][r]=e10::oddsRow(r,x);
 }
}
'''
 v=(lab/'context.hpp').read_text().split('\n',2)[2]
 v=v.replace('setup5(){start5();','setup5(){baseCost();').replace('Engine():x(N){','const bool direct;\\n explicit Engine(bool raw):x(N),direct(raw){'.replace('\\n','\n'))
 v=v.replace('b=v.r,','b=(direct?v.u:v.r),').replace('prior5[v[i].r]','prior5[direct?v[i].u:v[i].r]')
 v=v.replace('for(auto&v:x)out.write((char*)&v.value,sizeof(Vec));','for(auto&v:x){Vec empty{};out.write((char*)(v.round?&v.value:&empty),sizeof(Vec));}')
 # Current and 567 are the only admissible offsets. No pilot score, array or panel loader.
 assert '.w,' not in v and '.w]' not in v and 'start5' not in v and 'e.w' not in v
 v=v.replace(' const Buffer*data=nullptr;', ' const U*streamAd=nullptr;const Buffer*data=nullptr;').replace('const U*ad=data->addr.start','const U*ad=streamAd?streamAd:data->addr.start')
 v=v.replace('float d=predict(v[i],cell[i]);','float d=predict(v[i],cell[i]);if(streamAd)streamAd+=widths[typ(v[i])];')
 write(lab/'bv_engine.hpp',x+v)
if __name__=='__main__':compose()
