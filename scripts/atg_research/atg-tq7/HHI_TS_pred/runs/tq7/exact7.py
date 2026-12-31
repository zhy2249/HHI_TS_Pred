from integer7 import *
from prepare7 import app
import sub7,proxy7
EQ=f/'exact';EQ.mkdir(exist_ok=True)
def newbuild():
 E=app/'source/Lib'
 text=(E/'CommonLib/TrQuant.cpp').read_text()
 text=text.replace('#include "TQ7Inverse.inl"',(E/'CommonLib/TQ7Inverse.inl').read_text())
 s='  tq7::synth(tu, pred, lut, res, unit, nz, nu);'
 text=text.replace(s,'''  Pel b0[1024];PelBuf fixed(b0,b);
  fixed.copyFrom(res);
'''+s+'''
  static FILE*fp=std::fopen("diff.bin","wb");if(!fp)std::abort();
  int32_t h[]={tu.cs->slice->m_poc,b.x,b.y,int(b.width),int(b.height),nz,nu};
  std::fwrite(h,4,7,fp);
  for(int j=0;j<n;++j){
    const int16_t delta=res.at(j%b.width,j/b.width)-b0[j];
    std::fwrite(&delta,2,1,fp);
  }
  res.copyFrom(fixed);''')
 p=EQ/'TrQuant.cpp';synced(p,text)
 objs=[]
 for lib,src in [('CommonLib',p),('DecoderLib',E/'DecoderLib/DecCu.cpp')]:
    o=EQ/(src.stem+'.o')
    codec.compile_src(e_base,src,lib,o,['-I'+str(E),'-I'+str(E/'CommonLib')]);objs.append(o)
 codec.link(e_base,'DecoderApp',objs,EQ/'Test')
def verify(k):
 d=cd(k)
 if k in eval7:
    a,md,s,_=rawinfo(k,True);r=a['reference']
 else:
    m=feedback4.info(k);s,md=m['stream'],m['hashes'];r=load(wdir(k,0)/'meta.json')['rec']
 with tempfile.TemporaryDirectory(dir=d)as tmp:
    p=P(tmp);codec.decoded(EQ/'Test',s,p,md,'exact',p/'out.yuv')
    assert sha(p/'out.yuv')==r
    a=np.fromfile(p/'diff.bin','<i2')
 deltas=np.fromfile(d/'delta.i16','<i2')
 n=i=0;tu=split=px=0;bad=0;first=None
 for h,u in block7(k):
    z=a[n:n+14].view('<i4');n+=14
    assert tuple(z[:5])==h[:5],(h,z)
    assert z[5]==np.count_nonzero(u[:,3]) and z[6]==np.count_nonzero(abs(u[:,3])==1)
    nn=len(u);v=a[n:n+nn];t=deltas[i:i+nn];n+=nn;i+=nn
    if not np.array_equal(v,t):
        bad+=np.count_nonzero(v!=t)
        if not first:first=(h[:17],z,np.nonzero(v!=t)[0][:4],v[:8],t[:8])
    tu+=1
    if 0<z[6]<z[5]:split+=1;px+=nn
 assert n==len(a) and i==len(deltas)
 print('exact',k,tu,i,bad,first,flush=True)
 assert bad==0
 return dict(key=k,units=tu,samples=i,mixed=split,mixed_px=px,changed=np.count_nonzero(deltas),bad=bad,sha=sha(d/'delta.i16'),rec=r)
def lengthy(k):
 d=cd(k);a=trace(k)
 if not (d/'fields.json').exists():
    xx,md,s,src=rawinfo(k,True)
    with tempfile.TemporaryDirectory(dir=d)as wd:
        p=P(wd);codec.decoded(e_base/'bin/release/DecoderApp',s,p,md,'long',p/'out.yuv')
        assert sha(p/'out.yuv')==a['reference']
        pixels=a['w']*a['h']
        recon=np.fromfile(p/'out.yuv',dtype='<i2').reshape(-1,pixels*3//2)[:,:pixels].astype('i4')
        (src[:,:pixels]*np.int32(4)-recon).astype('<i2').tofile(d/'post.i16')
    save(d/'fields.json',dict(**a,quick=True))
 sub7.getsub(k);proxy7.get(k);inputs(k,True)
 x,y=xy(k);m,rate=load(f/'candidate.json')['fixed']
 delta=intcalc(x,y[:,2],m,rate);delta.tofile(d/'delta.i16')
 par=verify(k);deltas={'N1':delta}
 b=pair(k,deltas)[0];b.update(post(k,deltas)['N1']);b.update(par)
 save(d/'final.json',b);print('transfer',k,b['eq'],b['postFixed'],flush=True);return b
if __name__=='__main__':
 if 'build'in sys.argv:newbuild()
 if 'check'in sys.argv:verify(feedback4.cases()[0])
 if 'short'in sys.argv:
    with cf.ProcessPoolExecutor(3)as pool:rows=list(pool.map(verify,feedback4.cases()))
    write('exact.csv',rows)
 if 'long'in sys.argv:
    with cf.ProcessPoolExecutor(3)as pool:rows=list(pool.map(lengthy,eval7))
    write('transfer.csv',rows)
