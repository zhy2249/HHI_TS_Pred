from identity6 import *
def build_obs():
 d=F/'counts';d.mkdir(exist_ok=True)
 p=root6(1);source=p/'source/Lib/CommonLib/TrQuant.cpp'
 r=source.read_text();q='  const SirWindow window(tu.lastPos[COMP_Y]);'
 assert r.count(q)==1
 r=r.replace(q,q+'''
  static FILE *obs=std::fopen("tus.csv","wb");
  if(!obs)std::abort();
  std::fprintf(obs,"%d,%d,%d,%d,%d,%d,%d,%d\\n",s.m_poc,b.x,b.y,int(b.width),int(b.height),tu.lastPos[COMP_Y],int(tu.mtsIdx[COMP_Y]),window.sparse()?1:0);''')
 key='  if (!changed) return;';where=r.index(key,r.index('void TrQuant::sirReconstruct('))
 r=r[:where]+'''  if (changed) {
    static FILE *dense=std::fopen("dense.csv","wb");
    if(!dense)std::abort();
    std::fprintf(dense,"%d,%d,%d,%d,%d\\n",s.m_poc,b.x,b.y,width,height);
  }
'''+r[where:]
 synced(d/'TrQuant.cpp',r)
 codec.compile_src(p,d/'TrQuant.cpp','CommonLib',d/'tr.o');codec.link(p,'DecoderApp',[d/'tr.o'],d/'Observe')
def analyze(k):
 d=F/'counts'/k;d.mkdir(exist_ok=True)
 p=dest(1,k);dic=load(p/'ok.json');md=checks(k);pr=F/'counts/Observe'
 with tempfile.TemporaryDirectory(dir=d)as td:
    out=P(td)/'obs.yuv';codec.decoded(pr,p/'loop.bin',d,md,'observe',out)
    assert sha(out)==dic['output']
 q=np.loadtxt(d/'tus.csv',delimiter=',',dtype='i8',ndmin=2)
 g=np.loadtxt(d/'dense.csv',delimiter=',',dtype='i8',ndmin=2)
 key=lambda arr:{tuple(t[:5])for t in arr}
 assert key(g)<=key(q[q[:,-1]==0]);assert len(key(g))==len(g)and len(key(q))==len(q)
 assert (q[:,-1]==(q[:,5]<4)).all()
 xy=hist.info(k);occupied=np.zeros((3,xy['height'],xy['width']),np.uint8)
 for p,x,y,w,h,*unused in q:
    assert not occupied[p,y:y+h,x:x+w].any()
    occupied[p,y:y+h,x:x+w]=1
 if k in dev:
    s=np.array([h[:5]for h,q in word(k)if h[0]==0]);assert key(s)==key(q[q[:,0]==0])
 rows=[]
 for gtype,arr in [('eligible',q),('sparse',q[q[:,-1]==1]),('pairs',g)]:
    for pcs,selector in [('first',arr[:,0]==0),('next',arr[:,0]>0),('all',arr[:,0]>=0)]:
        a=arr[selector];N=a[:,3]*a[:,4]
        rows.append(dict(key=k,source='native S1',op=gtype,poc=pcs,n=len(N),pixels=int(N.sum()),picture=xy['height']*xy['width']*(1 if pcs=='first'else 2 if pcs=='next'else 3),proxy=int(np.sum(N*(np.log2(N)+1))),program=sha(pr)))
 return rows
if __name__=='__main__':
 if 'build'in sys.argv:build_obs()
 a=[r for k in cases if (dest(1,k)/'ok.json').exists()for r in analyze(k)]
 print(len(a),[(r['op'],r['pixels'])for r in a if r['poc']=='all'])
 if len(a)==72:write(F/'workload.csv',a)
