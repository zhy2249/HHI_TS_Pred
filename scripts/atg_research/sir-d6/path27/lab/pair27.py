from trial27 import *
def join():
 s=(lab27/'test27.hpp').read_text().replace('net.expand(', 'embed(')
 s=s.replace(' int pathScore=0;', '''const int16_t (*external)[16]=nullptr;
 inline __m256i embed(int i)const{
  return external?_mm256_loadu_si256((const __m256i*)external[i]):net.expand(i);
 }
 int pathScore=0;''')
 put(lab27/'pair27.hpp',s)
 v=(lab27/'trial27.cpp').read_text().replace('test27.hpp','pair27.hpp')
 v=v.replace(' auto list=files("select");',''' struct Input27{int16_t unit,idx[1536],rows[1536][16];};
 vector<Input27>book(25);
 ifstream in("path26/work/palette.i16",ios::binary);
 in.read((char*)book.data(),book.size()*sizeof(Input27));assert(in&&in.peek()==EOF);
 auto list=files("select");''').replace('Test z;z.init(d,ls[k]);','''Test z;z.init(d,ls[k]);
   if(k)z.external=book[1+5*((k-1)/6)].rows;''')
 put(lab27/'pair27.cpp',v)
 x=np.fromfile(work27/'reduced.i16','<i2').reshape(-1,384,16,5)
 p=tab27('reduced_plan');out=[x[0]];r=[p[0]]
 for q in (1,6,11,16,21):
  for j in [0,7,12,22,27,25]:
   z=p[j]
   r.append(dict(model=len(out),method='p'+str(q),K=z['K'],bytes=z['bytes'],desc='j'+str(j)))
   out.append(x[j])
 output('pair',r,out)
def detail(save=True):
 plan=tab27('pair_plan')
 profile=review('pair',save)
 root0=tab27('reduced_summary');inp=tab26('pal_roll');out=[]
 for r in profile:
  if r['model']=='0':continue
  j=r['desc'][1:];n=r['method'][1:]
  select=lambda z,k:float(next(i['payload']for i in z if i['cfg']==r['cfg']and i['model']==k))
  a=select(root0,j);b=select(inp,n)
  out.append(dict(**r,left=b,right=a,cross=r['payload']-a-b))
 for z in out:
  if z['desc']=='j0':assert abs(z['cross'])<1.e-8
 if save:save27('compose',out)
 return out
if __name__=='__main__':
 if len(sys.argv)>1:detail()
 else:join()
