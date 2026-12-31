from group28 import *
def network():
 # fit from scratch on the new partition, initial values from the local projection
 a=(lab28/'dynamic28.hpp').read_text()
 a=a.replace('struct Step{','inline uint16_t group28[384];\nstruct Step{')
 a=a.replace('net[z.id2>>1]','net[group28[z.id2>>1]]').replace('int group=z.id2>>1;', 'int group=group28[z.id2>>1];')
 put(lab28/'cost28.hpp',a)
 s=(lab28/'dyn28.cpp').read_text().replace('"dynamic28.hpp"','"cost28.hpp"')
 i=s.index(' void init(){');j=s.index('  float*p=',i)
 s=s[:i]+''' int classes=0,dim=0,tied=0,observe=8;
 void init(string name){
  ifstream in("path28/work/"+name+".start",ios::binary);
  int hdr[4];in.read((char*)hdr,sizeof hdr);classes=hdr[0];dim=hdr[1];tied=hdr[2];observe=hdr[3];
  assert(in&&classes<=384&&(dim==8||dim==16));
  in.read((char*)group28,sizeof group28);
  in.read((char*)net.data(),sizeof(Params)*classes);
  assert(in&&in.peek()==EOF);for(auto k:group28)assert(k<classes);
 }
 void update(int time,float rate){
  int n=classes*120;
  if(tied){
   for(int j=0;j<2;j++)for(int i=0;i<classes;i++)for(int k=0;k<dim;k++){
    Params&r=grad[j][i];r.a[0][k]+=r.a[1][k];r.k[0][k]+=r.k[1][k];
   }
  }
'''+s[j:]
 s=s.replace('   auto q=i%120;', '''   auto q=i%120;
   if((q<112&&q%16>=dim)||q>=112+observe||(tied&&((q>=32&&q<48)||(q>=96&&q<112)))){u[i]=z[i]=0;continue;}''')
 s=s.replace('  }\\n }\\n};\\ntemplate<int drive>'.replace('\\n','\n'),'''  }
  if(tied)for(int i=0;i<classes;i++){
   memcpy(net[i].a[1],net[i].a[0],64);memcpy(net[i].k[1],net[i].k[0],64);
  }
 }
};
template<int drive>''')
 assert 'memcpy(net[i].a' in s
 s=s.replace('w->init();','w->init(name);').replace('sizeof(Net));','sizeof(Params)*w->classes);').replace('float lr=.0040f','float lr=.0035f')
 s=s[:s.index('  int t=stoi(argv[k])')]+'''  run<1>(train,dev,5,.20f,argv[k]);
 }
}
'''
 put(lab28/'retune28.cpp',s)
classlist=[(256,16,0,8),(256,16,1,8),(192,16,1,8),(128,16,1,8),(96,16,1,8),(80,16,1,8),
           (256,8,1,8),(192,8,1,8),(160,8,1,8),(128,8,1,8),(96,8,1,8),(144,8,0,8),(112,8,0,8)]
def initialize(save=True):
 d=np.load(work28/'seed.npz')
 H,A,w,a=load_metric()
 scores=np.sum(H.diagonal(axis1=1,axis2=2)[:,:16]*w[:,:16]**2,0)
 order=np.argsort(-scores)
 rows=[];blob=[]
 for n,dim,shared,obs in classlist:
  start=d[f'm{n}_{shared}'].copy()
  if dim<16:
   for j in range(0,112,16):
    start[:,j:j+dim]=start[:,j+order[:dim]]
    start[:,j+dim:j+16]=0
  start[:,112+obs:]=0
  name=f'C{n}x{dim}t{shared}p{obs}'
  header=np.array([n,dim,shared,obs],'<i4')
  if shared:
   assert np.array_equal(start[:,16:32],start[:,32:48])and np.array_equal(start[:,80:96],start[:,96:112])
  data=header.tobytes()+d[f'i{n}'].astype('<u2').tobytes()+start.astype('<f4').tobytes()
  blob.append(data);r=dim*(5 if shared else 7)+obs
  rows.append(dict(name=name,K=n,width=dim,tied=shared,visible=obs,row=r,bytes=1362+n*r,ordering=' '.join(map(str,order[:dim]))if dim<16 else'original'))
  if save:
   with (work28/(name+'.start')).open('wb')as f:f.write(data);f.flush();os.fsync(f.fileno())
 if save:
  save28('planned',rows)
  print(' '.join(v['name']for v in rows))
 return rows,blob
if __name__=='__main__':network();initialize()
