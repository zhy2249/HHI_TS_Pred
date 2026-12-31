from synth import *
def build():
 d=V/'carrier';d.mkdir(exist_ok=True)
 src=(m1(3)/'source/Lib/DecoderLib/DecLib.cpp').read_text()
 def dump(name):
    return '''  { static FILE* fp=std::fopen("'''+name+'''.i16","wb");auto b=cs.getRecoBuf().Y();
     if(!fp||std::ftell(fp)!=long(2*b.width*b.height)*m_pic->m_poc)std::abort();
     for(int y=0;y<int(b.height);y++) if(std::fwrite(b.bufAt(0,y),2,b.width,fp)!=b.width)std::abort(); }
'''
 a='  // deblocking filter\n  m_deblockingFilter.deblockingFilterPic(cs);'
 src=replace(src,a,dump('db')+a)
 a='  if (cs.sps->m_alfEnabledFlag)\n  {\n    PROFILER_TO_NEXT_SCOPE(1, g_timeProfiler, P_ALF);'
 src=replace(src,a,dump('al')+a)
 o=alter('DecoderLib','DecLib',src,d,3)
 codec.link(m1(3),'DecoderApp',[o],d/'Carrier')
def values(k):
 d=wdir(k,3);m=case(k)
 with tempfile.TemporaryDirectory(dir=d)as t:
    path=P(t)
    codec.decoded(V/'carrier/Carrier',d/'stream.bin',path,m['hashes'],'valid',path/'rec.yuv')
    assert sha(path/'rec.yuv')==load(d/'meta.json')['rec']
    for z in ('db','al'):
        file=path/f'{z}.i16'
        assert file.stat().st_size==3*m['width']*m['height']*2
        synced(d/file.name,file.read_bytes())
 print(k,'OK',flush=True)
def directions(k):
 a,b,lam,ids,pre,prior,r,qr=pixels(k);base=plane(k,wdir(k,0)/'rec.yuv')
 d=wdir(k,3);cols=[]
 for t in ('db','al'):
    img=np.fromfile(d/f'{t}.i16','<i2').reshape(base.shape).astype(np.int32)
    fields=[]
    for h,record in word(k):
        p,x,y,w,q=h[:5];fields.append(img[p,y:y+q,x:x+w].ravel())
    cols.append(np.concatenate(fields))
 return dict(e=a-b,out=b,r=r,db=cols[0]-b,al=cols[1]-b,dm=cols[0]-cols[1],lam=lam,ids=ids)
if __name__=='__main__':
 if 'build'in sys.argv:build()
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(values,dev if 'dev'in sys.argv else test))
