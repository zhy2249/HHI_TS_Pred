from extract import *
def hook(s,calls):
 for tu,pel in [('tu','piResi'),('currTU','resiBuf')]:
    a=f'    m_pcTrQuant->invTransformNxN({tu}, compID, {pel}, cQP, hasSignPred);'
    s=replace(s,a,a+'\n    if(isLuma(compID)) '+calls.format(tu=tu,pel=pel)+';')
 return s
def cond():
 return ''' const CompID c=COMP_Y;const auto&s=*tu.cs->slice;const auto&b=tu.blocks[c];
 const int w=b.width,h=b.height,n=w*h,L=tu.lastPos[c];
 if(w<4||h<4||w>32||h>32||L<0||s.m_depQuantEnabledIdc!=1||s.m_explicitScalingListUsed||
    s.m_signDataHidingEnabledFlag||s.m_sps->m_bitDepths[ChannelType::LUMA]!=10||
    tu.mtsIdx[c]==MtsType::SKIP||!TU::getDelayedSignCoding(tu,c))return;
'''
def build():
 f=V/'field';f.mkdir(exist_ok=True)
 text=(L/'catalog.h').read_text().split('namespace probe {')[0]+'''
namespace tq5{
inline void analyse(TrQuant& tr,TransformUnit &tu) {
'''+cond()+'''
 static FILE *src=fopen("errorplane.i16","rb"),*sink=fopen("errors.bin","wb"),*ids=fopen("ids.bin","wb");
 static TransBuffer tb;
 if(!src||!sink||!ids)std::abort();
 Pel arr[1024];int W=s.m_pps->m_picWidthInLumaSamples,H=s.m_pps->m_picHeightInLumaSamples;
 for(int j=0;j<h;j++) {
    if(fseek(src,((long(s.m_poc)*H+b.y+j)*W+b.x)*2,SEEK_SET)||std::fread(arr+w*j,sizeof(Pel),w,src)!=size_t(w))std::abort();
 }
 TransList ls;ls.push_back(tu.mtsIdx[c]);tr.preCalcTrans(tu,c,CPelBuf(arr,b),ls,tb,false);
 const auto *vec=tb[tu.mtsIdx[c]];int32_t v[1024];
 for(int i=0;i<n;i++)v[i]=int(vec[i]);
 int32_t key[]={s.m_poc,b.x,b.y,w,h,L};
 if(std::fwrite(v,4,n,sink)!=size_t(n)||std::fwrite(key,4,6,ids)!=6)std::abort();
}
}
'''
 synced(f/'field.h',text)
 src=(m1(3)/'source/Lib/DecoderLib/DecCu.cpp').read_text()
 o=alter('DecoderLib','DecCu','#include "field.h"\n'+hook(src,'tq5::analyse(*m_pcTrQuant,{tu})'),f,3)
 codec.link(m1(3),'DecoderApp',[o],f/'Analyse')
def calc(k):
 d=wdir(k,3)
 rec=wdir(k,0)/'rec.yuv'
 diff=raw(k)-plane(k,rec)
 with tempfile.TemporaryDirectory(dir=d)as scratch:
    scratch=P(scratch);diff.astype('<i2').tofile(scratch/'errorplane.i16')
    codec.decoded(V/'field/Analyse',d/'stream.bin',scratch,case(k)['hashes'],'check',scratch/'rec.yuv')
    assert sha(scratch/'rec.yuv')==sha(rec)
    keys=np.fromfile(scratch/'ids.bin','<i4').reshape(-1,6)
    check=[(*h[:5],h[6]) for h,q in word(k)]
    assert np.array_equal(keys,check)
    synced(d/'errors.bin',(scratch/'errors.bin').read_bytes())
    print('aligned',k,len(check),flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:build()
 for mode,keys in [('dev',dev),('test',test)]:
    if mode in sys.argv:
        with cf.ThreadPoolExecutor(3)as pool:list(pool.map(calc,keys))
