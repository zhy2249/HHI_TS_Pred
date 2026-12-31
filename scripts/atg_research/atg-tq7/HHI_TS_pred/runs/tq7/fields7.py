from bank7 import *
A=e_base/'source/Lib'
obs=f/'observer';obs.mkdir(exist_ok=True)
def build():
 h=(A/'CommonLib/TrQuant.h').read_text()
 decl='  void invTransformNxN('
 h=h.replace(decl,'  void tq7Observe(TransformUnit&,const CPelBuf&,const CPelBuf&,const std::vector<Pel>*);\n'+decl)
 synced(obs/'TrQuant.h',h)
 d=(A/'DecoderLib/DecCu.cpp').read_text()
 for x,y in [('m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);','if(isLuma(compID))m_pcTrQuant->tq7Observe(currTU,cs.getPredBuf(area),resiBuf,lumaReshape?&m_pcReshape->m_fwdLUT:nullptr);'),('m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);','if(isLuma(compID))m_pcTrQuant->tq7Observe(tu,piPred,piResi,nullptr);')]:
    assert d.count(x)==1;d=d.replace(x,x+'\n    '+y)
 t=(A/'CommonLib/TrQuant.cpp').read_text()
 t+='\n'+(f/'pass7.h').read_text()+'\n'+(f/'stats.inc').read_text()
 objs=[]
 for lib,name,src in [('CommonLib','TrQuant',t),('DecoderLib','DecCu',d)]:
    p=obs/(name+'.cpp');synced(p,'#include "TrQuant.h"\n'+src)
    o=p.with_suffix('.o');codec.compile_src(e_base,p,lib,o,['-I'+str(A/'CommonLib')]);objs.append(o)
 codec.link(e_base,'DecoderApp',objs,obs/'Observe')
def measure(k):
 a,md,s,src=rawinfo(k,True)
 z=cd(k);pr=obs/'Observe';ch=sha(pr)
 if (z/'fields.json').exists():
    d=load(z/'fields.json');assert d['observer']==ch and d['fields']==sha(z/'fields.dat');return d
 with tempfile.TemporaryDirectory(dir=z)as wd:
    temp=P(wd);rec=temp/'rec.yuv';codec.decoded(pr,s,temp,md,'read',rec)
    assert sha(rec)==a['reference']
    (temp/'fields.dat').replace(z/'fields.dat');(temp/'read.log').replace(z/'observe.log')
    n=a['w']*a['h'];recon=np.fromfile(rec,dtype='<i2').reshape(-1,n*3//2)[:,:n].astype('i4')
    err=(src[:,:n]*np.int32(4)-recon).astype('<i2');err.tofile(z/'post.i16')
 a.update(observer=ch,fields=sha(z/'fields.dat'),md5=len(md),err=sha(z/'post.i16'))
 save(z/'fields.json',a)
 print(k,'verified',flush=True);return a
def values(k):
 z=cd(k);m=load(z/'fields.json')
 err=np.memmap(z/'post.i16',dtype='<i2',mode='r').reshape(m['n'],m['h'],m['w'])
 r=np.memmap(z/'fields.dat',dtype='<i2',mode='r');i=0
 for h,q in block7(k):
    hdr=r[i:i+16].view('<i4');i+=16
    p,x,y,w,a,t,L,n=map(int,hdr)
    assert h[:5]==tuple(hdr[:5])and h[6]==L and n==24
    N=w*a;v=r[i:i+(2+n)*N].reshape(2+n,N);i+=(2+n)*N
    assert np.array_equal(v[1],q[:,2])and np.array_equal(v[0],q[:,1]+q[:,2])
    yield h,q,t,v[2:],err[p,y:y+a,x:x+w].flatten()
 assert i==len(r)
if __name__=='__main__':
 if 'build'in sys.argv:build()
 if 'dev'in sys.argv:
    with cf.ThreadPoolExecutor(4)as pool:write(f/'fields.csv',list(pool.map(measure,learn+dev7)))
