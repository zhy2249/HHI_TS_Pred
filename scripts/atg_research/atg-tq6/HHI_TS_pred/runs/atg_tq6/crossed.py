from native6 import *
from reduce import deploy
import struct
def make(n):
 p=root6(n)
 d=F/f'paired{n}';d.mkdir(exist_ok=True)
 a=p/'source/Lib/CommonLib';src=(a/'TrQuant.cpp').read_text()
 oldkey='#if JVET_BJUT_TQ6 == 1\n    sirRankTwo(residual, a, out);'
 assert src.count(oldkey)==1
 src=src.replace(oldkey,'''    {
      Pel scratch[1024];
      PelBuf alternate(scratch,b);
      alternate.copyFrom(out);
#if JVET_BJUT_TQ6 == 1
      sirRankTwo(a, a, alternate);
#else
      sirRankTwo(residual, a, alternate);
#endif
      static FILE *fp=std::fopen("cross.dat","wb");
      const int params[5]={s.m_poc,b.x,b.y,int(b.width),int(b.height)};
      if (!fp || fwrite(params, sizeof(int), 5, fp)!=5 || fwrite(scratch,sizeof(Pel),b.area(),fp)!=b.area()) std::abort();
    }
'''+oldkey)
 synced(d/'TrQuant.cpp',src)
 codec.compile_src(p,d/'TrQuant.cpp','CommonLib',d/'t.o')
 objects=[d/'t.o']
 if n==2:
    s=(a/'AdaptiveLoopFilterEcm.cpp').read_text()
    marker='trQuant.sirReconstruct(*tu, before, out, CPelBuf{});'
    assert s.count(marker)==1
    synced(d/'AdaptiveLoopFilterEcm.cpp',s.replace(marker,'trQuant.sirReconstruct(*tu, before, out, m_tempBufResi.subBuf(area.pos(),area.size()));'))
    codec.compile_src(p,d/'AdaptiveLoopFilterEcm.cpp','CommonLib',d/'a.o')
    objects.append(d/'a.o')
 codec.link(p,'DecoderApp',objects,d/'Paired')
def frame(nm):
 n,k=nm
 m=case(k) if k in test else capture(k)
 W,H=m['width'],m['height'];N=W*H;S=N*3//2
 d=F/f'paired{n}/{k}';d.mkdir(exist_ok=True)
 base=F/f'holdout/S{n}/{k}'if k in test else dest(n,k)
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',(base/'encode.log').read_text())
 assert len(md)==3
 exe=d.parent/'Paired'
 with tempfile.TemporaryDirectory(dir=d)as td:
    v=P(td)/'decoded.yuv'
    codec.decoded(exe,base/'loop.bin',d,md,'matched',v)
    assert sha(v)==sha(base/'enc.yuv')==sha(base/'dec.yuv')
    A=np.fromfile(v,'<i2').reshape(3,S)[:,:N].copy().reshape(3,H,W)
 B=A.copy();mask=np.zeros_like(A,bool);c=0
 with open(d/'cross.dat','rb')as f:
    while head:=f.read(20):
        i,x,y,w,h=struct.unpack('<5i',head);sl=np.s_[i,y:y+h,x:x+w]
        assert not np.any(mask[sl]);mask[sl]=True
        B[sl]=np.frombuffer(f.read(2*w*h),'<i2').reshape(h,w);c+=1
 if n==2:A,B=B,A
 with m['src'].open('rb')as f:
    f.seek(m['offset']*S)
    org=np.frombuffer(f.read(3*S),np.uint8).reshape(3,S)[:,:N].reshape(3,H,W).astype(np.int64)*4
 Y1,Y2=[((org-v)**2).sum((1,2))for v in (A,B)]
 def digest(x):return hashlib.sha256(x.tobytes()).hexdigest()
 return [dict(key=k,qp=m['qp'],poc=i,history='S'+str(n),sse_guide1=Y1[i],sse_guide2=Y2[i],dY=10*np.log10(Y2[i]/Y1[i]),diff=int((A[i]!=B[i]).sum()),npixels=int(mask[i].sum()),y1=digest(A[i]),y2=digest(B[i]),md5=3,probe=sha(exe))for i in range(3)]
def pair():
 rows=csvread('cross.csv');ans=[]
 for k in cases+test:
    for i in range(3):
        u,v=sorted([r for r in rows if r['key']==k and int(r['poc'])==i],key=lambda r:r['history'])
        if i==0:assert u['y1']==v['y1'] and u['y2']==v['y2']
        total=10*np.log10(int(v['sse_guide2'])/int(u['sse_guide1']))
        direct=(float(u['dY'])+float(v['dY']))/2
        out=dict(key=k,poc=i,total=total,direct=direct,propagated=total-direct,path1_dY=u['dY'],path2_dY=v['dY'])
        ans.append(out)
 write(F/'cross_parts.csv',ans)
 for label,keys in [('main',cases),('Race',cases[::2]),('Four',cases[1::2]),('BQ',test[:1]),('Johnny',test[1:])]:
    for i in [0,1,2,'all']:
        q=[z for z in ans if z['key']in keys and i in (z['poc'],'all')]
        print(label,i,' '.join('%.7f'%st.mean(float(z[r])for z in q)for r in ['total','direct','propagated','path1_dY','path2_dY']),flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:
    if 'build'in sys.argv:list(pool.map(make,(1,2)))
    if 'run'in sys.argv:
        x=[v for r in pool.map(frame,[(n,k)for k in cases+test for n in (1,2)])for v in r]
        write(F/'cross.csv',x)
 pair()
