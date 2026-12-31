from common import *
def build():
 src=root/'seed';cm=src/'Lib/CommonLib'
 f=cm/'ERCollect.h';orig=(E/'HHI/source/Lib/CommonLib/ERCollect.h').read_text()
 z=orig.split('constexpr int erCap')[0]+'''}
void erRecord(const e10::State&s,unsigned c,unsigned r,unsigned y,const BinProbModel_Std&m){
 const int g=e10::families[c];
 if(!(g==2||g==3||g==4||g==5||g==9||g==13))return;
 int j=g<6?g:g==9?(c<170?6:7):11+std::clamp(int(s.a.kind)-1,0,2);
 static auto *fp=std::fopen("fields.dat","wb");
 uint16_t t[e10::ER_DIM+2];t[0]=c+2048*y;t[1]=j;e10::gather(s,c,r,m,t+2);
 if(!fp||std::fwrite(t,sizeof(t),1,fp)!=1)std::abort();
}
'''
 f.write_text(z)
 o=root/'bin/Collect.o'
 buildobj(src,'CommonLib','Contexts',o,['-DER_CAPTURE=1'])
 linknew('DecoderApp',[o,E/'bin/BinDecoder.o',E/'bin/VLCReader.o'],root/'bin/Collect')
def work(k,i):
 d=cache(k);f=d/'fields.dat';app=root/'bin/Collect'
 h=sha(event(k));pr=rd(E/'open'/k/'ok.json')
 assert h==pr['id']['trace']
 src=base(k);done=d/'ok.json'
 if done.exists()and f.exists():
  x=rd(done)
  assert x['app']==sha(app) and x['data']==sha(f) and x['trace']==h;return x
 x=run([app,'-b',src,'--SEIDecodedPictureHash=1'],d,'collect',i)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(d/'collect.log').read_text())==cases[k]['md5']
 assert f.stat().st_size%928==0
 y=dict(case=k,app=sha(app),trace=h,data=sha(f),records=f.stat().st_size//928,md5=len(cases[k]['md5']),kib=x['kib'])
 put(done,y);log('read',k,y['records']);return y
if __name__=='__main__':
 if not (root/'bin/Collect').exists():build()
 def lane(n):return [work(k,n*2) for k in list(cat)[n::2]]
 with cf.ThreadPoolExecutor(2)as pool:write(tables/'observed.csv',sum(pool.map(lane,[0,1]),[]))

