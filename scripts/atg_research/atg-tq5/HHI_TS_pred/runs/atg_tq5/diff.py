from stream import *
from surface import full
def diagnostic():
 p=root(2,1);d=V/'debug';d.mkdir(exist_ok=True)
 a=(p/'source/Lib/CommonLib/TrQuant.cpp').read_text();s=a.index('void TrQuant::tq5Project')
 b=a[s:];key='  const auto q = tu.getCoeffs(COMP_Y);'
 b=b.replace(key,key+'''
  static FILE *ff=fopen("vectors.bin","wb");
  int tag[]={s.m_poc,b.x,b.y,width,height,tu.lastPos[COMP_Y],int(tu.mtsIdx[COMP_Y])};
  fwrite(tag,4,7,ff);
  for(int i=0;i<width*height;i++){
    int j=i%width,k=i/width;
    int v[]={int(q.at(j,k)),int(spectrum.at(j,k)),int(diff.at(j,k)),int(tu.cs->picture->tq5Marked(b.x+j,b.y+k))};
    fwrite(v,4,4,ff);
  }''')
 q=d/'TrQuant.cpp';synced(q,a[:s]+b)
 codec.compile_src(p,q,'CommonLib',d/'tr.o')
 codec.link(p,'DecoderApp',[d/'tr.o'],d/'Dbg')
def inspect(k):
 m=case(k);d=V/'debug';f=V/f'local/{k}/21/stream.bin'
 codec.decoded(d/'Dbg',f,d,m['hashes'],'compare',d/'decoded.yuv')
 rec=plane(k,d/'decoded.yuv');img=plane(k,wdir(k,0)/'rec.yuv')
 db=np.fromfile(wdir(k,3)/'db.i16','<i2').reshape(rec.shape)-img
 target=np.fromfile(wdir(k,3)/'check/F1.i16','<i2').reshape(rec.shape)
 orig=full(k);shapes={};cur=0
 for o,v in word(k):
    a=o[3]*o[4];shapes[o[:5]]=(o,cur,v);cur+=a
 ar=np.fromfile(d/'vectors.bin','<i4');i=0;extra=[];stats=Counter();modes=set()
 while i<len(ar):
    h=tuple(int(u)for u in ar[i:i+7]);i+=7;p,x,y,w,l,L,T=h;n=w*l
    q,z,di,mark=ar[i:i+4*n].reshape(n,4).T;i+=4*n
    idx=(p,slice(y,y+l),slice(x,x+w))
    if h[:5]not in shapes:extra.append(h);continue
    meta,j,base=shapes.pop(h[:5]);sl=slice(j,j+n)
    fault=np.sum(rec[idx]!=target[idx]);a=di-db[idx].ravel()
    errors=np.array([np.sum(q!=base[:,3]),np.sum(z!=orig['d'][sl]),np.sum(a!=0),np.sum(mark!=((orig['sraw'][sl]>=128)&(q==0))),int(meta[15]!=T),int(meta[6]!=L)])
    stats[(bool(fault),*list((errors>0).astype(int)))]+=1
    if fault and len(modes)<3 and tuple((errors>0).astype(int)) not in modes:
        print(h,'faults',fault,errors,'extra tu',meta[8:]);modes.add(tuple((errors>0).astype(int)))
 print('extra',len(extra),extra[:3],'missing',len(shapes),'stats',stats.most_common(10))
if __name__=='__main__':
 if 'build'in sys.argv:diagnostic()
 inspect(dev[0])
