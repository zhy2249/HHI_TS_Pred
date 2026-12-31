from capture import *
def setup():
 names0=['S05','K06']
 arrays=[]
 for tag in names0:
  s=(G/'models'/tag).read_text().splitlines()
  for ln in s[1:]:
   n,*v=map(int,ln.split());arr=v[:3];step,zero=v[3:5];x=v[5:]
   assert len(x)==64
   start,off,min0=(0,0,0)if n<40 else (40,20,1)if n<88 else (88,52,2)
   if tag=='K06':start+=[20,32,30][min0]
   arrays.append('  {'+','.join(map(str,[off+n-start,*arr]))+',{'+','.join(str((h-zero)*step)for h in x)+'}}')
 put(meta/'m30.h','''struct N1Row{uint16_t code,raw,ref[3];uint8_t adr[82];};
struct NJ2Entry {int i,m1,m2,m3;int16_t x[64];};
constexpr NJ2Entry priorN1[]={
'''+',\n'.join(arrays)+'''
};
int priorScore(const N1Row&s,int t){
 int v=0;
 for(int j=t?30:0;j<(t?56:30);j++){
  const auto&n=priorN1[j];
  int a=s.adr[n.i];if(a!=255)v+=(t<2?n.m1:t==2?n.m2:n.m3)*n.x[a];
 }
 return project(s.raw,v);
}
''')
def add(k):
 f,md,ev=more(k);d=raw(k)
 if not (d/'n1.ok').is_file():
  checked(k,L/'bin/Observe',f,md,d,'n1',8)
  put(d/'n1.ok',sha(d/'n1.dat'))
def path1(k):return (L/'work'/k if k in tests else raw(k))/'n1.dat'
if __name__=='__main__':
 setup()
 for k in ltr:add(k)
 print('later 16 N1 inputs checked')
