from thirty import *
def generate():
 src=(lab30/'fit30.cpp').read_text().replace(' Matrix m,g[2],avg,power;',r''' Matrix m,g[2],avg,power,q;
 void pack(int step){
  auto*x=(float*)&q;auto*y=(float*)&m;
  for(int j=0;j<sizeof(Matrix)/4;j++){
   bool row=j>=24*37;int rem=j-24*37;
   int slot=!row?(j%24<16?0:6):rem>=K*56?7:(rem%56)/8;
   int low=slot==1?0:slot==7&&step<=8?-8:-128;int high=slot==1?255:slot==7&&step<=8?7:127;
   double scale=slot==1?256.:slot==2||slot==3?32.:slot==4||slot==6?64.:slot==7?double(step):64./M_LN2;
   x[j]=float(clamp<long>(lrint(y[j]*scale),low,high)/scale);
  }
 }''')
 src=src.replace('if(slot==6&&((z<0&&kind!=2)||(z>=0&&kind!=0)))continue;','if(slot==6&&((z<0&&kind!=2)||(z>=0&&kind!=0)))continue;')
 src=src.replace('void fit(const Data&data,int epochs)','void fit(const Data&data,int epochs,int step)')
 src=src.replace(' auto net=make_unique<Learn>();',r''' auto net=make_unique<Learn>();
 ifstream f(prefix+label+"e6.f32",ios::binary);f.read((char*)&net->m,sizeof(Matrix));assert(f&&f.peek()==EOF);
 label+="e6q"+to_string(step);
 net->pack(step);''').replace('net->m,net->g[id]','net->q,net->g[id]').replace('float lr=.0035f','float lr=.00125f')
 src=src.replace('net->update(++tick,lr,kind);','net->update(++tick,lr,kind);net->pack(step);').replace('&net->m,sizeof net->m','&net->q,sizeof net->q')
 src=src[:src.index('  if(name==')]
 for i,j,k,steps in [(2,3,255,[4,8,64]),(2,3,15,[8,64]),(0,3,255,[8]),(1,3,255,[8]),(3,3,255,[8])]:
  for step in steps:
   src+=f'  if(name=="G{i}r{j}m{k}q{step}"){{fit<{i},{j},{k}>(data,4,{step});continue;}}\n'
 src+='  abort();\n }\n}\n'
 put(lab30/'retrain30.cpp',src)
def quantized():
 import numpy as np
 for name in ['G2r3m255','G2r3m15','G0r3m255']:
  for code in (4,8):
   v=np.fromfile(work30/(name+'e6.f32'),'<f4')
   v[-896*8:]=np.rint(v[-896*8:]*code).clip(-8,7)/code
   f=work30/(name+f'e6q{code}e0.f32')
   with f.open('wb')as b:b.write(v.tobytes());b.flush();os.fsync(b.fileno())
if __name__=='__main__':generate();quantized()
